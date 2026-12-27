use std::io::{self, Read};

fn fnv1a_64(data: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for &b in data {
        hash ^= b as u64;
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

fn adler32(data: &[u8]) -> u32 {
    const MOD: u32 = 65521;
    let mut a: u32 = 1;
    let mut b: u32 = 0;
    for &byte in data {
        a = (a + byte as u32) % MOD;
        b = (b + a) % MOD;
    }
    (b << 16) | a
}

fn main() {
    let mut buf = Vec::new();
    if let Err(e) = io::stdin().read_to_end(&mut buf) {
        eprintln!("stdin read error: {}", e);
        std::process::exit(1);
    }
    let fnv = fnv1a_64(&buf);
    let adler = adler32(&buf);
    println!(
        "{{\"bytes\":{},\"fnv1a_64\":\"{:016x}\",\"adler32\":\"{:08x}\"}}",
        buf.len(),
        fnv,
        adler
    );
}
