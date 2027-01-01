import re
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
app = FastAPI()
class CheckRequest(BaseModel): url: str
@app.post('/')
@app.post('/api/check')
def check(request: CheckRequest):
    target=request.url.strip()
    if not target.startswith(('http://','https://')): raise HTTPException(400,'url must be an http or https URL')
    parsed=urlparse(target)
    if not parsed.hostname or not re.fullmatch(r'[A-Za-z0-9.-]+', parsed.hostname): raise HTTPException(400,'invalid website hostname')
    try:
        with urlopen(Request(target,headers={'User-Agent':'FormGuard/1.0'}),timeout=15) as response:
            body=response.read().lower(); status=response.status
        found=b'<form' in body
        return {'url':target,'page_loaded':status < 400,'form_found':found,'status_code':status,'checked':'page and form structure','passed':status < 400 and found}
    except Exception as exc:
        return {'url':target,'page_loaded':False,'form_found':False,'passed':False,'error':str(exc)}
