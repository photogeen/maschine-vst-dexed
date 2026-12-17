#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 params.py
mkdir -p target/engine
for file in bridge.cpp upstream/msfa*.cpp; do
 ./zigcc -c -std=gnu++17 -I. -Iupstream/dsp -O3 -fwrapv -fPIC -fvisibility=hidden "$file" -o "target/engine/$(basename "$file").o"
done
zig ar rcs target/engine/libdexed.a target/engine/*.cpp.o
export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER="$PWD/zigcc"
cargo build --locked --release --target x86_64-unknown-linux-gnu --lib --example probe
dest="SD/Native Instruments/VST/DEXED.vst3/Contents"
mkdir -p "$dest/x86_64-linux" "$dest/Resources/carts"
cp target/x86_64-unknown-linux-gnu/release/libdexed.so "$dest/x86_64-linux/DEXED.so"
cp upstream/carts/*.syx "$dest/Resources/carts/"
