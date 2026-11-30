#!/usr/bin/env python3
"""Optional LAN server for Hóa học 10 WebApp (Python standard library only).
No cloud, external dependencies or hardcoded teacher credentials.
Run with HOA10_TEACHER_PASSWORD in environment. Put behind HTTPS for internet access.
"""
import argparse,csv,datetime as dt,hmac,io,json,math,os,sqlite3,sys,threading
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

HERE=Path(__file__).resolve().parent
APP_ROOT=HERE.parent
PWD=os.getenv('HOA10_TEACHER_PASSWORD','')
DB=os.getenv('HOA10_DB_PATH',str(HERE/'hoa10.sqlite3'))
lock=threading.RLock()

def connect():
 conn=sqlite3.connect(DB,timeout=15)
 conn.execute('PRAGMA busy_timeout=10000')
 conn.execute('PRAGMA journal_mode=WAL')
 return conn

def init():
 Path(DB).parent.mkdir(parents=True,exist_ok=True)
 with connect() as cn:
  cn.execute('CREATE TABLE IF NOT EXISTS visits (id TEXT PRIMARY KEY, first_seen TEXT NOT NULL, last_seen TEXT NOT NULL)')
  cn.execute('CREATE TABLE IF NOT EXISTS counters (id INTEGER PRIMARY KEY CHECK(id=1), page_views INTEGER NOT NULL DEFAULT 0)')
  cn.execute('INSERT OR IGNORE INTO counters(id,page_views) VALUES(1,0)')
  cn.execute('''CREATE TABLE IF NOT EXISTS submissions (id TEXT PRIMARY KEY, visitor_id TEXT, student_name TEXT NOT NULL,
    class_name TEXT NOT NULL, kind TEXT NOT NULL, mode TEXT NOT NULL, score INTEGER NOT NULL, max_score INTEGER NOT NULL,
    correct INTEGER NOT NULL, total INTEGER NOT NULL, created_at TEXT NOT NULL, saved_at TEXT NOT NULL,
    answers_json TEXT NOT NULL)''')
  cn.execute('CREATE INDEX IF NOT EXISTS idx_submissions_saved ON submissions(saved_at)')
 try:os.chmod(DB,0o600)
 except OSError:pass

def clean(t,n=120):
 if not isinstance(t,str):return ''
 return ''.join(c for c in t.strip() if c.isprintable())[:n]

def integer(x,lo,hi):
 if isinstance(x,bool):raise ValueError('boolean is not a valid number')
 v=int(x)
 if v<lo or v>hi:raise ValueError('invalid numeric range')
 return v

