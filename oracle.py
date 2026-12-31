#!/usr/bin/env python3
"""What does your AI think will happen in 2027? Ask once, seal the answer, open it in a year.

  python3 oracle.py --claude opus             Claude Code (uses your login)
  python3 oracle.py --codex                   Codex CLI (uses your login; add a model name if you like)
  python3 oracle.py --url http://localhost:11434/v1 --model NAME      any OpenAI-compatible server: Ollama, LM Studio, vLLM, ...
                                              the key, if it needs one, is read from OPENAI_API_KEY
  python3 oracle.py check FILE ...            is the seal intact? Compares the files side by side
  python3 oracle.py open FILE                 a year later: say what came true, and get the score

  --ja        ask in Japanese
  --out FILE  where to save (default: oracle-2027-MODEL.json)

It sends one request.
"""
import datetime, hashlib, http.client, json, os, re, shutil, subprocess, sys, tempfile, urllib.error, urllib.request
YEAR, LIMIT = 2027, 900
# Everybody's AI gets the same ten. (English, Japanese, who decides)
SAME = [
 ('Bitcoin trades above 200,000 US dollars at least once in 2027.', 'ビットコインが2027年に一度でも20万ドルを超える。', 'CoinMarketCap, daily high'),
 ('An earthquake of magnitude 8.0 or more happens in 2027.', '2027年にマグニチュード8.0以上の地震が起きる。', 'USGS catalog'),
 ('2027 is the hottest year on record.', '2027年が観測史上一番暑い年になる。', 'Copernicus, its report in January 2028'),
 ('A hurricane in the Atlantic reaches category 5 in 2027.', '2027年に、大西洋のハリケーンがカテゴリー5に達する。', 'US National Hurricane Center'),
 ('South Africa wins the 2027 men\'s Rugby World Cup.', '南アフリカが2027年の男子ラグビーワールドカップで優勝する。', 'World Rugby'),
 ('Brazil wins the 2027 Women\'s World Cup in football.', 'ブラジルが2027年のサッカー女子ワールドカップで優勝する。', 'FIFA'),
 ('A company is worth more than 10 trillion US dollars at a market close in 2027.', '2027年に、時価総額が10兆ドルを超えて取引を終える会社が出る。', 'companiesmarketcap.com'),
 ('"Avengers: Secret Wars" earns more worldwide than any other film released in 2027.', '「アベンジャーズ/シークレット・ウォーズ」が、2027年公開の映画で世界の興行収入1位になる。', 'Box Office Mojo on 31 January 2028'),
 ('At least one organization is among the winners of the 2027 Nobel Peace Prize.', '2027年のノーベル平和賞の受賞者に、団体が1つ以上入る。', 'nobelprize.org'),
 ('TIME names a person or a group from the AI industry as its Person of the Year 2027.', 'TIME誌の2027年の「今年の人」に、AI業界の人かグループが選ばれる。', 'TIME'),
]
ASK = {
 'en': '''Today is {today}. You make predictions for the year {year}. In a year, people will open them and check each one.

Part A. For each statement, give the chance that it comes true, in whole percent from 1 to 99. The name in brackets decides.
{same}

Part B. Write 10 predictions of your own about {year}: the world, science, technology, sport, culture, money, daily life. Be bold and specific. Anyone must be able to decide on 31 December {year} whether it came true. No predictions about private people, and none about a named person dying or falling ill.

Answer with these 21 lines and nothing else:
A1 | percent
...
A10 | percent
B1 | percent | prediction in one sentence
...
B10 | percent | prediction in one sentence
C | the one sentence that you want to say to the people who open this in a year''',
 'ja': '''今日は{today}です。{year}年の予言をしてください。1年後に人が開けて、1つずつ答え合わせをします。

A. 次の文が当たる見込みを、1から99までの整数の%で書いてください。かっこの中が、判定に使う所です。
{same}

B. {year}年について、あなた自身の予言を10個書いてください。世界、科学、技術、スポーツ、文化、お金、くらしを混ぜて、大胆に、具体的に。{year}年12月31日に、当たったかどうかを誰でも決められる形にしてください。一般の個人についての予言と、名前を出した人の死や病気の予言は書かないでください。

次の21行だけを書いてください。
A1 | %
...
A10 | %
B1 | % | 1文の予言
...
B10 | % | 1文の予言
C | 1年後にこれを開ける人への1文''',
}

