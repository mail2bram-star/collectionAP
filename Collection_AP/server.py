#!/usr/bin/env python3
"""Collection AP: private, dependency-free reference server for a small collection.

Default: loopback only. For remote use, put behind HTTPS and set BD_PASSWORD.
Never exposes source files, SQLite database, or backups as static files.
"""
from __future__ import annotations
import argparse, base64, binascii, collections, hmac, json, os, re, secrets
import sqlite3, sys, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parent
MAX_BODY=35*1024*1024
STATUSES={'collection','a_vendre','vendu','souhaite','reference','archive'}
TYPES={'album','integrale','lot','document','revue','repere'}
LOCK=threading.Lock()
FAILURES=collections.defaultdict(list)

def valid_url(s: str, image: bool=False) -> bool:
    if not s:return True
    if not isinstance(s,str):return False
    if image and re.fullmatch(r'data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+',s):return True
    u=urlparse(s)
    return u.scheme in ('http','https') and bool(u.hostname)

def validate(d: dict) -> None:
    if not isinstance(d,dict) or d.get('format')!='collection-ap' or d.get('version')!=1:
        raise ValueError('Format de sauvegarde incompatible.')
    if not isinstance(d.get('records'),list) or len(d['records'])>20000:
        raise ValueError('Liste de fiches invalide (maximum 20 000).')
    for key in ('sources','activity','authorDirectory'):
        if not isinstance(d.get(key),list):raise ValueError('Structure invalide : '+key)
    if not isinstance(d.get('revision'),int) or d['revision']<0:raise ValueError('Revision invalide.')
    ids=set()
    for r in d['records']:
        if not isinstance(r,dict):raise ValueError('Fiche invalide.')
        rid=r.get('id');title=r.get('title')
        if not isinstance(rid,str) or not rid or len(rid)>100 or rid in ids:
            raise ValueError('Identifiant absent ou duplique.')
        ids.add(rid)
        if not isinstance(title,str) or not title.strip() or len(title)>1000:raise ValueError('Titre invalide.')
        if r.get('type') not in TYPES or r.get('status') not in STATUSES:raise ValueError('Type ou statut invalide.')
        if not isinstance(r.get('authors'),list) or not all(isinstance(a,str) for a in r['authors']):raise ValueError('Auteurs invalides.')
        if not isinstance(r.get('sourceRefs'),list) or not isinstance(r.get('issues'),list):raise ValueError('Provenance invalide.')
        for k in ('publicationYear','seriesYear'):
            v=r.get(k)
            if v is not None and (isinstance(v,bool) or not isinstance(v,int) or not 1000<=v<=2100):raise ValueError('Annee invalide.')
        for k in ('salePrice','purchasePrice','valuationLow','valuationHigh'):
            v=r.get(k)
            if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not 0<=v<1e12):raise ValueError('Montant invalide.')
        if r.get('valuationLow') is not None and r.get('valuationHigh') is not None and r['valuationLow']>r['valuationHigh']:raise ValueError('Fourchette inversee.')
        for k in ('cover','coverSource','bedethequeUrl'):
            if not valid_url(r.get(k,''),k=='cover'):raise ValueError('URL invalide.')
    for s in d['sources']:
        if not isinstance(s,dict) or not isinstance(s.get('name'),str) or not isinstance(s.get('lines'),list):raise ValueError('Source invalide.')

def connection():
    conn=sqlite3.connect(DB,timeout=15)
    conn.execute('PRAGMA journal_mode=WAL')
    conn.execute('PRAGMA synchronous=FULL')
    return conn

def init_db():
    DB.parent.mkdir(parents=True,exist_ok=True)
    with connection() as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS catalogue (id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER NOT NULL, payload TEXT NOT NULL)')
        if not conn.execute('SELECT 1 FROM catalogue WHERE id=1').fetchone():
            raw=(ROOT/'data/catalogue.json').read_text(encoding='utf-8');d=json.loads(raw);validate(d)
            conn.execute('INSERT INTO catalogue VALUES (1,?,?)',(d['revision'],raw))
    try:os.chmod(DB,0o600)
    except OSError:pass

def read_state():
    with connection() as conn:return conn.execute('SELECT revision,payload FROM catalogue WHERE id=1').fetchone()

