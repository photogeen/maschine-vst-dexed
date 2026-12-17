#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 params.py
mkdir -p target/mac/bin target/mac/Resources
cp -R upstream/carts target/mac/Resources/
for f in bridge.cpp upstream/msfa*.cpp; do
 clang++ -O2 -std=c++17 -I. -Iupstream/dsp -fwrapv -fvisibility=hidden -c "$f" -o "target/mac/$(basename "$f").o"
done
ar rcs target/mac/libdexed.a target/mac/*.cpp.o
cargo build --locked --release --example probe --lib
cp target/release/libdexed.dylib target/mac/bin/
target/release/examples/probe ./target/mac/bin/libdexed.dylib --sample-presets
target/release/examples/probe ./target/mac/bin/libdexed.dylib --all
