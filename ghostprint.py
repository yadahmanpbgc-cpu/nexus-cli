#!/usr/bin/env python3
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'lab'; BASE=ROOT.parent/'baseline.json'
def scan():
    ROOT.mkdir(exist_ok=True); out={}
    for f in sorted(ROOT.rglob('*')):
        if f.is_symlink() or not f.is_file(): continue
        try:
            with f.open('rb') as stream: digest=hashlib.file_digest(stream,'sha256').hexdigest()
            out[str(f.relative_to(ROOT))]={'sha256':digest,'mode':oct(f.stat().st_mode & 0o777)}
        except OSError as e: raise SystemExit(f'Scan incomplete: {e}')
    return out
p=argparse.ArgumentParser(description='GHOSTPRINT lab file integrity monitor');p.add_argument('action',choices=['baseline','check']);p.add_argument('--replace',action='store_true');a=p.parse_args()
if a.action=='baseline':
    if BASE.exists() and not a.replace: p.exit(1,'Baseline exists. Use --replace only after reviewing changes.\n')
    data=scan();BASE.write_text(json.dumps(data,indent=2));print(f'Baseline saved: {len(data)} files')
else:
    if not BASE.exists(): p.exit(1,'Create a baseline first.\n')
    old=json.loads(BASE.read_text());new=scan();count=0
    for key in sorted(old.keys()|new.keys()):
        status='ADDED' if key not in old else 'REMOVED' if key not in new else 'CHANGED' if old[key]!=new[key] else None
        if status: print(status,key);count+=1
    print(f'{count} changed paths. Changes are not proof of compromise.')
