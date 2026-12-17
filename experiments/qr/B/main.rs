//
// QR Code binary encoder (Rust port)
//
// Copyright (c) Project Nayuki. (MIT License)
// https://www.nayuki.io/page/qr-code-generator-library
//
// Permission is hereby granted, free of charge, to any person obtaining a copy of
// this software and associated documentation files (the "Software"), to deal in
// the Software without restriction, including without limitation the rights to
// use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
// the Software, and to permit persons to whom the Software is furnished to do so,
// subject to the following conditions:
// - The above copyright notice and this permission notice shall be included in
//   all copies or substantial portions of the Software.
// - The Software is provided "as is", without warranty of any kind, express or
//   implied, including but not limited to the warranties of merchantability,
//   fitness for a particular purpose and noninfringement. In no event shall the
//   authors or copyright holders be liable for any claim, damages or other
//   liability, whether in an action of contract, tort or otherwise, arising from,
//   out of or in connection with the Software or the use or other dealings in the
//   Software.
//

use std::io::{self, BufRead, Write};

// Rows are L, M, Q, H. Columns are indexed by version (1 through 40).
#[rustfmt::skip]
const ECC_PER_BLOCK: [[usize; 41]; 4] = [
    [0, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    [0, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28],
    [0, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30, 28, 30, 30, 30, 30, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    [0, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28, 24, 28, 22, 24, 24, 30, 28, 28, 26, 28, 30, 24, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
];
#[rustfmt::skip]
const BLOCK_COUNT: [[usize; 41]; 4] = [
    [0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 4, 6, 6, 6, 6, 7, 8, 8, 9, 9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25],
    [0, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49],
    [0, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8, 8, 10, 12, 16, 12, 17, 16, 18, 21, 20, 23, 23, 25, 27, 29, 34, 34, 35, 38, 40, 43, 45, 48, 51, 53, 56, 59, 62, 65, 68],
    [0, 1, 1, 2, 4, 4, 4, 5, 6, 8, 8, 11, 11, 16, 16, 18, 16, 19, 21, 25, 25, 25, 34, 30, 32, 35, 37, 40, 42, 45, 48, 51, 54, 57, 60, 63, 66, 70, 74, 77, 81],
];

fn raw_codewords(version: usize) -> usize {
    let mut bits = (16 * version + 128) * version + 64;
    if version >= 2 {
        let align = version / 7 + 2;
        bits -= (25 * align - 10) * align - 55;
        if version >= 7 {
            bits -= 36;
        }
    }
    bits / 8
}

fn capacity(version: usize, level: usize) -> usize {
    raw_codewords(version) - BLOCK_COUNT[level][version] * ECC_PER_BLOCK[level][version]
}

// The mode and count occupy 12 or 20 bits. A four-bit terminator after the
// last byte always fits and completes the last codeword.
fn payload_capacity(version: usize, level: usize) -> usize {
    capacity(version, level) - if version < 10 { 2 } else { 3 }
}

fn pack_data(payload: &[u8], version: usize, capacity: usize) -> Vec<u8> {
    let len = payload.len();
    let mut words = Vec::with_capacity(capacity);
    if version < 10 {
        words.push(0x40 | (len >> 4) as u8);
    } else {
        words.push(0x40 | (len >> 12) as u8);
        words.push((len >> 4) as u8);
    }
    let mut high = (len as u8) << 4;
    for &byte in payload {
        words.push(high | (byte >> 4));
        high = byte << 4;
    }
    words.push(high);
    let remaining = capacity - words.len();
    words.extend([0xec, 0x11].into_iter().cycle().take(remaining));
    words
}

// Logarithms and powers of 2 in GF(256). Repeating the powers avoids a
// modulo operation when adding logarithms in the division loop.
const FIELD: ([usize; 256], [u8; 510]) = {
    let mut log = [0; 256];
    let mut exp = [0; 510];
    let mut value = 1u16;
    let mut i = 0;
    while i < 255 {
        log[value as usize] = i;
        exp[i] = value as u8;
        exp[i + 255] = value as u8;
        value <<= 1;
        if value >= 256 {
            value ^= 0x11d;
        }
        i += 1;
    }
    (log, exp)
};

fn multiply(a: u8, b: u8) -> u8 {
    if a == 0 || b == 0 {
        0
    } else {
        FIELD.1[FIELD.0[a as usize] + FIELD.0[b as usize]]
    }
}

fn divisor(degree: usize) -> Vec<u8> {
    let mut poly = vec![0; degree];
    poly[degree - 1] = 1;
    for &root in &FIELD.1[..degree] {
        for i in 0..degree {
            poly[i] = multiply(poly[i], root) ^ poly.get(i + 1).copied().unwrap_or(0);
        }
    }
    poly
}

fn interleave(data: &[u8], version: usize, level: usize) -> Vec<u8> {
    let count = BLOCK_COUNT[level][version];
    let degree = ECC_PER_BLOCK[level][version];
    let poly = divisor(degree);
    let short_len = data.len() / count;
    let short_count = count - data.len() % count;
    let mut words = vec![0; data.len() + degree * count];
    let mut offset = 0;
    let mut parity = vec![0; degree];
    for block in 0..count {
        let len = short_len + usize::from(block >= short_count);
        parity.fill(0);
        for (i, &byte) in data[offset..offset + len].iter().enumerate() {
            // Only long blocks contribute to the final data column.
            let mut dest = i * count + block;
            if i == short_len {
                dest -= short_count;
            }
            words[dest] = byte;
            let factor = byte ^ parity[0];
            parity.copy_within(1.., 0);
            parity[degree - 1] = 0;
            for (p, &coef) in parity.iter_mut().zip(&poly) {
                *p ^= multiply(factor, coef);
            }
        }
        for (i, &byte) in parity.iter().enumerate() {
            words[data.len() + i * count + block] = byte;
        }
        offset += len;
    }
    words
}

struct Symbol {
    size: usize,
    modules: Vec<u8>,
    function: Vec<bool>,
}

impl Symbol {
    fn set_function(&mut self, x: usize, y: usize, bit: u8) {
        let i = y * self.size + x;
        self.modules[i] = bit;
        self.function[i] = true;
    }

    fn new(version: usize, level: usize) -> Self {
        let size = version * 4 + 17;
        let mut grid = Self {
            size,
            modules: vec![0; size * size],
            function: vec![false; size * size],
        };
        for i in 0..size {
            let bit = u8::from(i % 2 == 0);
            grid.set_function(6, i, bit);
            grid.set_function(i, 6, bit);
        }
        for (cx, cy) in [(3usize, 3usize), (3, size - 4), (size - 4, 3)] {
            for y in cy.saturating_sub(4)..=(cy + 4).min(size - 1) {
                for x in cx.saturating_sub(4)..=(cx + 4).min(size - 1) {
                    let r = x.abs_diff(cx).max(y.abs_diff(cy));
                    grid.set_function(x, y, u8::from(r != 2 && r != 4));
                }
            }
        }
        if version >= 2 {
            let count = version / 7 + 2;
            let step = (version * 8 + count * 3 + 5) / (count * 4 - 4) * 2;
            let mut centers = vec![6];
            centers.extend((0..count - 1).rev().map(|i| size - 7 - i * step));
            for &cy in &centers {
                for &cx in &centers {
                    if (cx == 6 && (cy == 6 || cy == size - 7)) || (cy == 6 && cx == size - 7) {
                        continue;
                    }
                    for y in cy - 2..=cy + 2 {
                        for x in cx - 2..=cx + 2 {
                            let r = x.abs_diff(cx).max(y.abs_diff(cy));
                            grid.set_function(x, y, u8::from(r != 1));
                        }
                    }
                }
            }
        }
        grid.draw_format(level, 0);
        if version >= 7 {
            let bits = bch_encode(version, 12, 0x1f25);
            for i in 0..18 {
                let a = size - 11 + i % 3;
                let b = i / 3;
                let bit = ((bits >> i) & 1) as u8;
                grid.set_function(a, b, bit);
                grid.set_function(b, a, bit);
            }
        }
        grid
    }

    fn draw_format(&mut self, level: usize, mask: usize) {
        let data = ([1, 0, 3, 2][level] << 3) | mask;
        let bits = bch_encode(data, 10, 0x537) ^ 0x5412;
        let bit = |i: usize| ((bits >> i) & 1) as u8;
        for i in 0..6 {
            self.set_function(8, i, bit(i));
        }
        self.set_function(8, 7, bit(6));
        self.set_function(8, 8, bit(7));
        self.set_function(7, 8, bit(8));
        for i in 9..15 {
            self.set_function(14 - i, 8, bit(i));
        }
        for i in 0..8 {
            self.set_function(self.size - 1 - i, 8, bit(i));
        }
        for i in 8..15 {
            self.set_function(8, self.size - 15 + i, bit(i));
        }
        self.set_function(8, self.size - 8, 1);
    }

    fn place(&mut self, words: &[u8]) {
        let mut bit = 0;
        for pair in (2..self.size).rev().step_by(2) {
            let right = if pair <= 6 { pair - 1 } else { pair };
            for row in 0..self.size {
                let y = if (right + 1) & 2 == 0 {
                    self.size - 1 - row
                } else {
                    row
                };
                for x in [right, right - 1] {
                    let i = y * self.size + x;
                    if !self.function[i] && bit < words.len() * 8 {
                        self.modules[i] = (words[bit / 8] >> (7 - bit % 8)) & 1;
                        bit += 1;
                    }
                }
            }
        }
        debug_assert_eq!(bit, words.len() * 8);
    }

    fn select_mask(mut self, level: usize) -> Vec<u8> {
        let base = self.modules.clone();
        let mut masks = Vec::with_capacity(base.len());
        for (y, row) in self.function.chunks_exact(self.size).enumerate() {
            for (x, &fixed) in row.iter().enumerate() {
                masks.push(if fixed { 0 } else { mask_flags(x, y) });
            }
        }
        let mut best_score = usize::MAX;
        let mut best = vec![0; base.len()];
        for mask in 0..8 {
            for ((cell, &raw), &flags) in self.modules.iter_mut().zip(&base).zip(&masks) {
                *cell = raw ^ ((flags >> mask) & 1);
            }
            self.draw_format(level, mask);
            let score = penalty(&self.modules, self.size);
            if score < best_score {
                best_score = score;
                best.copy_from_slice(&self.modules);
            }
        }
        best
    }
}

fn bch_encode(data: usize, degree: usize, polynomial: usize) -> usize {
    let mut rem = data;
    for _ in 0..degree {
        rem = (rem << 1) ^ ((rem >> (degree - 1)) * polynomial);
    }
    (data << degree) | rem
}

fn mask_flags(x: usize, y: usize) -> u8 {
    let product = x * y;
    let sum = x + y;
    let residues = product % 2 + product % 3;
    let tests = [
        sum % 2 == 0, y % 2 == 0, x % 3 == 0, sum % 3 == 0,
        (x / 3 + y / 2) % 2 == 0, residues == 0, residues % 2 == 0,
        (sum + product % 3) % 2 == 0,
    ];
    tests.iter().enumerate().fold(0, |bits, (i, &on)| bits | ((on as u8) << i))
}

// Runs alternate light/dark, including virtual light borders at both ends.
// Only actual modules count for long runs; the borders count for finder patterns.
fn line_penalty(line: impl Iterator<Item = u8>, size: usize) -> usize {
    let mut runs = [0usize; 180]; // Maximum width is 177, plus two borders.
    let mut last = 0;
    for bit in line {
        if (last & 1) != bit as usize {
            last += 1;
        }
        runs[last] += 1;
    }
    let mut score = 0;
    for &len in &runs[..=last] {
        if len >= 5 {
            score += len - 2;
        }
    }
    last += last & 1; // append a light run if the line ends dark
    runs[0] += size;
    runs[last] += size;
    for r in runs[..=last].windows(7).step_by(2) {
        let n = r[1];
        if r[2] == n && r[3] == 3 * n && r[4] == n && r[5] == n {
            score += 40 * (usize::from(r[0] >= 4 * n && r[6] >= n)
                         + usize::from(r[0] >= n && r[6] >= 4 * n));
        }
    }
    score
}

fn penalty(grid: &[u8], size: usize) -> usize {
    let mut score = 0;
    for row in grid.chunks_exact(size) {
        score += line_penalty(row.iter().copied(), size);
    }
    for x in 0..size {
        score += line_penalty(grid[x..].iter().step_by(size).copied(), size);
    }
    for (top, bottom) in grid.chunks_exact(size).zip(grid[size..].chunks_exact(size)) {
        for x in 1..size {
            let solid = top[x - 1] == top[x] && top[x] == bottom[x] && bottom[x] == bottom[x - 1];
            score += 3 * usize::from(solid);
        }
    }
    let dark: usize = grid.iter().map(|&b| b as usize).sum();
    let total = grid.len();
    score + 10 * (((dark * 20).abs_diff(total * 10) - 1) / total)
}

fn encode_binary(payload: &[u8], minimum_level: usize) -> Option<Vec<u8>> {
    let fits = |version, level| payload.len() <= payload_capacity(version, level);
    let version = (1..=40).find(|&v| fits(v, minimum_level))?;
    let level = (minimum_level..=3).rev().find(|&l| fits(version, l))?;
    let data = pack_data(payload, version, capacity(version, level));
    let mut symbol = Symbol::new(version, level);
    symbol.place(&interleave(&data, version, level));
    Some(symbol.select_mask(level))
}

fn nibble(byte: u8) -> Option<u8> {
    match byte {
        b'0'..=b'9' => Some(byte - b'0'),
        b'a'..=b'f' => Some(byte - b'a' + 10),
        b'A'..=b'F' => Some(byte - b'A' + 10),
        _ => None,
    }
}

fn render(line: &[u8]) -> Option<Vec<u8>> {
    let (&level, rest) = line.split_first()?;
    let level = b"LMQH".iter().position(|&l| l == level)?;
    let hex = rest.strip_prefix(b":")?;
    if hex.len() % 2 != 0 || hex.len() / 2 > payload_capacity(40, level) {
        return None;
    }
    let mut payload = Vec::with_capacity(hex.len() / 2);
    for pair in hex.chunks_exact(2) {
        payload.push(nibble(pair[0])? << 4 | nibble(pair[1])?);
    }
    let mut grid = encode_binary(&payload, level)?;
    for cell in &mut grid {
        *cell += b'0';
    }
    Some(grid)
}

fn main() -> io::Result<()> {
    let mut input = io::stdin().lock();
    let mut output = io::stdout().lock();
    let mut line = Vec::new();
    while input.read_until(b'\n', &mut line)? != 0 {
        let record = line.strip_suffix(b"\n").unwrap_or(&line);
        let record = record.strip_suffix(b"\r").unwrap_or(record);
        output.write_all(render(record).as_deref().unwrap_or(b"ERR"))?;
        output.write_all(b"\n")?;
        line.clear();
    }
    Ok(())
}