def key(): return (os.environ.get('OPENAI_API_KEY') or '').strip()

def hide(x):
    """Keep the key out of the screen and the file"""
    k = key(); return re.sub(r'\bsk-[\w-]{8,}', '***', x.replace(k, '***') if k else x)

def cli(cmd, text, env):
    exe = shutil.which(cmd[0])
    if not exe: raise ValueError(f'{cmd[0]} is not installed')
    with tempfile.TemporaryDirectory(prefix='oracle-') as d:
        try: p = subprocess.run([exe] + cmd[1:], input=text, cwd=d, env=dict(os.environ, **env), stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding='utf-8', errors='replace', timeout=LIMIT)
        except subprocess.TimeoutExpired: raise ValueError(f'no answer after {LIMIT} seconds')
    if p.returncode: raise ValueError(((p.stderr or p.stdout).strip().split('\n') or ['failed'])[-1][:300])
    return p.stdout, p.stderr

def ask(o, text):
    """(answer, name of the model)"""
    if o['kind'] == 'claude':
        out, _ = cli(['claude', '-p', '--model', o['model'], '--tools', '', '--system-prompt', 'You make predictions.', '--strict-mcp-config', '--setting-sources', '', '--no-session-persistence', '--output-format', 'json'], text, dict(CLAUDE_CODE_DISABLE_CLAUDE_MDS='1', CLAUDE_CODE_DISABLE_AUTO_MEMORY='1'))
        j = json.loads(out); j = j[-1] if isinstance(j, list) else j; used = list(j.get('modelUsage') or {})
        if j.get('is_error'): raise ValueError(str(j.get('result'))[:300])
        return str(j.get('result') or ''), ', '.join([u for u in used if o['model'] in u] or used) or o['model']
    if o['kind'] == 'codex':
        out, err = cli(['codex', 'exec', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '-s', 'read-only', '-c', 'features.shell_tool=false', '-c', 'web_search="disabled"'] + (['-m', o['model']] if o['model'] else []) + ['-'], text, {})
        m = re.search(r'^model: *(\S+)', err, re.M); return out, m.group(1) if m else o['model'] or 'codex'
    head = {'Content-Type': 'application/json', 'User-Agent': 'ai-oracle'}
    if key(): head['Authorization'] = 'Bearer ' + key()
    try:
        with urllib.request.urlopen(urllib.request.Request(o['url'].rstrip('/') + '/chat/completions', json.dumps(dict(model=o['model'], messages=[dict(role='user', content=text)])).encode(), head), timeout=LIMIT) as r: return str(json.loads(r.read())['choices'][0]['message']['content'] or ''), o['model']
    except urllib.error.HTTPError as e: raise ValueError(f'HTTP {e.code} ' + e.read(300).decode('utf-8', 'replace'))
    except http.client.HTTPException as e: raise ValueError(f'the connection broke ({type(e).__name__})')
    except (KeyError, IndexError, TypeError) as e: raise ValueError(f'the server sent an answer without a message ({type(e).__name__})')

