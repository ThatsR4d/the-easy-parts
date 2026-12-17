"""Minimal serial Python CLI for the paired workload."""
import sys
from qrcodegen import QrCode as Q
levels = dict(zip("LMQH",(Q.Ecc.LOW,Q.Ecc.MEDIUM,Q.Ecc.QUARTILE,Q.Ecc.HIGH)))
table = bytes.maketrans(b'\0\1',b'01')
for line in sys.stdin:
    level,data=line.rstrip('\n').split(':')
    qr=Q.encode_binary(bytes.fromhex(data),levels[level])
    sys.stdout.buffer.write(b''.join(map(bytes,qr._modules)).translate(table)+b'\n')
