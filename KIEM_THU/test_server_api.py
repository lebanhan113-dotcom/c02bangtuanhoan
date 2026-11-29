import tempfile,subprocess,sys,os,time,requests
from pathlib import Path
D=Path(__file__).resolve().parent;td=tempfile.TemporaryDirectory();port=8986
secret='DemoSchoolSecret2026!'
env=dict(os.environ,HOA10_TEACHER_PASSWORD=secret,HOA10_DB_PATH=str(Path(td.name)/'results.db'))
p=subprocess.Popen([sys.executable,str(D/'server.py'),'--port',str(port)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
url=f'http://127.0.0.1:{port}'
try:
 for i in range(30):
  try:assert requests.get(url+'/api/status',timeout=1).json()['ok'];break
  except Exception:time.sleep(.15)
 else:raise RuntimeError('server not reachable')
 assert requests.get(url+'/',timeout=10).status_code==200
 assert requests.get(url+'/index.html',timeout=10).status_code==200
 assert requests.post(url+'/api/visit',json={'visitorId':'visit_test_01'},timeout=10).status_code==200
 assert requests.post(url+'/api/visit',json={'visitorId':'visit_test_01'},timeout=10).status_code==200
 assert requests.get(url+'/api/teacher/summary',timeout=10).status_code==401
 assert requests.get(url+'/api/teacher/summary',headers={'Authorization':'Bearer wrongpwd'},timeout=10).status_code==401
 x={'id':'submission-0001','visitorId':'visit_test_01','studentName':'Nguyễn Văn A','className':'10A1','kind':'Bài Đúng / Sai','mode':'tf','score':16,'maxScore':20,'correct':16,'total':20,'answers':[{'topic':0,'level':1,'correct':True}]}
 r=requests.post(url+'/api/submission',json=x,timeout=10);assert r.status_code==200,r.text
 r=requests.post(url+'/api/submission',json=x,timeout=10);assert r.status_code==200,r.text
 y=dict(x,id='submission-0002',kind='Đấu trường',mode='game',score=320,maxScore=500,correct=12,total=20)
 assert requests.post(url+'/api/submission',json=y,timeout=10).status_code==200
 k={'Authorization':'Bearer '+secret};s=requests.get(url+'/api/teacher/summary',headers=k,timeout=10).json()
 assert (s['pageViews'],s['uniqueVisitors'],s['uniqueStudents'],s['submissionCount'])==(2,1,1,2),s
 assert len(s['recent'])==2
 assert requests.get(url+'/api/teacher/export.csv',headers=k,timeout=10).status_code==200
 print('PASS server', {t:s[t] for t in ['pageViews','uniqueVisitors','uniqueStudents','submissionCount']})
finally:
 p.terminate();p.wait(timeout=5);td.cleanup()
