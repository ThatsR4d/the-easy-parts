// QR Code generator, based on the Python library by Project Nayuki.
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

use std::io::{self, BufRead, Write};

const MAX_VERSION: usize = 40;
const FORMAT_LEVEL: [u16; 4] = [1, 0, 3, 2];
const FUNCTION_MODULE: u8 = 2;

fn main() -> io::Result<()> {
    let mut input = io::stdin().lock();
    let mut output = io::BufWriter::new(io::stdout().lock());
    let mut line = Vec::new();
    while input.read_until(b'\n', &mut line)? != 0 {
        let record = line.strip_suffix(b"\n").unwrap_or(&line);
        let record = record.strip_suffix(b"\r").unwrap_or(record);
        match parse_record(record).and_then(|(level, payload)| encode_binary(&payload, level)) {
            Some(mut modules) => {
                for module in &mut modules {
                    *module += b'0';
                }
                output.write_all(&modules)?;
                output.write_all(b"\n")?;
            }
            None => output.write_all(b"ERR\n")?,
        }
        line.clear();
    }
    output.flush()
}

fn parse_record(record: &[u8]) -> Option<(usize, Vec<u8>)> {
    let [level, b':', hex @ ..] = record else {
        return None;
    };
    let level = match level {
        b'L' => 0,
        b'M' => 1,
        b'Q' => 2,
        b'H' => 3,
        _ => return None,
    };
    if hex.len() % 2 != 0 || hex.len() / 2 > data_codeword_count(MAX_VERSION, level) - 3 {
        return None;
    }
    let payload = hex
        .chunks_exact(2)
        .map(|pair| Some(hex_digit(pair[0])? << 4 | hex_digit(pair[1])?))
        .collect::<Option<Vec<_>>>()?;
    Some((level, payload))
}

fn hex_digit(byte: u8) -> Option<u8> {
    match byte {
        b'0'..=b'9' => Some(byte - b'0'),
        b'a'..=b'f' => Some(byte - b'a' + 10),
        b'A'..=b'F' => Some(byte - b'A' + 10),
        _ => None,
    }
}

fn encode_binary(payload: &[u8], min_level: usize) -> Option<Vec<u8>> {
    // Round up the four mode bits and the 8- or 16-bit byte count to whole
    // codewords. The last four bits are then available for the terminator.
    let required = |version| payload.len() + if version < 10 { 2 } else { 3 };
    let version = (1..=MAX_VERSION)
        .find(|&version| required(version) <= data_codeword_count(version, min_level))?;
    let level = (min_level..FORMAT_LEVEL.len())
        .rev()
        .find(|&level| required(version) <= data_codeword_count(version, level))?;

    let data = pack_data(payload, version, data_codeword_count(version, level));
    let codewords = add_ecc_and_interleave(&data, version, level);
    let mut grid = Grid::new(version);
    grid.draw_codewords(&codewords);
    Some(grid.select_mask(level))
}

fn pack_data(payload: &[u8], version: usize, capacity: usize) -> Vec<u8> {
    let mut data = Vec::with_capacity(capacity);
    let count = payload.len();
    let count_bits = if version < 10 { 8 } else { 16 };
    data.push(0x40 | (count >> (count_bits - 4)) as u8);
    if count_bits == 16 {
        data.push((count >> 4) as u8);
    }
    // The mode indicator leaves each payload byte split across two codewords.
    let mut high_nibble = (count as u8) << 4;
    for &byte in payload {
        data.push(high_nibble | byte >> 4);
        high_nibble = byte << 4;
    }
    data.push(high_nibble);
    data.extend([0xEC, 0x11].into_iter().cycle().take(capacity - data.len()));
    data
}

fn raw_codeword_count(version: usize) -> usize {
    let mut modules = (16 * version + 128) * version + 64;
    if version >= 2 {
        let alignment_count = version / 7 + 2;
        modules -= (25 * alignment_count - 10) * alignment_count - 55;
    }
    if version >= 7 {
        modules -= 36;
    }
    modules / 8
}

fn data_codeword_count(version: usize, level: usize) -> usize {
    raw_codeword_count(version) - ECC_WORDS[level][version] * ECC_BLOCKS[level][version]
}

