"""Alert and report adapters. Email delivery is isolated so it can be swapped for SMTP/API."""
from pathlib import Path
from datetime import datetime, timezone
import json

def build_alert(result):
    state = 'PASSED' if result.passed else 'FAILED'
    return {
        'subject': f'FormGuard {state}: {result.target}',
        'body': f"Target: {result.target}\nChecked: {result.checked_at}\nStatus: {state}\nDetails: {result.detail}",
    }

def queue_alert(result, directory='formguard/outbox'):
    """Persist an alert for an email worker; never silently discard a failure."""
    out = Path(directory); out.mkdir(parents=True, exist_ok=True)
    name = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '.json'
    path = out / name
    path.write_text(json.dumps(build_alert(result), indent=2) + '\n')
    return path
