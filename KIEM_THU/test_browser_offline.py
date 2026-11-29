from playwright.sync_api import sync_playwright
from pathlib import Path
D=Path('/mnt/data/webapp_5games_plus')
errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':1380,'height':900},accept_downloads=True);page.set_default_timeout(7000)
 page.on('pageerror',lambda exc:errors.append(str(exc)))
 page.on('dialog',lambda d:d.accept())
 page.evaluate("() => {Object.defineProperty(window,'localStorage',{configurable:true,value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=v},removeItem(k){delete this.data[k]}}}); return true;}")
 page.set_content((D/'index.html').read_text(encoding='utf8'),wait_until='domcontentloaded')
 assert page.locator('.game-hub-card').count()==5
 print('PASS START',flush=True)
 page.locator('[data-action="studentProfile"]').first.click();page.locator('#studentName').fill('Nguyễn Minh Anh');page.locator('#studentClass').fill('10A1');page.locator('#studentProfileForm button[type=submit]').click()
 print('PASS PROFILE',flush=True)
 page.locator('[data-action="navigate"][data-value="truefalse"]').first.click();page.locator('#tfCount').select_option('5');page.locator('[data-action="startTF"]').click()
 for k in range(5):
  assert page.locator('.tf-assertion').count()==4
  for j in range(4):page.locator(f'[data-action="tfSelect"][data-statement="{j}"][data-value="true"]').click()
  page.locator('[data-action="tfSubmit"]').click()
  assert page.locator('.tf-explanation').count()==4
  page.locator('[data-action="tfNext"]').click()
 assert page.locator('.tf-review-row').count()==20
 print('PASS 5 TRUE FALSE SETS',flush=True)
 page.locator('[data-action="navigate"][data-value="practice"]').first.click()
 page.locator('#quizCount').select_option('5');page.locator('[data-action="startExam"]').click()
 for i in range(5):page.locator('button[data-action="answer"]:not([disabled])').first.click()
 assert page.locator('.review-full').count()==5
 assert page.locator('.review-opt').count()==20
 assert page.locator('.review-explain').count()==5
 print('PASS EXAM FULL REVIEW',flush=True)
 page.locator('[data-action="navigate"][data-value="progress"]').first.click()
 assert page.locator('[data-action="openHistory"]').count()==2
 page.locator('[data-action="openHistory"]').first.click()
 assert page.locator('.review-full').count()>0
 print('PASS HISTORY REVIEW',flush=True)
 page.locator('[data-action="navigate"][data-value="game"]').first.click()
 for game,num in [('kingdom',15),('detective',20),('race',20),('lab',20),('arena',20)]:
  page.locator(f'[data-action="chooseGame"][data-value="{game}"]').first.click()
  page.locator('#gameTime').select_option('0');page.locator('[data-action="startGame"]').click()
  assert page.locator('.question-shell').count()==1,game
  for i in range(num):
   assert page.locator('[data-action="answer"]:not([disabled])').count()==4,(game,i)
   page.locator('[data-action="answer"]:not([disabled])').first.click()
   assert page.locator('.feedback').count()==1
   page.locator('[data-action="nextQuestion"]').click()
  assert page.locator('.review-full').count()==num,(game,'full review')
  print('PASS GAME',game,num,flush=True)
  page.locator('[data-action="navigate"][data-value="game"]').first.click()
 page.locator('[data-action="setRole"][data-value="teacher"]').first.click()
 page.locator('[data-action="navigate"][data-value="tfadmin"]').first.click()
 assert page.locator('.tf-list details').count()==20
 f=page.locator('#tfTeacherForm');f.locator('input[name="stem"]').fill('Nhận định về nguyên tố Na và Mg')
 for j in range(4):
  f.locator(f'textarea[name="s{j}"]').fill(f'Nhận định kiểm thử số {j+1}.')
  f.locator(f'textarea[name="w{j}"]').fill('Đây là lời giải kiểm thử về bảng tuần hoàn.')
 f.locator('button[type=submit]').click();assert page.locator('.tf-list details').count()==21
 print('PASS TEACHER ADD TF',flush=True)
 page.locator('[data-action="navigate"][data-value="help"]').first.click()
 assert page.locator('.guide-detail').count()>=12
 print('PASS HELP',flush=True)
 saved=page.evaluate('localStorage.data')
 page.set_content((D/'index.html').read_text(encoding='utf8'),wait_until='domcontentloaded')
 page.locator('[data-action="studentProfile"]').first.click()
 assert page.locator('#studentName').input_value()=='Nguyễn Minh Anh'
 assert page.locator('#studentClass').input_value()=='10A1'
 print('PASS PERSISTENCE',flush=True)
 page.screenshot(path=str(D/'desktop_profile.png'),full_page=True)
 mob=b.new_page(viewport={'width':390,'height':844});mob.on('pageerror',lambda exc:errors.append('mobile '+str(exc)))
 mob.evaluate("() => {Object.defineProperty(window,'localStorage',{configurable:true,value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=v}}}); return true;}")
 mob.set_content((D/'index.html').read_text(encoding='utf8'),wait_until='domcontentloaded')
 mob.locator('[data-action="navigate"][data-value="help"]').first.click()
 width=mob.evaluate('({a:document.documentElement.scrollWidth,b:document.documentElement.clientWidth})');print('MOBILE',width,flush=True)
 assert width['a']<=width['b']+4
 mob.screenshot(path=str(D/'mobile_help.png'),full_page=True)
 b.close()
print('ERRORS',errors,flush=True)
assert not errors
