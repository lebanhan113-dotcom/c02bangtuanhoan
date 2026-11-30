#!/usr/bin/env python3
"""Đóng gói WebApp Hóa học 10 sau khi giáo viên chỉnh sửa dữ liệu đề JSON.
Chạy trong thư mục Tai_nguyen_WebApp: python dong_goi.py
Kết quả: ../index.html tự chứa và dùng ngoại tuyến.
"""
from pathlib import Path
import json
folder=Path(__file__).resolve().parent
parent=folder.parent
json_data=json.loads((folder/'ba-de-thi-du-lieu-goc.json').read_text(encoding='utf-8'))
assert len(json_data)==3 and all('questions' in q for q in json_data)
for x in json_data:
 for q in x['questions']:
  assert q.get('type') in ('mc','tf','short') and q.get('questionHtml') and q.get('solutionHtml')
  if q['type']=='mc':assert q['answer'] in 'ABCD'
  if q['type']=='tf':assert isinstance(q['answer'],list) and len(q['answer'])==4 and all(type(v)==bool for v in q['answer'])
  if q['type']=='short':assert str(q['answer']).strip()
script='window.HOA10_SOURCE_EXAMS='+json.dumps(json_data,ensure_ascii=False,separators=(',',':'))+';\n'
assert '</script>' not in script.lower(), 'Dữ liệu có nội dung không phù hợp để nhúng trong HTML.'
(folder/'du_lieu_de_thi.js').write_text(script,encoding='utf-8')
css=(folder/'luyen-de.css').read_text(encoding='utf-8')
s=(folder/'index_mau_de_thi.html').read_text(encoding='utf-8')
external_js='<script src="Tai_nguyen_WebApp/du_lieu_de_thi.js"></script>'
external_css='<link rel="stylesheet" href="Tai_nguyen_WebApp/luyen-de.css">'
assert s.count(external_js)==1 and s.count(external_css)==1
s=s.replace(external_js,'<script>'+script+'</script>')
s=s.replace(external_css,'<style>'+css+'</style>')
(parent/'index.html').write_text(s,encoding='utf-8')
print('Đã tạo:',parent/'index.html','–',len(s.encode('utf-8')),'bytes')