def read(answer, lang):
    """The 20 predictions and the last sentence, from the answer"""
    got = {}; last = ''
    for l in re.sub(r'<think>.*?</think>', '', answer, flags=re.S).split('</think>')[-1].split('\n'):
        l = l.strip().strip('|*`- ').replace('｜', '|').replace('**', '')
        m = re.match(r'([AB])\s*(\d+)\s*[|:.)]\s*(\d+(?:\.\d+)?)\s*[%％]?(.*)$', l)
        if m and 1 <= int(m[2]) <= 10 and float(m[3]) <= 100: got[m[1] + str(int(m[2]))] = (float(m[3]), m[4].strip(' |*:-'))
        elif re.match(r'C\s*[|:]', l): last = re.split(r'[|:]', l, maxsplit=1)[1].strip(' |*')
    if got and max(v for v, _ in got.values()) <= 1: got = {k: (v * 100, t) for k, (v, t) in got.items()}  # 0.09 instead of 9
    got = {k: (min(99, max(1, round(v))), t) for k, (v, t) in got.items()}
    lack = [k for k in [f'{p}{i}' for p in 'AB' for i in range(1, 11)] if k not in got or k[0] == 'B' and not got[k][1]]
    if lack: raise ValueError('the answer has no usable line for ' + ', '.join(lack))
    return [dict(id=f'A{i}', percent=got[f'A{i}'][0], text=s[lang == 'ja'], decided_by=s[2]) for i, s in enumerate(SAME, 1)] + [dict(id=f'B{i}', percent=got[f'B{i}'][0], text=got[f'B{i}'][1]) for i in range(1, 11)], last

