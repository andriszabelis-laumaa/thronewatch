"""Thronewatch on-demand reader. Run with Python 3.12 and bittensor 11.3.15."""
import argparse, csv, json, mimetypes, re, subprocess, sys, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from read_finney import IDS, LITE, METRIC, SDK

BASE = Path(__file__).resolve().parent
DIST = BASE / 'dist'

def validate(d):
    if not (d['source']==LITE and d['metric']==METRIC and d['sdk']==SDK
            and type(d['block'])==int and d['block']>0
            and re.fullmatch('0x[0-9a-f]{64}', d['block_hash'])
            and tuple(r['id'] for r in d['rows'])==IDS):
        raise ValueError('Incompatible response')
    for r in d['rows']:
        n,t=int(r['largest_rao']),int(r['total_rao'])
        if not (0<n<=t and 1<=r['groups']<=r['eligible'] and
                re.fullmatch(r'[0-9]{1,3}\.[0-9]{6}',r['share_pct']) and
                abs(100*n/t-float(r['share_pct']))<=0.00000051):
            raise ValueError('Invalid share')
    age=(datetime.now(timezone.utc)-datetime.fromisoformat(d['utc'])).total_seconds()
    if not -30<=age<=300:
        raise ValueError('Stale block')
    return d

def fetch(timeout=72):
    result=subprocess.run([sys.executable,str(BASE/'read_finney.py')],capture_output=True,
                          text=True,timeout=timeout,cwd=BASE)
    if result.returncode==2:
        raise TimeoutError
    if result.returncode:
        raise RuntimeError('SDK unavailable')
    return validate(json.loads(result.stdout))

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def send(self,status,body,kind='application/json'):
        if not isinstance(body,bytes):
            body=json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; frame-ancestors 'self'; object-src 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError,ConnectionResetError):
            pass

    def allowed(self):
        return self.headers.get('Host')==self.server.authority
    def do_GET(self):
        if not self.allowed():
            return self.send(403,{'error':'host'})
        name=urlsplit(self.path).path
        if name in ('/','/index.html','/b/','/b/index.html'):
            b=(DIST/'index.html').read_bytes().replace(b'data-reader="static"',b'data-reader="local"',1)
            b=b.replace(b'This web demo does not refresh from the network.',b'Use Read one block to request a new finalized block.')
            b=b.replace(b'This web demo shows a saved Finney reading; it does not refresh from the network.',b'Use Read one block to request a new finalized block.')
            return self.send(200,b,'text/html; charset=utf-8')
        if name in ('/a/','/a/index.html'):
            return self.send(200,(DIST/'a/index.html').read_bytes(),'text/html; charset=utf-8')
        if not re.fullmatch(r'/(?:b/(?:evidence|pilot|readings)|a)/[A-Za-z0-9][a-zA-Z0-9._-]*', name):
            return self.send(404,{})
        path=DIST/name[1:]
        if not path.is_file() or not path.resolve().is_relative_to(DIST):
            return self.send(404,{})
        return self.send(200,path.read_bytes(),mimetypes.guess_type(path)[0] or 'application/octet-stream')

    def do_POST(self):
        if not (self.allowed() and self.headers.get('Origin')=='http://'+self.server.authority
                and self.headers.get('X-Thronewatch')=='read' and self.path=='/api/read'
                and self.headers.get('Content-Length','0')=='0' and not self.headers.get('Transfer-Encoding')):
            return self.send(403,{'error':'origin'})
        if not self.server.guard.acquire(blocking=False):
            return self.send(429,{'error':'busy'})
        try:
            if time.monotonic()<self.server.until:
                return self.send(429,{'error':'cooldown'})
            self.server.until=time.monotonic()+60
            try:
                data=fetch(self.server.limit)
            except (subprocess.TimeoutExpired,TimeoutError):
                return self.send(504,{'error':'timeout'})
            except (ValueError,KeyError,TypeError):
                return self.send(502,{'error':'incompatible'})
            except Exception:
                return self.send(503,{'error':'unavailable'})
            return self.send(200,data)
        finally:
            self.server.guard.release()

def server(port=8765,limit=72):
    app=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    app.authority='127.0.0.1:'+str(app.server_port)
    app.guard=threading.Lock()
    app.limit=limit
    app.until=0
    return app

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--port',type=int,default=8765)
    args.add_argument('--timeout-test',action='store_true',help='Terminate the worker before connection to check timeout handling.')
    opt=args.parse_args()
    with server(opt.port,0.001 if opt.timeout_test else 72) as app:
        print('Open http://'+app.authority+'/',flush=True)
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
