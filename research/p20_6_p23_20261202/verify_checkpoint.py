import ast,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
manifest=json.loads((root/'CHECKPOINT_MANIFEST.json').read_text(encoding='utf-8'))
for name,expected in manifest.items():
    p=root/name
    assert p.resolve().is_relative_to(root) and p.is_file()
    assert hashlib.sha256(p.read_bytes()).hexdigest()==expected,name
    if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
    if p.suffix=='.json':json.loads(p.read_bytes())
print(f'CHECKPOINT VERIFIED {len(manifest)}/{len(manifest)} files')
