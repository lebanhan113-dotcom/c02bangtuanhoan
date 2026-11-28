#!/usr/bin/env python3
"""LAN classroom server for Hoa hoc 10, Chuyen de 2. Python 3.9+; no dependencies.

Start: python server.py --port 8765
The index.html also runs independently without this server; there is no online hosting.
Use on a trusted private classroom network, not the public Internet.
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
import random
import secrets
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / 'du_lieu_cau_hoi.json'
STORE = ROOT / 'du_lieu_lop_hoc.json'
INDEX = ROOT / 'index.html'

if not INDEX.is_file() or not DATA_FILE.is_file():
    raise SystemExit('Khong tim thay index.html / du_lieu_cau_hoi.json. Hay giai nen day du bo ZIP.')

with DATA_FILE.open('r', encoding='utf-8') as f:
    all_data = json.load(f)
graded = {q['id']: q for q in all_data['questions'] if q.get('autograde') and q.get('answer') and len(q.get('options', [])) >= 2}

lock = threading.RLock()
try:
    state = json.loads(STORE.read_text(encoding='utf-8')) if STORE.is_file() else {'assignment': None, 'records': []}
    if not isinstance(state, dict) or not isinstance(state.get('records'), list):
        raise ValueError('invalid state')
except (ValueError, OSError, json.JSONDecodeError):
    raise SystemExit('Du lieu lop hoc bi loi. Hay sao luu va doi ten du_lieu_lop_hoc.json truoc khi chay lai.')

TEACHER_PIN = os.environ.get('TEACHER_PIN') or secrets.token_urlsafe(8)


def persist():
    tmp = STORE.with_suffix('.tmp')
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(tmp, STORE)


def local_ipv4():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(('8.8.8.8', 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except OSError:
        return 'DIA_CHI_IP_MAY_GIAO_VIEN'


class Handler(BaseHTTPRequestHandler):
    server_version = 'Hoa10-Classroom/1.0'

    def json(self, status, obj):
        raw = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(raw)

    def permitted(self):
        return secrets.compare_digest(self.headers.get('X-Teacher-Pin', ''), TEACHER_PIN)

    def read_json(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length < 2 or length > 128000:
                raise ValueError('Du lieu qua lon/khong hop le')
            obj = json.loads(self.rfile.read(length))
            if not isinstance(obj, dict):
                raise ValueError('Du lieu khong phai JSON object')
            return obj
        except (OSError, ValueError, json.JSONDecodeError):
            self.json(400, {'error': 'Dữ liệu JSON không hợp lệ.'})
            return None

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ('/', '/index.html'):
            content = INDEX.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(content)
            return
        if path == '/api/ping':
            with lock:
                a = state.get('assignment')
                summary = {'id': a['id'], 'count': len(a['question_ids'])} if a else None
            return self.json(200, {'ok': True, 'assignment': summary})
        if path == '/api/assignment':
            with lock:
                a = state.get('assignment')
                public = dict(a) if a else None
            return self.json(200, {'assignment': public})
        if path == '/api/results':
            if not self.permitted():
                return self.json(403, {'error': 'Sai hoặc thiếu PIN giáo viên.'})
            with lock:
                rows = [dict(r) for r in state['records'][-500:]]
                a = dict(state['assignment']) if state.get('assignment') else None
            return self.json(200, {'records': rows, 'assignment': a})
        return self.json(404, {'error': 'Đường dẫn không tồn tại.'})

    def do_POST(self):
        path = urlsplit(self.path).path
        if path == '/api/assignment':
            if not self.permitted():
                return self.json(403, {'error': 'Sai hoặc thiếu PIN giáo viên.'})
            payload = self.read_json()
            if payload is None:
                return
            topic, level = payload.get('topic'), payload.get('level')
            try:
                count = int(payload.get('count', 10))
            except (TypeError, ValueError):
                return self.json(400, {'error': 'Số câu không hợp lệ.'})
            if count not in (5, 10, 20, 30, 40) or not isinstance(topic, str) or not isinstance(level, str):
                return self.json(400, {'error': 'Bộ lọc đề không hợp lệ.'})
            selection = [q for q in graded.values() if (topic == 'all' or q.get('topic') == topic) and (level == 'all' or q.get('level') == level)]
            if not selection:
                return self.json(400, {'error': 'Không có câu hỏi phù hợp bộ lọc.'})
            questions = random.sample(selection, min(count, len(selection)))
            assignment = {
                'id': secrets.token_hex(3).upper(),
                'question_ids': [q['id'] for q in questions],
                'topic': topic, 'level': level,
                'created_at': dt.datetime.now().isoformat(timespec='seconds')
            }
            with lock:
                state['assignment'] = assignment
                persist()
            return self.json(200, {'assignment': assignment})
        if path == '/api/submit':
            data = self.read_json()
            if data is None:
                return
            alias = data.get('alias', 'Ẩn danh')
            submitted = data.get('answers')
            if not isinstance(alias, str) or len(alias) > 50 or not isinstance(submitted, list) or len(submitted) > 50:
                return self.json(400, {'error': 'Tên hiển thị hoặc bài làm không hợp lệ.'})
            with lock:
                a = state.get('assignment')
                if not a or data.get('assignment_id') != a['id']:
                    return self.json(409, {'error': 'Đề đã được thay đổi. Hãy nhấn Nhận đề lớp và làm đề mới.'})
                expected = a['question_ids']
                submitted_map = {}
                for item in submitted:
                    if not isinstance(item, dict):
                        return self.json(400, {'error': 'Cấu trúc đáp án không hợp lệ.'})
                    qid, answer = item.get('id'), item.get('answer', '')
                    if not isinstance(qid, str) or not isinstance(answer, str) or qid in submitted_map:
                        return self.json(400, {'error': 'Có mục trả lời bị lỗi hoặc trùng.'})
                    if qid not in expected or len(answer) > 8:
                        return self.json(400, {'error': 'Câu trả lời không thuộc đề chung.'})
                    submitted_map[qid] = answer
                if len(submitted_map) != len(expected):
                    return self.json(400, {'error': 'Thiếu mục câu hỏi trong bài làm.'})
                correct = sum(1 for qid in expected if submitted_map[qid] == graded[qid]['answer'])
                pct = round(correct * 100 / len(expected))
                rec = {
                    'at': dt.datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
                    'alias': alias.strip() or 'Ẩn danh',
                    'assignment_id': a['id'],
                    'correct': correct, 'total': len(expected), 'percent': pct,
                }
                state['records'].append(rec)
                state['records'] = state['records'][-1000:]
                persist()
            return self.json(200, {**rec})
        return self.json(404, {'error': 'Đường dẫn không tồn tại.'})

    def log_message(self, fmt, *args):
        if self.path.startswith('/api/'):
            return
        return super().log_message(fmt, *args)


def main():
    parser = argparse.ArgumentParser(description='May chu LAN Hoa 10')
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    print('\n' + '=' * 68)
    print(' WEBAPP HOA HOC 10 - LOP HOC DONG THOI HS & GV')
    print('=' * 68)
    print(f' May giao vien mo:   http://localhost:{args.port}/#giao-vien')
    print(f' May hoc sinh mo:   http://{local_ipv4()}:{args.port}/#hoc-sinh')
    print(f' PIN GIAO VIEN:     {TEACHER_PIN}')
    print(' Chi dung tren mang Wi-Fi NOI BO tin cay. Nhan Ctrl+C de dung.')
    print(' Muc hoc sinh: nhan de lop - nop bai - giao vien nhan ket qua.')
    print('=' * 68 + '\n', flush=True)
    server = ThreadingHTTPServer(('0.0.0.0', args.port), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nDa dung may chu.')
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