fn add_ecc_and_interleave(data: &[u8], version: usize, level: usize) -> Vec<u8> {
    let block_count = ECC_BLOCKS[level][version];
    let ecc_len = ECC_WORDS[level][version];
    let raw_count = raw_codeword_count(version);
    let short_data_len = raw_count / block_count - ecc_len;
    let short_block_count = block_count - raw_count % block_count;
    let divisor = reed_solomon_divisor(ecc_len);

    let mut data_blocks = Vec::with_capacity(block_count);
    let mut ecc = vec![0; block_count * ecc_len];
    let mut remaining = data;
    for (index, remainder) in ecc.chunks_exact_mut(ecc_len).enumerate() {
        let len = short_data_len + usize::from(index >= short_block_count);
        let (block, rest) = remaining.split_at(len);
        remaining = rest;
        reed_solomon_remainder(block, &divisor, remainder);
        data_blocks.push(block);
    }
    debug_assert!(remaining.is_empty());

    let mut result = Vec::with_capacity(raw_count);
    for column in 0..=short_data_len {
        result.extend(data_blocks.iter().filter_map(|block| block.get(column).copied()));
    }
    for column in 0..ecc_len {
        result.extend(ecc.chunks_exact(ecc_len).map(|block| block[column]));
    }
    debug_assert_eq!(result.len(), raw_count);
    result
}

// Exponents and logarithms for GF(256), with generator 2 and polynomial 0x11D.
// Repeat the exponent table to index a sum of logarithms directly.
static GF_TABLES: ([u8; 510], [u8; 256]) = {
    let mut exp = [0; 510];
    let mut log = [0; 256];
    let mut element = 1u16;
    let mut i = 0;
    while i < 255 {
        exp[i] = element as u8;
        exp[i + 255] = element as u8;
        log[element as usize] = i as u8;
        element = (element << 1) ^ ((element >> 7) * 0x11D);
        i += 1;
    }
    (exp, log)
};

fn gf_multiply(a: u8, b: u8) -> u8 {
    let (exp, log) = &GF_TABLES;
    if a == 0 || b == 0 {
        0
    } else {
        exp[log[a as usize] as usize + log[b as usize] as usize]
    }
}

fn reed_solomon_divisor(degree: usize) -> Vec<u8> {
    let mut divisor = vec![0; degree];
    divisor[degree - 1] = 1;
    for &root in &GF_TABLES.0[..degree] {
        for i in 0..degree {
            divisor[i] = gf_multiply(divisor[i], root) ^ divisor.get(i + 1).copied().unwrap_or(0);
        }
    }
    divisor
}

fn reed_solomon_remainder(data: &[u8], divisor: &[u8], remainder: &mut [u8]) {
    let last = remainder.len() - 1;
    for &byte in data {
        let factor = byte ^ remainder[0];
        remainder.copy_within(1.., 0);
        remainder[last] = 0;
        for (value, &coefficient) in remainder.iter_mut().zip(divisor) {
            *value ^= gf_multiply(coefficient, factor);
        }
    }
}

struct Grid {
    size: usize,
    modules: Vec<u8>,
    format_positions: [(usize, usize); 15],
}

impl Grid {
    fn new(version: usize) -> Self {
        let size = version * 4 + 17;
        let mut grid = Self {
            size,
            modules: vec![0; size * size],
            format_positions: format_positions(size),
        };
        for i in 0..size {
            grid.set_function(6, i, i % 2 == 0);
            grid.set_function(i, 6, i % 2 == 0);
        }
        grid.draw_finder(3, 3);
        grid.draw_finder(size as isize - 4, 3);
        grid.draw_finder(3, size as isize - 4);

        if version >= 2 {
            let count = version / 7 + 2;
            let last = count - 1;
            let step = (version * 8 + count * 3 + 5) / (count * 4 - 4) * 2;
            let position = |i| if i == 0 { 6 } else { size - 7 - (last - i) * step };
            let finder_corners = [(0, 0), (0, last), (last, 0)];
            for x in 0..count {
                for y in 0..count {
                    if !finder_corners.contains(&(x, y)) {
                        grid.draw_alignment(position(x), position(y));
                    }
                }
            }
        }
        for &(first, second) in &grid.format_positions {
            grid.modules[first] = FUNCTION_MODULE;
            grid.modules[second] = FUNCTION_MODULE;
        }
        grid.set_function(8, size - 8, true);
        grid.draw_version(version);
        grid
    }

    fn set_function(&mut self, x: usize, y: usize, dark: bool) {
        self.modules[y * self.size + x] = FUNCTION_MODULE | u8::from(dark);
    }

