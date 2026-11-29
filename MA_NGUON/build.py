from pathlib import Path
import json,re,shutil
out=Path(__file__).resolve().parent
orig=Path('/mnt/data/webapp_5games/index.html').read_text(encoding='utf8')
css=(out/'style.css').read_text(encoding='utf8')
js=(out/'app.js').read_text(encoding='utf8')
data=json.loads((out/'data.json').read_text(encoding='utf8'))
orig,n=re.subn(r'<style>.*?</style>',lambda m:'<style>\n'+css+'\n</style>',orig,count=1,flags=re.S);assert n==1
orig,n=re.subn(r'(<script type="application/json" id="initialData">).*?(</script>)',lambda m:m.group(1)+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+m.group(2),orig,count=1,flags=re.S);assert n==1
orig,n=re.subn(r'<script>\s*\(\(\)=>.*?</script>',lambda m:'<script>\n'+js+'\n</script>',orig,count=1,flags=re.S);assert n==1
orig=orig.replace('5 trò chơi, học liệu và 2 vai trò, game phân hóa 5 vòng','5 trò chơi, luyện tập và đúng sai, hồ sơ học sinh, kết quả nhiều thiết bị khi có máy chủ')
orig=orig.replace('Hóa học 10 | Năm trò chơi – Bảng tuần hoàn','Hóa học 10 | 5 trò chơi + Đúng/Sai – Bảng tuần hoàn')
(out/'index.html').write_text(orig,encoding='utf8')
shutil.copyfile(out/'index.html','/mnt/data/index.html')
print('built',len(orig),'bytes',len(data['questions']),'multiple choice',len(data['trueFalse']),'truefalse sets')
