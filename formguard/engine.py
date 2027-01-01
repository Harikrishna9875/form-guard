"""A dependency-light monitoring engine for approved website forms.

The first production slice uses an explicit test URL and fields. Browser automation
can be added as an adapter later; the result model and reporting stay the same.
"""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from pathlib import Path
import json, sqlite3

@dataclass
class MonitorResult:
    target: str
    checked_at: str
    page_loaded: bool
    submission_succeeded: bool
    status_code: int | None
    detail: str

    @property
    def passed(self):
        return self.page_loaded and self.submission_succeeded

class Store:
    def __init__(self, path='formguard/data.db'):
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute('create table if not exists checks (id integer primary key, target text, checked_at text, passed integer, result_json text)')

    def save(self, result):
        with sqlite3.connect(self.path) as db:
            db.execute('insert into checks(target,checked_at,passed,result_json) values(?,?,?,?)',
                       (result.target, result.checked_at, int(result.passed), json.dumps(asdict(result))))

def check_form(target, fields, store=None, timeout=15):
    now = datetime.now(timezone.utc).isoformat()
    page_loaded = False; submitted = False; code = None; detail = ''
    try:
        get = Request(target, headers={'User-Agent': 'FormGuard/0.1'})
        with urlopen(get, timeout=timeout) as response:
            code = response.status; body = response.read().lower()
            page_loaded = response.status < 400 and b'<form' in body
        if not page_loaded:
            detail = 'Page loaded, but no form element was found.'
        else:
            payload = urlencode(fields).encode()
            post = Request(target, data=payload, headers={'User-Agent': 'FormGuard/0.1', 'Content-Type': 'application/x-www-form-urlencoded'})
            with urlopen(post, timeout=timeout) as response:
                code = response.status; response.read(); submitted = response.status < 400
            detail = 'Form page and test submission passed.' if submitted else 'Submission returned an error.'
    except Exception as exc:
        detail = f'Check failed: {exc}'
    result = MonitorResult(target, now, page_loaded, submitted, code, detail)
    if store: store.save(result)
    return result

def write_report(result, path='formguard/latest_report.json'):
    output = asdict(result) | {'passed': result.passed}
    destination = Path(path); destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, indent=2) + '\n')
    return destination