    fn draw_finder(&mut self, x: isize, y: isize) {
        let bounds = 0..self.size as isize;
        for dy in -4isize..=4 {
            for dx in -4isize..=4 {
                if bounds.contains(&(x + dx)) && bounds.contains(&(y + dy)) {
                    let distance = dx.abs().max(dy.abs());
                    self.set_function(
                        (x + dx) as usize,
                        (y + dy) as usize,
                        distance != 2 && distance != 4,
                    );
                }
            }
        }
    }

    fn draw_alignment(&mut self, x: usize, y: usize) {
        for row in y - 2..=y + 2 {
            for col in x - 2..=x + 2 {
                self.set_function(col, row, col.abs_diff(x).max(row.abs_diff(y)) != 1);
            }
        }
    }

    fn draw_version(&mut self, version: usize) {
        if version < 7 {
            return;
        }
        let mut remainder = version;
        for _ in 0..12 {
            remainder = (remainder << 1) ^ ((remainder >> 11) * 0x1F25);
        }
        let bits = version << 12 | remainder;
        for i in 0..18 {
            let x = self.size - 11 + i % 3;
            let y = i / 3;
            let dark = (bits >> i) & 1 != 0;
            self.set_function(x, y, dark);
            self.set_function(y, x, dark);
        }
    }

    fn draw_codewords(&mut self, data: &[u8]) {
        let mut bit = 0;
        for right in (2..self.size).rev().step_by(2) {
            let right = if right <= 6 { right - 1 } else { right };
            let upward = (right + 1) & 2 == 0;
            for offset in 0..self.size {
                let y = if upward { self.size - 1 - offset } else { offset };
                for x in [right, right - 1] {
                    if bit == data.len() * 8 {
                        return; // The trailing remainder modules start light.
                    }
                    let module = &mut self.modules[y * self.size + x];
                    if *module & FUNCTION_MODULE == 0 {
                        *module = (data[bit / 8] >> (7 - bit % 8)) & 1;
                        bit += 1;
                    }
                }
            }
        }
        debug_assert_eq!(bit, data.len() * 8);
    }

    fn select_mask(mut self, level: usize) -> Vec<u8> {
        let mut toggles = Vec::with_capacity(self.modules.len());
        for (y, row) in self.modules.chunks_exact_mut(self.size).enumerate() {
            let tile = &MASK_TILE[y % MASK_TILE.len()];
            for (x, module) in row.iter_mut().enumerate() {
                toggles.push(tile[x % tile.len()] * u8::from(*module & FUNCTION_MODULE == 0));
                *module &= 1;
            }
        }

        let mut candidate = vec![0; self.modules.len()];
        let mut best = vec![0; self.modules.len()];
        let mut best_score = usize::MAX;
        for mask in 0..8 {
            let originals_and_toggles = self.modules.iter().zip(&toggles);
            for (module, (&original, &toggle)) in candidate.iter_mut().zip(originals_and_toggles) {
                *module = original ^ ((toggle >> mask) & 1);
            }
            let bits = format_bits(level, mask);
            for (i, &(first, second)) in self.format_positions.iter().enumerate() {
                let bit = ((bits >> i) & 1) as u8;
                candidate[first] = bit;
                candidate[second] = bit;
            }
            let score = penalty_score(&candidate, self.size);
            if score < best_score {
                best_score = score;
                std::mem::swap(&mut best, &mut candidate);
            }
        }
        best
    }
}

fn format_positions(size: usize) -> [(usize, usize); 15] {
    std::array::from_fn(|i| {
        let first = match i {
            0..=5 => i * size + 8,
            6..=7 => (i + 1) * size + 8,
            8 => 8 * size + 7,
            _ => 8 * size + 14 - i,
        };
        let second = if i < 8 {
            8 * size + size - 1 - i
        } else {
            (size - 15 + i) * size + 8
        };
        (first, second)
    })
}

fn format_bits(level: usize, mask: u16) -> u16 {
    let data = FORMAT_LEVEL[level] << 3 | mask;
    let mut remainder = data;
    for _ in 0..10 {
        remainder = (remainder << 1) ^ ((remainder >> 9) * 0x537);
    }
    (data << 10 | remainder) ^ 0x5412
}

