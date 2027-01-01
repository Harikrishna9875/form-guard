import os
from fastapi import FastAPI
app = FastAPI()
@app.get('/')
@app.get('/api/health')
def health():
    return {'status':'ok','service':'formguard-api','database_configured':bool(os.getenv('DATABASE_URL')),'email_configured':bool(os.getenv('RESEND_API_KEY'))}
