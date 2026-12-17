// Compile the original encoders as private modules. Only the CLI is bypassed.
#![allow(dead_code)]
macro_rules! encoder {
    ($name:ident, $path:literal) => {
        mod $name {
            include!($path);
            pub fn encode(data: &[u8], level: usize) -> Option<Vec<u8>> {
                encode_binary(data, level)
            }
        }
    }
}
encoder!(a, "A/main.rs");
encoder!(b, "B/main.rs");
encoder!(c, "C/main.rs");

// Single-threaded WebAssembly instance. JS writes a byte string, consumes the
// answer immediately, then reuses the same buffers for the next invocation.
static mut DATA: [u8; 2048] = [0; 2048];
static mut GRID: [u8; 177 * 177] = [0; 177 * 177];
#[no_mangle]
pub fn input() -> *mut u8 { std::ptr::addr_of_mut!(DATA).cast() }
#[no_mangle]
pub fn output() -> *const u8 { std::ptr::addr_of!(GRID).cast() }
#[no_mangle]
pub fn encode(lane: usize, n: usize, level: usize) -> usize {
    if n > 2048 || level > 3 {return 0;}
    let data = unsafe {std::slice::from_raw_parts(input(), n)};
    let result = match lane {
        0 => a::encode(data, level),
        1 => b::encode(data, level),
        2 => c::encode(data, level),
        _ => return 0,
    };
    match result {
        Some(bits) if bits.len() <= 177 * 177 => {
            for (i,v) in bits.iter().enumerate() {
                // A uses ASCII digits. B and C return bits.
                unsafe {GRID[i] = if lane == 0 {v - b'0'} else {*v};}
            }
            bits.len()
        },
        _ => 0,
    }
}