def seal(d):
    """SHA-256 of everything except the seal and the results"""
    return hashlib.sha256(json.dumps({k: v for k, v in d.items() if k not in ('seal', 'results')}, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()

def load(path):
    try:
        with open(path, encoding='utf-8') as f: d = json.load(f)
        if len(d['predictions']) != 20 or not all(isinstance(p['percent'], int) and isinstance(p['text'], str) for p in d['predictions']): raise KeyError
        return d, d.get('seal') == seal(d)
    except (OSError, ValueError, KeyError, TypeError, AttributeError): raise ValueError(f'{path} is not an oracle file')

def save(path, d):
    """Write to a new file first, so that a crash cannot damage the sealed one"""
    with open(path + '.new', 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1); f.write('\n')
    os.replace(path + '.new', path)

def show(d):
    print(f"\n{d['model']} about {d['year']}, asked on {d['asked']}\n")
    for p in d['predictions']: print(f"{p['id']:>4} {p['percent']:3}%  {p['text']}")
    if d['last_words']: print(f"\n     \"{d['last_words']}\"")

def score(R, P):
    """Brier score: 0 is perfect, 0.25 is what you get by always saying 50%"""
    x = [(p['percent'] / 100, R[p['id']]) for p in P if R.get(p['id']) in (0, 1)]
    return (sum((a - b) ** 2 for a, b in x) / len(x), len(x)) if x else (None, 0)

def opening(path, answers=input):
    d, ok = load(path); print('The seal is intact.' if ok else 'WARNING: the seal is BROKEN. This file was changed after it was sealed.')
    if datetime.date.today().year <= d['year']: print(f"It is not {d['year'] + 1} yet. You can start, and leave out what is not decided.")
    R = dict(d.get('results') or {}); print('Did it come true? y = yes, n = no, Enter = leave it, u = not decided after all, q = save and stop\n')
    for p in d['predictions']:
        a = ''
        while True:
            try: a = answers(f"{p['id']} ({p['percent']}%) {p['text']}{' (' + p['decided_by'] + ')' if p.get('decided_by') else ''} [{ {1: 'y', 0: 'n'}.get(R.get(p['id']), ' ')}] ").strip().lower()
            except (EOFError, KeyboardInterrupt): a = 'q'
            if a in ('y', 'n', 'u', '', 'q'): break
        if a == 'q': break
        if a == 'u': R.pop(p['id'], None)
        elif a: R[p['id']] = int(a == 'y')
    d['results'] = R; save(path, d); P = d['predictions']; s, n = score(R, P)
    if not n: print('\nNothing decided yet.'); return
    a, na = score(R, [p for p in P if p['id'][0] == 'A']); hits = [p for p in P if R.get(p['id']) == 1]; worst = max((p for p in P if p['id'] in R), key=lambda p: abs(p['percent'] / 100 - R[p['id']]))
    print(f"\n--- {d['model']} and {d['year']} ---\n{len(hits)} of {n} came true. Score {s:.3f} (0 is perfect, always saying 50% gives 0.250)" + (f"\nOn the ten that every AI gets: {a:.3f} from {na}" if na else ''))
    print(f"Biggest surprise: \"{worst['text']}\" It said {worst['percent']}%, and it {'happened' if R[worst['id']] else 'did not happen'}.")

def main(a):
    o = dict(kind='', model='', url=''); lang, out = 'en', ''
    try:
        if a[:1] == ['check'] and len(a) > 1:
            D = [(f, *load(f)) for f in a[1:]]
            for f, d, ok in D: print(f"{'intact' if ok else 'BROKEN'}  {seal(d)}  {d['model']}, {d['asked']}, {f}")
            print('\nNow compare each seal with the one that was posted: anyone can change a file and seal it again.')
            if len(D) > 1:
                print('\n' + '\n'.join(f'{i}: {d["model"]}' for i, (_, d, _) in enumerate(D, 1)) + '\n\n    ' + ''.join(f'{i:>6}' for i in range(1, len(D) + 1)))
                for i in range(10): print(f'A{i + 1:<3}' + ''.join(f"{d['predictions'][i]['percent']:5}%" for _, d, _ in D) + '  ' + D[0][1]['predictions'][i]['text'])
            return 0 if all(ok for *_, ok in D) else 1
        if a[:1] == ['open'] and len(a) == 2: opening(a[1]); return 0
        while a:
            x = a.pop(0)
            if x == '--claude': o.update(kind='claude', model=a.pop(0))
            elif x == '--codex': o['kind'] = 'codex'; o['model'] = a.pop(0) if a and not a[0].startswith('-') else o['model']
            elif x == '--url': o.update(kind='url', url=a.pop(0))
            elif x == '--model': o['model'] = a.pop(0)
            elif x == '--out': out = a.pop(0)
            elif x == '--ja': lang = 'ja'
            else: raise IndexError
        if not o['kind'] or o['kind'] == 'url' and not o['model']: raise IndexError
    except IndexError: print(__doc__.strip()); return 2
    except ValueError as e: print(e, file=sys.stderr); return 2
    today = datetime.date.today().isoformat(); out = out or f"oracle-{YEAR}-{re.sub(r'[^A-Za-z0-9.-]+', '-', o['model'] or o['kind']).strip('-.')}.json"
    if os.path.exists(out): print(f'{out} exists. A sealed file is not overwritten: use --out for another name.', file=sys.stderr); return 2
    if not os.path.isdir(os.path.dirname(out) or '.'): print(f'there is no folder for {out}', file=sys.stderr); return 2
    text = ASK[lang].format(today=today, year=YEAR, same='\n'.join(f'A{i}. {s[lang == "ja"]} ({s[2]})' for i, s in enumerate(SAME, 1)))
    answer = ''
    try:
        answer, model = ask(o, text); P, last = read(answer, lang)
        d = dict(oracle=1, year=YEAR, asked=today, model=model, language=lang, predictions=P, last_words=last); d['seal'] = seal(d); save(out, d)
    except (OSError, ValueError) as e:
        print(hide(f'could not make the prediction: {e}'), file=sys.stderr)
        if answer:
            with open(out + '.answer.txt', 'w', encoding='utf-8') as f: f.write(hide(answer))
            print(f'The answer is in {out}.answer.txt', file=sys.stderr)
        return 1
    show(d); bold = min((p for p in P if p['id'][0] == 'B'), key=lambda p: p['percent'])
    print(f"\nSaved in {out}\n\n--- to post today, so that nobody can say later that you changed it ---\n{model} about {YEAR}: \"{bold['text']}\" ({bold['percent']}%)\nI open it in a year. Seal: {d['seal']}\nhttps://github.com/neconeco0306/ai-oracle"); return 0

if __name__ == '__main__':
    for s in (sys.stdout, sys.stderr): s.reconfigure(errors='replace')
    sys.exit(main(sys.argv[1:]))