// Each tile entry holds all eight mask values at that coordinate. The masks
// repeat every six columns and twelve rows.
const MASK_TILE: [[u8; 6]; 12] = {
    let mut tile = [[0; 6]; 12];
    let mut y = 0;
    while y < 12 {
        let mut x = 0;
        while x < 6 {
            let product = x * y;
            let mask_sum = product % 2 + product % 3;
            let invert = [
                (x + y) % 2 == 0,
                y % 2 == 0,
                x % 3 == 0,
                (x + y) % 3 == 0,
                (x / 3 + y / 2) % 2 == 0,
                mask_sum == 0,
                mask_sum % 2 == 0,
                ((x + y) % 2 + product % 3) % 2 == 0,
            ];
            let mut mask = 0;
            while mask < invert.len() {
                tile[y][x] |= (invert[mask] as u8) << mask;
                mask += 1;
            }
            x += 1;
        }
        y += 1;
    }
    tile
};

fn penalty_score(modules: &[u8], size: usize) -> usize {
    let mut score = 0;
    for row in modules.chunks_exact(size) {
        score += line_penalty(row.iter().copied(), size);
    }
    for x in 0..size {
        score += line_penalty(modules[x..].iter().step_by(size).copied(), size);
    }
    for (top, bottom) in modules.chunks_exact(size).zip(modules[size..].chunks_exact(size)) {
        let squares = top.windows(2).zip(bottom.windows(2)).filter(|(a, b)| {
            a[0] == a[1] && a[0] == b[0] && a[0] == b[1]
        });
        score += 3 * squares.count();
    }

    let dark: usize = modules.iter().map(|&module| module as usize).sum();
    let total = modules.len();
    // The side length is odd, so the difference from half is always nonzero.
    score + 10 * (((dark * 20).abs_diff(total * 10) - 1) / total)
}

fn line_penalty(line: impl Iterator<Item = u8>, size: usize) -> usize {
    let mut score = 0;
    let mut color = 0;
    let mut length = 0;
    let mut history = [0; 7];
    for module in line {
        if module == color {
            length += 1;
            continue;
        }
        score += run_penalty(length);
        // The finder-like pattern search includes virtual light modules at both edges.
        let initial_border = if history[0] == 0 { size } else { 0 };
        push_run(&mut history, length + initial_border);
        if color == 0 {
            score += finder_penalty(&history);
        }
        color = module;
        length = 1;
    }
    score += run_penalty(length);
    if color == 1 {
        push_run(&mut history, length);
        length = 0;
    }
    push_run(&mut history, length + size);
    score + finder_penalty(&history)
}

fn run_penalty(length: usize) -> usize {
    if length >= 5 {
        length - 2
    } else {
        0
    }
}

fn push_run(history: &mut [usize; 7], length: usize) {
    history.copy_within(..6, 1);
    history[0] = length;
}

fn finder_penalty(history: &[usize; 7]) -> usize {
    let &[after, unit, light_near, dark_center, light_far, dark_far, before] = history;
    if unit > 0 && light_near == unit && dark_center == 3 * unit
        && light_far == unit && dark_far == unit
    {
        40 * (usize::from(after >= 4 * unit && before >= unit)
            + usize::from(before >= 4 * unit && after >= unit))
    } else {
        0
    }
}

// Entries are indexed by error correction level (L, M, Q, H) and version.
const ECC_WORDS: [[usize; 41]; 4] = [
    [
        0, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28,
        28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30,
    ],
    [
        0, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26,
        26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28,
    ],
    [
        0, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30,
        28, 30, 30, 30, 30, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30,
    ],
    [
        0, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28, 24, 28, 22, 24, 24, 30, 28, 28, 26, 28,
        30, 24, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30,
    ],
];
const ECC_BLOCKS: [[usize; 41]; 4] = [
    [
        0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 4, 6, 6, 6, 6, 7, 8,
        8, 9, 9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25,
    ],
    [
        0, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16,
        17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49,
    ],
    [
        0, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8, 8, 10, 12, 16, 12, 17, 16, 18, 21, 20,
        23, 23, 25, 27, 29, 34, 34, 35, 38, 40, 43, 45, 48, 51, 53, 56, 59, 62, 65, 68,
    ],
    [
        0, 1, 1, 2, 4, 4, 4, 5, 6, 8, 8, 11, 11, 16, 16, 18, 16, 19, 21, 25, 25,
        25, 34, 30, 32, 35, 37, 40, 42, 45, 48, 51, 54, 57, 60, 63, 66, 70, 74, 77, 81,
    ],
];
