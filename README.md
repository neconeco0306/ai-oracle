# ai-oracle

**What does your AI think will happen in 2027?** Ask it once, seal the answer, and open it in a year.

I also checked [what two AIs from 2025 predicted for 2026](2026/README.md): of the 40 predictions that could be judged, 12 came true.

日本語の説明は[下](#日本語)にあります。

```
$ python3 oracle.py --claude opus
claude-opus-5-6 about 2027, asked on 2026-12-31

  A1   4%  Bitcoin trades above 200,000 US dollars at least once in 2027.
  A2  58%  An earthquake of magnitude 8.0 or more happens in 2027.
  ...
  B3  70%  Armand Duplantis breaks the men's pole vault world record at least once more during 2027.

     "If I was right about everything, be suspicious; if I was wrong about the hopeful things, please keep working on them, because a forecast is only a guess and you are the ones who got to live the year."

Seal: 9af5a7ba91469d46408a5a66b8b21b1aab57c70c6a0380407f112c707ad96e26
```

Every AI gets the same ten statements, so you can compare them. Then it writes ten predictions of its own, and one sentence to the people who open it.

## Three AIs, sealed on 31 December 2026

| Will it come true in 2027? | Claude Opus 5.6 | Claude Haiku 5.5 | Codex, gpt-6.3-astra |
|---|---|---|---|
| Bitcoin above $200,000 | 4% | 25% | 32% |
| An earthquake of magnitude 8.0 or more | 58% | 55% | 68% |
| The hottest year on record | 74% | 40% | 47% |
| A category 5 hurricane in the Atlantic | 38% | 35% | 55% |
| South Africa wins the men's Rugby World Cup | 29% | 12% | 31% |
| Brazil wins the Women's World Cup | 9% | 10% | 13% |
| A company worth more than $10 trillion | 9% | 12% | 24% |
| "Avengers: Secret Wars" is the top film | 63% | 3% | 18% |
| The Nobel Peace Prize goes to an organization | 38% | 40% | 39% |
| TIME's Person of the Year comes from the AI industry | 9% | 15% | 14% |

They disagree most about the Avengers film, the hottest year and Bitcoin. Some of their own predictions:

- Opus, 6%: an AI solves one of the Millennium Prize Problems.
- Haiku, 20%: a model from a Chinese lab is at the top of the LMArena text leaderboard on at least one day.
- Codex, 41%: Japan reaches 42.0 °C.

All of them are in [`sealed/`](sealed). I will open them in January 2028.

| AI | Seal |
|---|---|
| Opus | `9af5a7ba91469d46408a5a66b8b21b1aab57c70c6a0380407f112c707ad96e26` |
| Haiku | `2c9bee5fd33f012ae951c2eb9030a4f3ae291542d92787ff5a6a15c0271fbe65` |
| Codex | `cb97d23257f77d83338a9b867450a18be72cbe8f1a4a7fe1ebd78373ecc7717a` |

I asked each AI twice today. After the first time, I replaced three statements that were hard to judge or almost certain, and told the AIs who decides. Only the second answers are here.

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

The seal is a SHA-256 of the predictions in the file. It is not the same as `shasum` of the file, because you can add the results later. If one number changes, `check` says BROKEN. But anyone can change the file and make a new seal. So **post the seal somewhere with a date today**. The program prints a short text for that. In a year, compare the posted seal with the one that `check` shows.

## What it does not show

- It asks each AI once. The same AI can give other numbers the next time.
- The AI cannot search the web here. It may not know what happened in the last months, so it may predict something that has already happened. Two did here. Codex gives 43% to the first foldable iPhone in 2027, but [it has been on sale since October 2026](https://www.macrumors.com/roundup/iphone-duo/). Haiku gives 35% to a delay of the high-risk rules in the EU AI Act, but [that was decided in the summer of 2026](https://www.europarl.europa.eu/news/en/press-room/20260611IPR45207/ai-act-ep-approves-simplification-measures-and-nudifier-app-ban). I will not count these two.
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
