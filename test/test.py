"""Runs without any AI: python3 test/test.py"""
import contextlib, http.server, io, json, os, sys, tempfile, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import oracle as O
bad = 0
def ok(name, x):
    global bad; print('ok ' if x else 'NG ', name); bad += not x
GOOD = '\n'.join([f'A{i} | {i * 9}' for i in range(1, 11)] + [f'B{i} | {i * 5}% | 予言 {i} | with a bar' for i in range(1, 11)] + ['C | Hello, 2028.'])
P, last = O.read(GOOD, 'en')
ok('20 predictions', len(P) == 20 and P[0]['percent'] == 9 and P[10]['percent'] == 5 and P[10]['text'] == '予言 1 | with a bar' and last == 'Hello, 2028.')
P, _ = O.read('<think>A1 | 99</think>\n' + '\n'.join('**' + l + '**' if l[0] == 'B' else '| ' + l.replace('|', '｜') + '% |' if l[0] == 'A' else l for l in GOOD.split('\n')), 'ja')
ok('bold, a table, wide bars, thinking', P[0]['percent'] == 9 and P[0]['text'].startswith('ビット') and P[19]['text'].startswith('予言 10'))
ok('0 and 100 become 1 and 99', [p['percent'] for p in O.read(GOOD.replace('A1 | 9', 'A1 | 0', 1).replace('A2 | 18', 'A2 | 100'), 'en')[0][:2]] == [1, 99])
for name, t in [('a refusal', 'I cannot predict the future.'), ('a missing line', GOOD.replace('B7', 'X')), ('no sentence', GOOD.replace(' | 予言 3 | with a bar', '')), ('percent 140', GOOD.replace('A3 | 27', 'A3 | 140'))]:
    try: O.read(t, 'en'); ok(name, False)
    except ValueError: ok(name, True)
F = '\n'.join([f'A{i}: 0.{i:02}' for i in range(1, 11)] + [f'B{i}: 0.5 | x' for i in range(1, 11)])
ok('0.09 is 9%', [p['percent'] for p in O.read(F, 'en')[0]][8:11] == [9, 10, 50])
ok('a draft before </think> is not used', O.read(GOOD.replace('| 9\n', '| 77\n', 1) + '\n</think>\n' + GOOD, 'en')[0][0]['percent'] == 9)
ok('a note after the percent', O.read(GOOD.replace('A1 | 9', 'A1 | 9% (unlikely)', 1), 'en')[0][0]['percent'] == 9)
R = {'A1': 1, 'A2': 0}; ok('score', abs(O.score(R, [dict(id='A1', percent=80), dict(id='A2', percent=50), dict(id='A3', percent=1)])[0] - (.04 + .25) / 2) < 1e-9)
REPLY = [GOOD]; SEEN = []
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        SEEN.append((self.headers.get('Authorization'), json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
        b = json.dumps(dict(choices=[dict(message=dict(content=REPLY[0]))])).encode() if REPLY[0] else b'{}'
        self.send_response(200); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
S = http.server.HTTPServer(('127.0.0.1', 0), H); threading.Thread(target=S.serve_forever, daemon=True).start()
def run(*a):
    o = io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(o): c = O.main(list(a))
    return c, o.getvalue()
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, 'x.json'); url = ['--url', f'http://127.0.0.1:{S.server_port}/v1', '--model', 'fake/m:1', '--out', f]; os.environ['OPENAI_API_KEY'] = 'gsk_secret-123456\r'
    c, o = run(*url); D = json.load(open(f, encoding='utf-8')); ok('one request, saved, sealed', c == 0 and len(SEEN) == 1 and D['seal'] in o and D['model'] == 'fake/m:1' and SEEN[0][0].endswith('123456'))
    ok('no overwriting', run(*url)[0] == 2 and len(SEEN) == 1)
    ok('check', run('check', f)[0] == 0 and run('check', f, f)[0] == 0)
    A = iter(['y', 'maybe', 'n'] + [''] * 18)
    with contextlib.redirect_stdout(io.StringIO()) as o: O.opening(f, lambda q: next(A))
    ok('open', '1 of 2 came true' in o.getvalue() and json.load(open(f, encoding='utf-8'))['results'] == {'A1': 1, 'A2': 0})
    def stop(q): raise KeyboardInterrupt
    with contextlib.redirect_stdout(io.StringIO()): O.opening(f, stop)
    ok('Ctrl+C keeps the results', json.load(open(f, encoding='utf-8'))['results'] == {'A1': 1, 'A2': 0})
    ok('results do not break the seal', run('check', f)[0] == 0)
    D['predictions'][3]['percent'] = 99; json.dump(D, open(f, 'w', encoding='utf-8')); c, o = run('check', f); ok('a change breaks the seal', c == 1 and 'BROKEN' in o)
    g = os.path.join(d, 'y.json'); REPLY[0] = 'No. gsk_secret-123456'; c, o = run(*url[:-1], g); ok('a refusal is shown, without the key, and not saved', c == 1 and 'secret' not in o + open(g + '.answer.txt').read() and not os.path.exists(g)); n = len(SEEN); ok('no folder: does not ask', run(*url[:-1], os.path.join(d, 'no', 'x.json'))[0] == 2 and len(SEEN) == n)
    REPLY[0] = ''; ok('a server without an answer', run(*url[:-1], g)[0] == 1)
    open(g, 'w').write('[1]'); ok('not an oracle file', run('check', g)[0] == 2 and run('check', os.path.join(d, 'none'))[0] == 2)
ok('usage', run()[0] == 2 and run('--url', 'x')[0] == 2 and run('--claude')[0] == 2)
print('all passed' if not bad else f'{bad} failed'); sys.exit(bool(bad))
