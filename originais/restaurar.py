from pathlib import Path
from hashlib import sha256

root = Path(__file__).resolve().parent
for name, digest in {
    'destino-ocupado.pdf': '6b5f59dec43b5ae25527e791b3756c2166d0a2eaa7941aff6cd391eef770d42e',
    'financeiro-v2.pdf': 'bd0365d4112b67003902b362532dabbec5d7b6fe69aa3ea56df9a552a42b94cb'
}.items():
    data = b''.join(p.read_bytes() for p in sorted(root.glob(name + '.part*')))
    if sha256(data).hexdigest() != digest:
        raise ValueError('Partes incompletas ou alteradas para ' + name)
    out = root / 'completos' / name
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(data)
    print(out)
