#!/usr/bin/env python3
import argparse, sqlite3, json, subprocess
from pathlib import Path
from datetime import datetime, timezone
DB=Path(__file__).with_name('phantom.db')
def capture():
    data={}
    for name,cmd in [('listeners',['ss','-H','-lntu']),('services',['systemctl','list-units','--type=service','--state=running','--no-legend','--no-pager','--plain'])]:
        try:
            r=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
            if r.returncode: raise RuntimeError(r.stderr.strip())
            data[name]=sorted(set(r.stdout.splitlines()))
        except (OSError,RuntimeError,subprocess.TimeoutExpired) as e: print(f'{name} unavailable: {e}')
    return data
p=argparse.ArgumentParser(description='PHANTOM BLUE local security snapshots');p.add_argument('action',choices=['snapshot','history','compare']);a=p.parse_args()
with sqlite3.connect(DB) as db:
    db.execute('CREATE TABLE IF NOT EXISTS snapshots(id INTEGER PRIMARY KEY, time TEXT, data TEXT)')
    if a.action=='snapshot':
        data=capture()
        if not data: p.exit(1,'No usable observations\n')
        db.execute('INSERT INTO snapshots(time,data) VALUES (?,?)',(datetime.now(timezone.utc).isoformat(),json.dumps(data)));print('Snapshot saved:',', '.join(data))
    elif a.action=='history':
        for row in db.execute('SELECT id,time FROM snapshots ORDER BY id'): print(*row)
    else:
        rows=db.execute('SELECT id,data FROM snapshots ORDER BY id DESC LIMIT 2').fetchall()
        if len(rows)<2: p.exit(1,'Take two snapshots first.\n')
        new,old=[json.loads(r[1]) for r in rows];print(f'Comparing {rows[1][0]} -> {rows[0][0]}')
        for key in sorted(new.keys()|old.keys()):
            if key not in new or key not in old: print(key,': unavailable in one snapshot');continue
            print(key)
            for x in sorted(set(new[key])-set(old[key])): print('+',x)
            for x in sorted(set(old[key])-set(new[key])): print('-',x)
            if new[key]==old[key]: print('No change')
