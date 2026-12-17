#!/bin/bash
# Public inputs, local grading. No model service. Point TOOLCHAIN at the real Rust root containing bin/rustc.
set -euo pipefail
cd "$(dirname "$0")"
here=$PWD
lab=$(mktemp -d)
: "${TOOLCHAIN:=$(rustc --print sysroot)}"
TOOLCHAIN=$(realpath "$TOOLCHAIN")
"$TOOLCHAIN/bin/rustc" --version
printf "Disposable working directory: %s\n" "$lab"
mkdir -p "$lab"/{src,out}
cp -r A B C box compile test bench.py "$lab/"
cp reference.py baseline.py score.py "$lab/src/"
cd "$lab"
mkdir -p rust/toolchains
ln -s "$TOOLCHAIN" rust/toolchains/local
curl -fsSL --retry 2 --max-time 180 https://raw.githubusercontent.com/nayuki/QR-Code-generator/9a217d443937f60cc56c1458c39a211d7f2d3af5/python/qrcodegen.py -o src/qrcodegen.py
curl -fsSL --retry 2 --max-time 180 https://raw.githubusercontent.com/davidmegginson/ourairports-data/921b4612fbd9266d07851c8f959ccb7da37b51b3/airports.csv -o src/airports.csv
sha256sum -c <<'HASH'
d09f22750a8d5adfb1643e64c5cd7071b8f02c1d04858f814ca9a7cc6f1f0b23  src/qrcodegen.py
2453e1ad6da3d7c9388bb43280b61b5a471768c26c79bb97f3716893a43c354a  src/airports.csv
HASH
uv venv --python 3.13.18 --managed-python check
uv pip install --python check/bin/python --only-binary :all: numpy==2.5.5 zxing-cpp==3.2.2
./compile
./box --ro-bind "$PWD/src" /src --chdir /src --bind "$PWD/out" /out /runtime/bin/python3 reference.py
./test
cmp "$here/score.json" out/score.json
check/bin/python bench.py
echo 'All streams match the audit. Timings will vary.'
