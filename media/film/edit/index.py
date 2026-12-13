"""Index this public production tree for the editable archive. Never include caches or scratch."""
import hashlib, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
index=root/'records/files.json'
allowed={'audio','box','captions','captures','coast','edit','fonts','posters','previews','records','README.md'}
data={}
for path in sorted(root.rglob('*')):
    name=path.relative_to(root)
    if not path.is_file() or '__pycache__' in name.parts or path==index:continue
    assert name.parts[0] in allowed and not path.is_symlink() and not path.name.startswith('.'),name
    data[name.as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
index.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(len(data),'production assets and records')
