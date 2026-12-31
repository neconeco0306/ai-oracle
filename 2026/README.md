# How well did two old AIs predict 2026?

In December 2026 I asked two models from 2025, Claude Opus 4.5 and Claude Haiku 4.5, to predict 2026. They were told that it was 1 January 2026, and they had no web search. Each one wrote 20 predictions with a percentage, twice. That makes 80. A year is over now, so they can be checked.

| | Claude Opus 4.5 | Claude Haiku 4.5 |
|---|---|---|
| Predictions | 40 | 40 |
| Already decided before 2026, so not counted | 13 | 6 |
| Too vague to judge | 5 | 8 |
| The numbers are not out yet | 5 | 3 |
| **Judged** | **17** | **23** |
| Came true | 3 | 9 |
| Average chance that it gave | 33% | 63% |
| How often it was right | 18% | 39% |
| Score (0 is perfect, always 50% is 0.250) | 0.130 | 0.290 |

Haiku was right more often, but it was too sure. Always saying 50% would have been better. Opus chose bolder things, gave them low chances, and got the better score.

- Haiku's biggest miss, 81%: Japan passes a law to raise the consumption tax. Japan passed a law to lower it for food.
- Haiku, 58%: Japan wins the World Baseball Classic. Japan lost in the quarter-finals.
- Opus, 45%: Bitcoin falls by 20% or more in the year. It fell by about 45%.

## Read this before you compare

- This is small. The two runs of a model repeat some topics, so the predictions are not independent.
- **I asked them in December 2026, not in January.** Neither model knew what happened in 2026 when I asked about it, and some of their answers show it: they did not know about events in the second half of 2025. I cannot rule out a leak completely.
- An AI assistant searched for the sources and judged. A program then opened every source and compared the numbers. Some judgements can still be wrong. Please open an issue if you find one.

Every prediction is in [scores.json](scores.json), with the judgement, the reason and the sources. The predictions and reasons are in Japanese.

日本語: 2025年の古いAI 2つに、2026年を予言させた答え合わせです。80個のうち、判定できたのは40個でした。当たった割合はHaikuが上ですが、自信を持ちすぎていて、点数はOpusの方が良くなりました。1つずつの判定と出典は scores.json にあります。
