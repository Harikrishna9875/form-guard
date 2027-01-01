"""Generate a no-dependency HTML report from stored checks."""
from pathlib import Path
import json, sqlite3, html

def build_dashboard(db_path='formguard/data.db', output='formguard/dashboard.html'):
    rows=[]
    if Path(db_path).exists():
        with sqlite3.connect(db_path) as db:
            rows=db.execute('select target, checked_at, passed, result_json from checks order by id desc limit 100').fetchall()
    items=''.join(f'<tr><td>{html.escape(t)}</td><td>{html.escape(ts)}</td><td class="{"pass" if p else "fail"}">{"PASS" if p else "FAIL"}</td><td>{html.escape(json.loads(raw)["detail"])}</td></tr>' for t,ts,p,raw in rows)
    page=f'''<!doctype html><meta name="viewport" content="width=device-width"><title>FormGuard report</title><style>body{{font:16px system-ui;max-width:1100px;margin:40px auto;padding:0 20px;color:#10212b}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:12px;border-bottom:1px solid #ddd}}.pass{{color:#16805d;font-weight:700}}.fail{{color:#b42318;font-weight:700}}</style><h1>FormGuard monitoring report</h1><p>Latest checks for approved websites.</p><table><tr><th>Target</th><th>Checked</th><th>Status</th><th>Details</th></tr>{items}</table>'''
    path=Path(output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(page); return path
