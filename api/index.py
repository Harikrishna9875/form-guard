"""Vercel-compatible API surface for the FormGuard production build.

Persistence and email are injected through environment variables in deployment;
the API refuses to pretend a check was stored when those services are absent.
"""
import json, os
from urllib.request import Request, urlopen
from urllib.parse import urlparse
import re
from http.server import BaseHTTPRequestHandler

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/health':
            self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers()
            self.wfile.write(json.dumps({'status':'ok','service':'formguard-api','database_configured':bool(os.getenv('DATABASE_URL')),'email_configured':bool(os.getenv('RESEND_API_KEY'))}).encode()); return
        self.send_error(404)

    def do_POST(self):
        if self.path != '/api/check': return self.send_error(404)
        try:
            size=int(self.headers.get('Content-Length','0'))
            data=json.loads(self.rfile.read(size) or b'{}')
            target=str(data.get('url','')).strip()
            if not target.startswith(('http://','https://')):
                return self.send_json(400, {'error':'url must be an http or https URL'})
            parsed=urlparse(target)
            if not parsed.netloc or not re.fullmatch(r'[A-Za-z0-9.-]+(?::[0-9]+)?', parsed.netloc):
                return self.send_json(400, {'error':'invalid website hostname'})
            req=Request(target,headers={'User-Agent':'FormGuard/1.0'})
            with urlopen(req,timeout=15) as response:
                body=response.read().lower(); status=response.status
            has_form=b'<form' in body
            result={'url':target,'page_loaded':status < 400,'form_found':has_form,'status_code':status,'checked':'page and form structure','passed':status < 400 and has_form}
            self.send_json(200,result)
        except Exception as exc:
            self.send_json(502, {'url':data.get('url','') if 'data' in locals() else '', 'page_loaded':False, 'form_found':False, 'passed':False, 'error':str(exc)})

    def send_json(self, code, value):
        raw=json.dumps(value).encode(); self.send_response(code); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
