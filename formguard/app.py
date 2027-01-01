"""Runnable local FormGuard product: monitor registration, checks and reports."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
import json, os
from engine import Store, check_form
from alerts import queue_alert

STORE = Store(os.getenv('FORMGUARD_DB', 'formguard/data.db'))
MONITORS = {}

class App(BaseHTTPRequestHandler):
    def send_json(self, code, value):
        raw=json.dumps(value).encode(); self.send_response(code); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def body(self):
        n=int(self.headers.get('Content-Length','0')); return json.loads(self.rfile.read(n) or b'{}')
    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/api/health': return self.send_json(200, {'status':'ok','monitors':len(MONITORS)})
        if path=='/api/monitors': return self.send_json(200, list(MONITORS.values()))
        return self.send_error(404)
    def do_POST(self):
        path=urlparse(self.path).path
        if path=='/api/monitors':
            data=self.body(); required={'name','target','fields'}
            if not required <= data.keys(): return self.send_json(400, {'error':'name, target and fields are required'})
            monitor={'id':str(len(MONITORS)+1), 'name':data['name'], 'target':data['target'], 'fields':data['fields']}; MONITORS[monitor['id']]=monitor
            return self.send_json(201, monitor)
        if path.startswith('/api/monitors/') and path.endswith('/check'):
            ident=path.split('/')[3]; monitor=MONITORS.get(ident)
            if not monitor: return self.send_json(404, {'error':'monitor not found'})
            result=check_form(monitor['target'], monitor['fields'], STORE); queue_alert(result)
            return self.send_json(200, {'monitor':monitor,'result':result.__dict__ | {'passed':result.passed}})
        return self.send_error(404)

if __name__=='__main__': HTTPServer(('127.0.0.1',8766),App).serve_forever()
