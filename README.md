<p align="center">
  <img src="docs/images/banner.png" alt="Can you beat the AI at boring jobs? Three AIs that use your computer got the same jobs, on the same clock." width="100%">
</p>

<p align="center">
  <a href="https://github.com/lukegeel101/skydive-vs-computer-use/actions/workflows/tests.yml"><img src="https://github.com/lukegeel101/skydive-vs-computer-use/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/scored%20runs-108-257de0?style=flat" alt="108 scored runs">
  <img src="https://img.shields.io/badge/python-no%20dependencies-00b894?style=flat" alt="Python, no dependencies">
  <img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="MIT license">
</p>

# Skydive vs computer use vs browser use

OpenAI has three ways to let AI do things on your screen.
**Skydive** watches your screen live while you talk to it, **computer use** clicks around your Mac, and **browser use** works inside a web page.
I wanted to know which one is fastest, which one gets things right, and what each one costs.

So I built two sets of jobs, gave all three the same pages and the same sentence, and let a small server time and grade them.
You can try one yourself in about a minute.

<p align="center">
  <img src="docs/images/results.png" alt="Speed test, typical time: Skydive 4.2 seconds, browser use 10.2, computer use 12.3, and all three got 18 of 18 right. Hard test, typical time: Skydive 15 seconds, browser use 37, computer use 52. Answers right out of 141: Skydive 141, browser use 120, computer use 136." width="100%">
</p>

## Take the test yourself

You need Python 3 and a browser. There is nothing to install.

```bash
git clone https://github.com/lukegeel101/skydive-vs-computer-use.git
cd skydive-vs-computer-use/round-2-accuracy
python3 server.py
```

1. Open http://127.0.0.1:8798.
2. Pick a task under **Your turn** and press **Start**. The clock is running.
3. Do what the page says, then press **Finish**.
4. Reload the first page to see your score next to the AIs.

Want a gentler start? Do the same in `round-1-speed`, which opens on http://127.0.0.1:8796.

**The time to beat on the theater seats is about 5 seconds.** Good luck.

## The hard test

Six jobs, three rounds each, 47 answers a round.

| | |
|---|---|
| <img src="docs/images/seats.png" alt="A theater map with 216 priced seats"><br>**Pick theater seats.** Find the cheapest four together beside an aisle, out of 216. | <img src="docs/images/audit.png" alt="A list of expenses beside receipt pictures"><br>**Audit expenses.** Add up the receipts, convert the euros, and catch the cheats. |
| <img src="docs/images/thread.png" alt="A long email thread beside an order form"><br>**Untangle an email thread.** About 70 emails that change, undo and overrule each other. | <img src="docs/images/zones.png" alt="A calendar with busy and tentative blocks"><br>**Schedule across time zones.** Six people, six time zones, one free slot to find. |
| <img src="docs/images/room.png" alt="An upside-down floor plan beside an empty room"><br>**Rebuild a room.** The floor plan is printed upside down. | <img src="docs/images/live.png" alt="A departures board"><br>**Watch a live board.** It changes every two seconds for a minute. Then you get asked about it. |

## What happened

| Hard test | Perfect runs | Answers right | Typical time | Typical credits a job |
|---|---|---|---|---|
| **Skydive** | 18 of 18 | 141 of 141 | 15 s | about 36 (estimate) |
| **Computer use** | 15 of 18 | 136 of 141 | 52 s | 2.2 |
| **Browser use** | 13 of 18 | 120 of 141 | 37 s | 1.4 |

- **The live board split them.** Skydive got all three rounds perfect, browser use got one, and computer use got none.
- **One of them quit.** Browser use marked 4 of 16 expenses in one round, then said the audit was incomplete. That run is 16 of its 21 misses.
- **Skydive did not win everything.** On the email thread, browser use was just as accurate and took 11 seconds to Skydive's 27.
- **Skydive is the expensive one,** by a lot.

| Speed test | Jobs right | Typical time | Typical credits a job |
|---|---|---|---|
| **Skydive** | 18 of 18 | 4.2 s | about 9 (estimate) |
| **Browser use** | 18 of 18 | 10.2 s | 1.0 |
| **Computer use** | 18 of 18 | 12.3 s | 1.0 |

The task by task numbers are in [round-1-speed/results.md](round-1-speed/results.md) and [round-2-accuracy/results.md](round-2-accuracy/results.md).

## How it was kept fair

- Every method got the same pages, the same rounds and the same sentence: "Press Start, do the task shown on the page, then press Finish."
- The server grades the answers and never shows a grade on the task page.
- In the hard test, the seats, receipts, calendars, floor plan and flight board are drawn as pictures, so their contents are not in the page text.
- Runs that used the shell or a page script were flagged. There were none.
- My first hard test was too easy: browser use and computer use got 93 of 94 answers right. I made every task harder, then [locked it](round-2-accuracy/runs/locked.sha256) before the first scored run.

## Read this before you quote it

- This is a small test: 18 runs per method in each round, on tasks I made up, on one laptop, in December 2026.
- Browser use and computer use ran on GPT-6.1 Terra at low effort. A stronger setting might do better.
- Time runs from Start to Finish. It leaves out startup and the spoken sentence.
- OpenAI does not show what Skydive uses, so its credits are my estimate from its price of 50 credits a minute. The hard test figure includes waiting between runs, and counting only Start to Finish gives about 20.
- Skydive stayed on for its whole hard test, while the other two started a fresh chat each time. That may have helped it a little.
- I repeated two Skydive rounds by accident. Only the first tries count, and the rest are in [not-scored.jsonl](round-2-accuracy/runs/not-scored.jsonl).

## Run it on the AIs

**Skydive:** open the start page, pick a task under **Skydive runs**, turn Skydive on, and say the sentence above. There is no way to automate this part.

**Browser use and computer use:** this needs a Mac and the ChatGPT app in Codex mode, and it uses your credits. It takes over the screen, so step away while it runs.

```bash
cd round-2-accuracy
mv runs my-copy-of-the-published-runs && mkdir runs
swiftc click.swift -o runs/click
python3 run.py --trial    # one task first, to see that it works
python3 run.py            # the rest, then the report
```

Pick GPT-6.1 Terra at Light effort in the app first, and let your terminal control the computer when macOS asks.
Before you trust the Skydive credits in your own report, set `SKYDIVE_SESSION` in `run.py` to the seconds you had it on.

## What is in here

| Folder | What it holds |
|---|---|
| `round-1-speed` | Six everyday jobs, the runner and every scored run |
| `round-2-accuracy` | Six hard jobs, the runner, every scored run and the lock |
| `tests` | Checks that regrade every saved run |

```bash
python3 -m unittest discover -s tests
npm install --no-save playwright && node tests/solve.js   # solves the hard test in Chrome with a scripted mouse
```

## License

MIT. This is an independent project and is not connected to OpenAI.
