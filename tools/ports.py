"""Run from the checkout with rustc 1.93.1 and target wasm32-unknown-unknown."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import base64, json, subprocess
root = Path(__file__).resolve().parents[1]
src = root/'experiments/qr'
for entry in json.loads((src/'collection.json').read_text()):
    if sha256((src/entry['id']/'main.rs').read_bytes()).hexdigest()!=entry['sha256']:
        raise ValueError('Original answer changed')
with TemporaryDirectory() as scratch:
    out = Path(scratch)/'ports.wasm'
    subprocess.run(['rustc','--target=wasm32-unknown-unknown','--edition=2021','--crate-type=cdylib','-Copt-level=s','-Cpanic=abort','-Cstrip=symbols','browser.rs','-o',out],cwd=src,check=True)
    payload = base64.b64encode(out.read_bytes()).decode()
    # Inline in a local script to allow offline use via file://.
    (root/'docs/labs/ports.wasm.js').write_text('// Rebuild with tools/ports.py. See experiments/qr/LICENSE.\nconst portsWasm="'+payload+'";\n')