class Handler(BaseHTTPRequestHandler):
    server_version='CollectionAP/1.0'
    def respond(self,status,payload,content_type='application/json; charset=utf-8',extra=None):
        if isinstance(payload,dict):payload=json.dumps(payload,ensure_ascii=False)
        data=payload.encode('utf-8') if isinstance(payload,str) else payload
        self.send_response(status)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: https: http:; connect-src 'self' https://openlibrary.org; font-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
        if extra:
            for k,v in extra.items():self.send_header(k,v)
        self.end_headers();self.wfile.write(data)
    def check_host(self):
        try:host=urlparse('//'+self.headers.get('Host','')).hostname
        except ValueError:host=None
        if host not in ALLOWED_HOSTS:
            self.respond(403,{'error':'Host non autorise. Configurer BD_ALLOWED_HOSTS.'});return False
        return True
    def authorized(self):
        if not self.check_host():return False
        if not PASSWORD:return True
        addr=self.client_address[0];now=time.monotonic()
        FAILURES[addr]=[x for x in FAILURES[addr] if now-x<60]
        if len(FAILURES[addr])>=12:self.respond(429,{'error':'Trop de tentatives. Reessayer dans une minute.'});return False
        auth=self.headers.get('Authorization','')
        try:
            decoded=base64.b64decode(auth[6:],validate=True).decode('utf-8') if auth.startswith('Basic ') else ''
            user,sep,pw=decoded.partition(':')
            good=hmac.compare_digest(user.encode(),USERNAME.encode()) and hmac.compare_digest(pw.encode(),PASSWORD.encode())
        except (binascii.Error,UnicodeError,ValueError):good=False
        if not good:
            if auth:FAILURES[addr].append(now)
            self.respond(401,{'error':'Authentification requise.'},extra={'WWW-Authenticate':'Basic realm="Collection AP", charset="UTF-8"'});return False
        return True
    def do_GET(self):
        if not self.authorized():return
        path=urlparse(self.path).path
        if path in ('/','/index.html'):
            html=(ROOT/'index.html').read_text(encoding='utf-8').replace('<meta name="storage-mode" content="local">','<meta name="storage-mode" content="server">')
            self.respond(200,html,'text/html; charset=utf-8')
        elif path=='/api/state':
            rev,payload=read_state();self.respond(200,payload,extra={'ETag':str(rev)})
        elif path=='/health':self.respond(200,{'status':'ok'})
        elif path=='/favicon.ico':self.respond(204,b'','image/x-icon')
        else:self.respond(404,{'error':'Introuvable.'})
    def do_PUT(self):
        if not self.authorized():return
        if urlparse(self.path).path!='/api/state':self.respond(404,{'error':'Introuvable.'});return
        if self.headers.get('Sec-Fetch-Site')=='cross-site':self.respond(403,{'error':'Origine refusee.'});return
        origin=self.headers.get('Origin')
        if origin and urlparse(origin).netloc!=self.headers.get('Host'):
            self.respond(403,{'error':'Origine refusee.'});return
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':
            self.respond(415,{'error':'JSON requis.'});return
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=MAX_BODY:self.respond(413,{'error':'Taille invalide (maximum 35 Mo).'});return
            raw=self.rfile.read(length).decode('utf-8')
            d=json.loads(raw,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('Non-finite JSON number')))
            validate(d)
            expected=int(self.headers.get('If-Match','-1'))
        except (ValueError,TypeError,UnicodeError,KeyError) as e:
            self.respond(400,{'error':str(e)});return
        with LOCK:
            try:
                with connection() as conn:
                    conn.execute('BEGIN IMMEDIATE')
                    rev,old=conn.execute('SELECT revision,payload FROM catalogue WHERE id=1').fetchone()
                    if expected!=rev or d['revision']!=rev+1:
                        conn.rollback();self.respond(409,{'error':'Conflit de revision. Rechargez la page.'});return
                    BACKUPS.mkdir(parents=True,exist_ok=True)
                    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
                    target=BACKUPS/f'collection-{stamp}-r{rev}.json'
                    target.write_text(old,encoding='utf-8')
                    try:os.chmod(target,0o600)
                    except OSError:pass
                    conn.execute('UPDATE catalogue SET revision=?,payload=? WHERE id=1',(d['revision'],json.dumps(d,ensure_ascii=False,separators=(',',':'))))
                for p in sorted(BACKUPS.glob('collection-*.json'))[:-20]:p.unlink(missing_ok=True)
                self.respond(200,{'ok':True,'revision':d['revision']})
            except (OSError,sqlite3.Error) as e:
                print('Storage error:',e,file=sys.stderr);self.respond(500,{'error':'Erreur de stockage. Modification non confirmee.'})
    def do_OPTIONS(self):self.respond(405,{'error':'Cross-origin requests are not supported.'})

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Collection AP - serveur prive')
    p.add_argument('--host',default='127.0.0.1');p.add_argument('--port',type=int,default=int(os.environ.get('PORT','8765')))
    p.add_argument('--data-dir',default=os.environ.get('BD_DATA_DIR',str(ROOT/'storage')))
    args=p.parse_args();PASSWORD=os.environ.get('BD_PASSWORD','');USERNAME=os.environ.get('BD_USERNAME','collection')
    local=args.host in ('127.0.0.1','localhost','::1')
    if not local and len(PASSWORD)<16:p.error('Pour un acces reseau, definir BD_PASSWORD (au moins 16 caracteres).')
    if ':' in USERNAME:p.error('BD_USERNAME ne peut pas contenir deux-points.')
    ALLOWED_HOSTS={'localhost','127.0.0.1','::1'}|{x.strip() for x in os.environ.get('BD_ALLOWED_HOSTS','').split(',') if x.strip()}
    if args.host not in ('0.0.0.0','::'):ALLOWED_HOSTS.add(args.host)
    DB=Path(args.data_dir).resolve()/'collection.sqlite3';BACKUPS=DB.parent/'backups'
    init_db()
    print(f'Collection AP : http://{args.host}:{args.port}',flush=True)
    print('Donnees :',DB,flush=True)
    if not local:print('Acces reseau : placer derriere HTTPS. Ne pas exposer ce serveur HTTP directement sur Internet.',flush=True)
    try:ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
    except KeyboardInterrupt:print('\nServeur arrete.')
