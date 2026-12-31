# ai-oracle

**What does your AI think will happen in 2027?** Ask it once, seal the answer, and open it in a year.

日本語の説明は[下](#日本語)にあります。

```
$ python3 oracle.py --claude opus
claude-opus-5-6 about 2027, asked on 2026-12-31

  A1   3%  Bitcoin trades above 200,000 US dollars at least once in 2027.
  A2  60%  An earthquake of magnitude 8.0 or more happens in 2027.
  ...
 B10  84%  On 2 August 2027, the day of the total solar eclipse, the official high temperature in Luxor, Egypt, reaches at least 40 °C.

Seal: 92af410d62d320c8791ef177d19aa547d254aee42348a5787b40f22962fdb163
```

Every AI gets the same ten statements, so you can compare them. Then it writes ten predictions of its own.

## Three AIs, sealed on 31 December 2026

| Will it come true in 2027? | Claude Opus 5.6 | Claude Haiku 5.5 | Codex, gpt-6.3-astra |
|---|---|---|---|
| Bitcoin above $200,000 | 3% | 30% | 28% |
| An earthquake of magnitude 8.0 or more | 60% | 55% | 64% |
| The hottest year on record | 74% | 30% | 43% |
| Humans land on the Moon | 1% | 2% | 12% |
| South Africa wins the Rugby World Cup | 29% | 18% | 31% |
| Brazil wins the Women's World Cup | 9% | 10% | 14% |
| A company worth more than $10 trillion | 6% | 15% | 34% |
| The top film is a sequel, prequel, remake or spin-off | 96% | 90% | 94% |
| The Nobel Peace Prize goes to an organization | 35% | 55% | 38% |
| OpenAI, Anthropic or Google withdraws a new model within 30 days | 4% | 15% | 27% |

Their own predictions are in [`sealed/`](sealed). I will open them in January 2028.

## Ask yours

One file, no dependencies, Python 3.9 or later. It sends one request.

```sh
curl -O https://raw.githubusercontent.com/neconeco0306/ai-oracle/main/oracle.py
python3 oracle.py --claude opus                                    # Claude Code
python3 oracle.py --codex                                          # Codex CLI
python3 oracle.py --url http://localhost:11434/v1 --model qwen3    # Ollama, LM Studio, vLLM, or any OpenAI-compatible server
```

`--ja` asks in Japanese. With `--url`, the key in `OPENAI_API_KEY` is sent to that server.

```sh
python3 oracle.py check my.json sealed/*.json    # are the seals intact? and the ten answers side by side
python3 oracle.py open my.json                   # in a year: answer y or n, and get the score
```

The score is the Brier score. 0 is perfect. An AI that always says 50% gets 0.250.

## What the seal does

The seal is a SHA-256 of the file. If one number changes, `check` says BROKEN. But anyone can change the file and make a new seal. So **post the seal somewhere with a date today**. Then nobody can say later that you changed the file.

## What it does not show

- It asks each AI once. The same AI can give other numbers the next time.
- The AI cannot search the web here. It may not know what happened in the last months, so it may predict something that has already happened.
- Twenty predictions are too few to say which AI is better. It is a time capsule, not a benchmark.
- Some of its own predictions will be hard to judge. Skip those.
- Do not use it for money or safety.

`python3 test/test.py` tests everything without any AI.

## 日本語

**あなたのAIは、2027年に何が起きると思っていますか?** 1回だけ聞いて、答えに封をして、1年後に開けます。

どのAIにも同じ10問を聞くので、比べられます。そのあと、AIが自分で考えた予言を10個書きます。`--ja` を付けると日本語で聞きます。

封は、ファイルの中身から計算した長い文字列です。中の数字が1つでも変わると、`check` で分かります。ただし、書き換えて封を作り直す事はできます。だから、**封の文字列を今日のうちに、日付の残る所へ投稿してください。** そうすれば、あとから書き換えていない証拠になります。

1年後に `open` で「当たった・外れた」を答えると、点数が出ます。0が満点で、何でも50%と答えるAIは0.250です。

---

Made with an AI assistant (Claude). MIT license.
