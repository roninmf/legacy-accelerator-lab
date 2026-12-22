#!/usr/bin/env python3
"""Read-only inspection of the exact 7820 variable observed on BIOS 2.52.1."""
import hashlib
import sys
from pathlib import Path

name = 'SocketCommonRcConfig-4402ca38-808f-4279-bcec-5baf8d59092f'
root = Path('/sys/firmware/efi/efivars')
if len(sys.argv) != 1:
    raise SystemExit('Usage: python3 inspect-efivar.py (on the target Linux host)')
if Path('/sys/class/dmi/id/product_name').read_text().strip() != 'Precision 7820 Tower':
    raise SystemExit('REFUSE: product mismatch')
if Path('/sys/class/dmi/id/bios_version').read_text().strip() != '2.52.1':
    raise SystemExit('REFUSE: BIOS mismatch')
matches = list(root.glob('SocketCommonRcConfig-*'))
if len(matches) != 1 or matches[0].name != name:
    raise SystemExit('REFUSE: variable identity ambiguous or changed')
raw = matches[0].read_bytes()
if len(raw) != 118 or raw[:4] != bytes.fromhex('07000000'):
    raise SystemExit('REFUSE: variable size/attributes changed')
body = raw[4:]
base = int.from_bytes(body[0:2], 'little')
size = int.from_bytes(body[4:6], 'little')
state = {(0, 0): 'BASELINE', (0x200, 4): 'APPLIED'}.get((base, size), 'UNKNOWN—DO NOT WRITE')
print(f'variable={name} bytes={len(raw)} attributes={raw[:4].hex()}')
print(f'MmiohBase@data+0x00(2)=0x{base:04x} MmiohSize@data+0x04(2)=0x{size:04x}')
print(f'state={state} sha256={hashlib.sha256(raw).hexdigest()}')
if state.startswith('UNKNOWN'):
    raise SystemExit(2)
