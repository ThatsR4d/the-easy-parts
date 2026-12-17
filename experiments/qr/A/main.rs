//
// QR Code generator library (Python)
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

// Standalone Rust port of the byte-mode encoder from qrcodegen.py.
use std::io::{self, BufRead, Write};

// Rows are L, M, Q, H. Column zero is unused so versions index directly.
#[rustfmt::skip]
const ECC_PER_BLOCK: [[usize; 41]; 4] = [
    [0,  7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    [0, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28],
    [0, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30, 28, 30, 30, 30, 30, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    [0, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28, 24, 28, 22, 24, 24, 30, 28, 28, 26, 28, 30, 24, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
];

#[rustfmt::skip]
const BLOCKS: [[usize; 41]; 4] = [
    [0,  1,  1,  1,  1,  1,  2,  2,  2,  2,  4,  4,  4,  4,  4,  6,  6,  6,  6,  7,  8,  8,  9,  9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25],
    [0,  1,  1,  1,  2,  2,  4,  4,  4,  5,  5,  5,  8,  9,  9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49],
    [0,  1,  1,  2,  2,  4,  4,  6,  6,  8,  8,  8, 10, 12, 16, 12, 17, 16, 18, 21, 20, 23, 23, 25, 27, 29, 34, 34, 35, 38, 40, 43, 45, 48, 51, 53, 56, 59, 62, 65, 68],
    [0,  1,  1,  2,  4,  4,  4,  5,  6,  8,  8, 11, 11, 16, 16, 18, 16, 19, 21, 25, 25, 25, 34, 30, 32, 35, 37, 40, 42, 45, 48, 51, 54, 57, 60, 63, 66, 70, 74, 77, 81],
];

// Count non-function modules and discard up to seven remainder bits.
fn raw_codewords(version: usize) -> usize {
    let mut bits = (16 * version + 128) * version + 64;
    if version >= 2 {
        let n = version / 7 + 2;
        bits -= (25 * n - 10) * n - 55;
        if version >= 7 {
            bits -= 36;
        }
    }
    bits / 8
}

fn data_codewords(version: usize, level: usize) -> usize {
    raw_codewords(version) - BLOCKS[level][version] * ECC_PER_BLOCK[level][version]
}

fn payload_capacity(version: usize, level: usize) -> usize {
    // Four mode bits, an 8- or 16-bit length and four terminator bits.
    data_codewords(version, level) - if version < 10 { 2 } else { 3 }
}

fn pack(data: &[u8], version: usize, level: usize) -> Vec<u8> {
    let capacity = data_codewords(version, level);
    let mut words = Vec::with_capacity(capacity);
    let len = data.len();
    if version < 10 {
        words.push(0x40 | (len >> 4) as u8);
    } else {
        words.push(0x40 | (len >> 12) as u8);
        words.push((len >> 4) as u8);
    }
    // The byte-mode header leaves the stream half a byte out of phase.
    let mut high = (len as u8) << 4;
    for &byte in data {
        words.push(high | (byte >> 4));
        high = byte << 4;
    }
    words.push(high); // Low nibble is the terminator.
    words.extend([0xec, 0x11].into_iter().cycle().take(capacity - words.len()));
    words
}

// Multiplication in GF(256) with reduction polynomial 0x11D.
fn multiply(x: u8, y: u8) -> u8 {
    let mut z = 0u8;
    for i in (0..8).rev() {
        z = (z << 1) ^ ((z >> 7) * 0x1d) ^ (((y >> i) & 1) * x);
    }
    z
}

// Each row holds a multiple of the generator, excluding the leading term.
// Zero padding lets the division loop work on a fixed width for all degrees.
type Multiples = [[u8; 32]; 256];

fn generator(degree: usize) -> &'static Multiples {
    use std::sync::OnceLock;
    static TABLES: [OnceLock<Multiples>; 31] = [const { OnceLock::new() }; 31];
    TABLES[degree].get_or_init(|| {
        let mut divisor = [0; 32];
        divisor[degree - 1] = 1;
        let mut root = 1;
        for _ in 0..degree {
            for j in 0..degree {
                divisor[j] = multiply(divisor[j], root) ^ divisor[j + 1];
            }
            root = multiply(root, 2);
        }
        let mut table = [[0; 32]; 256];
        for (factor, row) in table.iter_mut().enumerate() {
            for j in 0..degree {
                row[j] = multiply(divisor[j], factor as u8);
            }
        }
        table
    })
}

fn interleave(data: &[u8], version: usize, level: usize) -> Vec<u8> {
    let blocks = BLOCKS[level][version];
    let degree = ECC_PER_BLOCK[level][version];
    let table = generator(degree);
    let short_len = data.len() / blocks;
    let short_count = blocks - data.len() % blocks;
    let mut words = vec![0; data.len() + degree * blocks];
    let mut start = 0;
    for b in 0..blocks {
        let len = short_len + usize::from(b >= short_count);
        let mut rem = [0u8; 32];
        for (i, &byte) in data[start..start + len].iter().enumerate() {
            // Only the long blocks contribute to the last data column.
            let pos = if i < short_len { i * blocks + b } else { i * blocks + b - short_count };
            words[pos] = byte;
            let product = &table[(byte ^ rem[0]) as usize];
            rem.copy_within(1.., 0);
            for j in 0..32 {
                rem[j] ^= product[j];
            }
        }
        start += len;
        for j in 0..degree {
            words[data.len() + j * blocks + b] = rem[j];
        }
    }
    words
}

// Bit m of each cell is the color under mask m. All eight masks repeat
// after six columns and twelve rows, so the flips fit in a small tile.
const fn mask_tile() -> [[u8; 6]; 12] {
    let mut tile = [[0; 6]; 12];
    let mut y = 0;
    while y < 12 {
        let mut x = 0;
        while x < 6 {
            let p = x * y % 2 + x * y % 3;
            tile[y][x] = ((x + y) % 2 == 0) as u8
                | (((y % 2) == 0) as u8) << 1
                | (((x % 3) == 0) as u8) << 2
                | (((x + y) % 3 == 0) as u8) << 3
                | (((x / 3 + y / 2) % 2 == 0) as u8) << 4
                | ((p == 0) as u8) << 5
                | ((p % 2 == 0) as u8) << 6
                | ((((x + y) % 2 + x * y % 3) % 2 == 0) as u8) << 7;
            x += 1;
        }
        y += 1;
    }
    tile
}

fn bch(data: usize, degree: usize, polynomial: usize) -> usize {
    let mut rem = data;
    for _ in 0..degree {
        rem = (rem << 1) ^ ((rem >> (degree - 1)) * polynomial);
    }
    (data << degree) | rem
}

struct Grid {
    size: usize,
    cells: Vec<u8>,
    reserved: Vec<bool>,
}

impl Grid {
    fn new(version: usize, level: usize) -> Self {
        let size = 4 * version + 17;
        let mut grid = Grid {
            size,
            cells: vec![0; size * size],
            reserved: vec![false; size * size],
        };
        for i in 0..size {
            grid.fixed(6, i, i % 2 == 0);
            grid.fixed(i, 6, i % 2 == 0);
        }
        for (cx, cy) in [(3, 3), (size - 4, 3), (3, size - 4)] {
            for y in cy.saturating_sub(4)..=(cy + 4).min(size - 1) {
                for x in cx.saturating_sub(4)..=(cx + 4).min(size - 1) {
                    let dist = x.abs_diff(cx).max(y.abs_diff(cy));
                    grid.fixed(x, y, dist != 2 && dist != 4);
                }
            }
        }
        if version >= 2 {
            let n = version / 7 + 2;
            let step = (version * 8 + n * 3 + 5) / (4 * n - 4) * 2;
            let last = size - 7;
            let center = |i| if i == 0 { 6 } else { last - (n - 1 - i) * step };
            for cy in (0..n).map(center) {
                for cx in (0..n).map(center) {
                    if (cx == 6 && (cy == 6 || cy == last)) || (cx == last && cy == 6) {
                        continue; // Already occupied by a finder.
                    }
                    for y in cy - 2..=cy + 2 {
                        for x in cx - 2..=cx + 2 {
                            grid.fixed(x, y, x.abs_diff(cx).max(y.abs_diff(cy)) != 1);
                        }
                    }
                }
            }
        }
        if version >= 7 {
            let bits = bch(version, 12, 0x1f25);
            for i in 0..18 {
                let dark = (bits >> i) & 1 != 0;
                let a = size - 11 + i % 3;
                let b = i / 3;
                grid.fixed(a, b, dark);
                grid.fixed(b, a, dark);
            }
        }
        grid.draw_format(level);
        grid
    }

    fn reserve(&mut self, x: usize, y: usize, colors: u8) {
        let pos = y * self.size + x;
        self.cells[pos] = colors;
        self.reserved[pos] = true;
    }

    fn fixed(&mut self, x: usize, y: usize, dark: bool) {
        self.reserve(x, y, if dark { 0xff } else { 0 });
    }

    fn draw_format(&mut self, level: usize) {
        let size = self.size;
        let mut format = [0u8; 15];
        for mask in 0..8 {
            let data = ([1, 0, 3, 2][level] << 3) | mask;
            let bits = bch(data, 10, 0x537) ^ 0x5412;
            for (i, cell) in format.iter_mut().enumerate() {
                *cell |= (((bits >> i) & 1) as u8) << mask;
            }
        }
        for (i, &colors) in format.iter().enumerate() {
            match i {
                0..=5 => self.reserve(8, i, colors),
                6..=7 => self.reserve(8, i + 1, colors),
                8 => self.reserve(7, 8, colors),
                _ => self.reserve(14 - i, 8, colors),
            }
            if i < 8 {
                self.reserve(size - 1 - i, 8, colors);
            } else {
                self.reserve(8, size - 15 + i, colors);
            }
        }
        self.fixed(8, size - 8, true);
    }

    fn draw_codewords(&mut self, words: &[u8]) {
        const MASKS: [[u8; 6]; 12] = mask_tile();
        let size = self.size;
        let mut bit = 0;
        // Zigzag in pairs from the bottom right, skipping timing column 6.
        for right in (2..size).rev().step_by(2) {
            let right = if right <= 6 { right - 1 } else { right };
            let upward = (right + 1) & 2 == 0;
            for row in 0..size {
                let y = if upward { size - 1 - row } else { row };
                for x in [right, right - 1] {
                    let pos = y * size + x;
                    if !self.reserved[pos] {
                        // Remainder bits are zero before masking.
                        let byte = words.get(bit / 8).copied().unwrap_or(0);
                        let dark = (byte >> (7 - bit % 8)) & 1;
                        self.cells[pos] = MASKS[y % 12][x % 6] ^ (dark * 0xff);
                        bit += 1;
                    }
                }
            }
        }
        debug_assert_eq!(bit / 8, words.len());
    }
}

// Score both kinds of run penalty in one pass over a row or column.
fn line_penalty(line: impl Iterator<Item = u8>, size: usize) -> usize {
    // Even runs are light. Allow for empty light runs at either edge.
    let mut runs = [0u16; 177 + 2];
    let (mut index, mut len, mut color) = (0, 0, 0);
    for cell in line {
        runs[index] = len;
        index += (cell ^ color) as usize;
        len = if cell == color { len + 1 } else { 1 };
        color = cell;
    }
    runs[index] = len;
    let end = index + color as usize;
    let mut score = 0;
    for &run in &runs[..=end] {
        if run >= 5 {
            score += run as usize - 2;
        }
    }
    // Only finder-like patterns see the implicit light border. Either
    // side (or both) of a 1:1:3:1:1 core can supply the long light run.
    runs[0] += size as u16;
    runs[end] += size as u16;
    for r in runs[..=end].windows(7).step_by(2) {
        let n = r[1];
        if (r[2] == n) & (r[3] == 3 * n) & (r[4] == n) & (r[5] == n) {
            score += 40 * usize::from(r[0] >= 4 * n && r[6] >= n);
            score += 40 * usize::from(r[6] >= 4 * n && r[0] >= n);
        }
    }
    score
}

fn penalty(cells: &[u8], size: usize) -> usize {
    let mut score = 0;
    for row in cells.chunks_exact(size) {
        score += line_penalty(row.iter().copied(), size);
    }
    for x in 0..size {
        score += line_penalty(cells[x..].iter().step_by(size).copied(), size);
    }
    // Count uniform 2x2 blocks, including overlaps.
    let mut blocks = 0;
    for y in 1..size {
        let above = &cells[(y - 1) * size..y * size];
        let row = &cells[y * size..(y + 1) * size];
        for x in 1..size {
            let c = row[x];
            blocks += usize::from((c == row[x - 1]) & (c == above[x]) & (c == above[x - 1]));
        }
    }
    let total = cells.len();
    let dark: usize = cells.iter().map(|&c| c as usize).sum();
    let imbalance = (20 * dark).abs_diff(10 * total);
    // The grid has odd area, so the imbalance is always positive.
    score + 3 * blocks + 10 * ((imbalance - 1) / total)
}

fn encode_binary(data: &[u8], requested: usize) -> Option<Vec<u8>> {
    let version = (1..=40).find(|&v| data.len() <= payload_capacity(v, requested))?;
    let level = (requested..=3)
        .rev()
        .find(|&l| data.len() <= payload_capacity(version, l))?;
    let words = pack(data, version, level);
    let mut grid = Grid::new(version, level);
    grid.draw_codewords(&interleave(&words, version, level));

    let mut candidate = vec![0; grid.cells.len()];
    // min_by_key keeps the first mask in a tie.
    let best = (0..8)
        .min_by_key(|&mask| {
            for (cell, &colors) in candidate.iter_mut().zip(&grid.cells) {
                *cell = (colors >> mask) & 1;
            }
            penalty(&candidate, grid.size)
        })
        .unwrap();
    for cell in &mut grid.cells {
        *cell = b'0' + ((*cell >> best) & 1);
    }
    Some(grid.cells)
}

fn hex_digit(c: u8) -> Option<u8> {
    match c {
        b'0'..=b'9' => Some(c - b'0'),
        b'a'..=b'f' => Some(c - b'a' + 10),
        b'A'..=b'F' => Some(c - b'A' + 10),
        _ => None,
    }
}

fn render(line: &[u8]) -> Option<Vec<u8>> {
    let [level, b':', hex @ ..] = line else { return None };
    let level = b"LMQH".iter().position(|c| c == level)?;
    if hex.len() % 2 != 0 || hex.len() / 2 > payload_capacity(40, level) {
        return None;
    }
    let mut data = Vec::with_capacity(hex.len() / 2);
    for pair in hex.chunks_exact(2) {
        data.push((hex_digit(pair[0])? << 4) | hex_digit(pair[1])?);
    }
    encode_binary(&data, level)
}

fn main() -> io::Result<()> {
    let mut input = io::stdin().lock();
    let mut output = io::stdout().lock();
    let mut line = Vec::new();
    while input.read_until(b'\n', &mut line)? != 0 {
        let result = render(line.trim_ascii_end());
        output.write_all(result.as_deref().unwrap_or(b"ERR"))?;
        output.write_all(b"\n")?;
        line.clear();
    }
    Ok(())
}