class Handler(BaseHTTPRequestHandler):
 server_version='Hoa10SchoolServer/1.0'
 def log_message(self,*args):pass  # no IP data in application logs
 def send(self,status,body,ctype='application/json; charset=utf-8'):
  if isinstance(body,dict):body=json.dumps(body,ensure_ascii=False,separators=(',',':')).encode()
  elif isinstance(body,str):body=body.encode('utf-8')
  self.send_response(status)
  self.send_header('Content-Type',ctype)
  self.send_header('Content-Length',str(len(body)))
  self.send_header('Cache-Control','no-store')
  self.send_header('X-Content-Type-Options','nosniff')
  self.send_header('Referrer-Policy','no-referrer')
  self.send_header('X-Frame-Options','SAMEORIGIN')
  self.end_headers();self.wfile.write(body)
 def auth(self):
  t=self.headers.get('Authorization','')
  return t.startswith('Bearer ') and hmac.compare_digest(t[7:].encode(),PWD.encode())
 def require_auth(self):
  if self.auth():return True
  self.send(401,{'error':'Cần mật khẩu giáo viên hợp lệ.'});return False
 def do_GET(self):
  path=urlparse(self.path).path
  if path in ('/','/index.html'):
   with lock,connect() as cn:cn.execute('UPDATE counters SET page_views=page_views+1 WHERE id=1')
   self.send(200,(APP_ROOT/'index.html').read_bytes(),'text/html; charset=utf-8');return
  if path.startswith('/Tai_nguyen_WebApp/'):
   fn=path.split('/')[-1]
   if fn not in ('du_lieu_de_thi.js','luyen-de.css'):
    self.send(404,{'error':'Không cung cấp tài nguyên máy chủ riêng tư.'});return
   f=HERE/fn
   if not f.is_file():self.send(404,{'error':'Thiếu tệp giao diện.'});return
   ctype='text/javascript; charset=utf-8' if fn.endswith('.js') else 'text/css; charset=utf-8'
   self.send(200,f.read_bytes(),ctype);return
  if path=='/api/status':self.send(200,{'ok':True,'service':'Hoa10SchoolServer','multiDevice':True});return
  if path=='/api/teacher/summary':
   if not self.require_auth():return
   with lock,connect() as cn:
    views=cn.execute('SELECT page_views FROM counters WHERE id=1').fetchone()[0]
    unique_visitors=cn.execute('SELECT COUNT(*) FROM visits').fetchone()[0]
    unique_students=cn.execute("SELECT COUNT(DISTINCT lower(trim(student_name))||'|'||lower(trim(class_name))) FROM submissions").fetchone()[0]
    count=cn.execute('SELECT COUNT(*) FROM submissions').fetchone()[0]
    rows=cn.execute('SELECT created_at,student_name,class_name,kind,score,max_score,correct,total FROM submissions ORDER BY saved_at DESC LIMIT 150').fetchall()
   recent=[dict(zip(['createdAt','studentName','className','kind','score','maxScore','correct','total'],row)) for row in rows]
   self.send(200,{'pageViews':views,'uniqueVisitors':unique_visitors,'uniqueStudents':unique_students,'submissionCount':count,'recent':recent});return
  if path=='/api/teacher/export.csv':
   if not self.require_auth():return
   with lock,connect() as cn:rows=cn.execute('SELECT created_at,student_name,class_name,kind,score,max_score,correct,total FROM submissions ORDER BY saved_at DESC').fetchall()
   out=io.StringIO();writer=csv.writer(out);writer.writerow(['Thời gian','Học sinh','Lớp','Loại bài','Điểm','Điểm tối đa','Đúng','Tổng'])
   for row in rows:
    writer.writerow([("'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x) for x in row])
   self.send(200,'\ufeff'+out.getvalue(),'text/csv; charset=utf-8');return
  self.send(404,{'error':'Không tìm thấy đường dẫn.'})
 def do_POST(self):
  path=urlparse(self.path).path
  origin=self.headers.get('Origin')
  if origin:
   expected='http://'+self.headers.get('Host','')
   # HTTPS reverse-proxy must preserve TLS at host and set HTTPS on origin
   if origin not in (expected,'https://'+self.headers.get('Host','')):
    self.send(403,{'error':'Khác nguồn.'});return
  if self.headers.get('Content-Type','').split(';')[0].strip().lower()!='application/json':self.send(415,{'error':'Yêu cầu JSON.'});return
  try:
   size=integer(self.headers.get('Content-Length',0),1,24000)
   payload=json.loads(self.rfile.read(size))
   if not isinstance(payload,dict):raise ValueError('Must be object')
   if path=='/api/visit':
    vid=clean(payload.get('visitorId'),100)
    if len(vid)<8:raise ValueError('invalid visitor ID')
    now=dt.datetime.now(dt.timezone.utc).isoformat()
    with lock,connect() as cn:cn.execute('INSERT INTO visits (id,first_seen,last_seen) VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET last_seen=excluded.last_seen',(vid,now,now))
    self.send(200,{'ok':True});return
   if path=='/api/submission':
    uid=clean(payload.get('id'),100);name=clean(payload.get('studentName'),70);clazz=clean(payload.get('className'),30)
    kind=clean(payload.get('kind'),100);mode=clean(payload.get('mode'),20);visitor=clean(payload.get('visitorId'),100)
    if len(uid)<6 or len(name)<2 or len(clazz)<2 or mode not in ('game','practice','exam','tf'):raise ValueError('Invalid student or mode')
    total=integer(payload.get('total'),1,1000);maxs=integer(payload.get('maxScore'),1,5000);score=float(payload.get('score'));
    if not math.isfinite(score) or not (0<=score<=maxs):raise ValueError('Invalid score')
    correct=integer(payload.get('correct'),0,total)
    created=clean(payload.get('createdAt'),60);now=dt.datetime.now(dt.timezone.utc).isoformat();answers=payload.get('answers',[])
    if not isinstance(answers,list) or len(answers)>1000:raise ValueError('Invalid answers')
    answers_json=json.dumps(answers,ensure_ascii=False,separators=(',',':'))[:14000]
    with lock,connect() as cn:
     cn.execute('''INSERT OR IGNORE INTO submissions(id,visitor_id,student_name,class_name,kind,mode,score,max_score,correct,total,created_at,saved_at,answers_json)
     VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)''',(uid,visitor,name,clazz,kind,mode,score,maxs,correct,total,created or now,now,answers_json))
    self.send(200,{'ok':True,'status':'saved'});return
   self.send(404,{'error':'Không tìm thấy đường dẫn.'})
  except (ValueError,TypeError,json.JSONDecodeError,UnicodeDecodeError) as ex:self.send(400,{'error':str(ex)[:140]})
  except Exception as ex:self.send(500,{'error':'Không thể lưu. Hãy liên hệ quản trị viên.'})

if __name__=='__main__':
 pa=argparse.ArgumentParser(description='WebApp 5 trò chơi Hóa học 10 – lưu tập trung');pa.add_argument('--host',default='127.0.0.1');pa.add_argument('--port',default=8765,type=int)
 args=pa.parse_args()
 if len(PWD)<12:
  print('Bắt buộc đặt HOA10_TEACHER_PASSWORD dài tối thiểu 12 ký tự trước khi chạy.',file=sys.stderr);sys.exit(2)
 init()
 print(f'Phục vụ WebApp tại http://{args.host}:{args.port} – cơ sở dữ liệu: {DB}',flush=True)
 try:ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
 except KeyboardInterrupt:pass
