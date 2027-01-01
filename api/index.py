"""Vercel-compatible API surface for the FormGuard production build.

Persistence and email are injected through environment variables in deployment;
the API refuses to pretend a check was stored when those services are absent.
"""
import json, os
from http.server import BaseHTTPRequestHandler

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/health':
            self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers()
            self.wfile.write(json.dumps({'status':'ok','service':'formguard-api','database_configured':bool(os.getenv('DATABASE_URL')),'email_configured':bool(os.getenv('RESEND_API_KEY'))}).encode()); return
        self.send_error(404)

    def do_POST(self):
        if self.path != '/api/health': return self.send_error(404)
        self.send_response(405); self.send_header('Content-Type','application/json'); self.end_headers()
        self.wfile.write(b'{"error":"health is read-only"}')
