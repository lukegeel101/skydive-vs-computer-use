# Skydive test results

Compared on the 18 task rounds every tested method has done. Model for browser use and computer use: gpt-6.1-terra, low effort.

| Method | Right | Typical time (median) | Typical tokens (median) | Typical credits (median) |
|---|---|---|---|---|
| Skydive | 18 of 18 | 4.2 s | not shown by OpenAI | 9.4 (estimate) |
| Browser use | 18 of 18 | 10.2 s | 218,660 | 1.0 |
| Computer use | 18 of 18 | 12.3 s | 263,459 | 1.0 |

## Typical seconds by task

| Task | Skydive | Browser use | Computer use |
|---|---|---|---|
| book | 4.5 | 9.0 | 9.9 |
| flight | 2.8 | 7.3 | 5.4 |
| cart | 6.8 | 11.0 | 32.8 |
| receipt | 3.7 | 6.9 | 6.0 |
| board | 3.1 | 11.3 | 23.3 |
| settings | 5.2 | 21.1 | 44.3 |
| all, added up | 79 | 204 | 357 |

## Right answers by task

| Task | Skydive | Browser use | Computer use |
|---|---|---|---|
| book | 3 of 3 | 3 of 3 | 3 of 3 |
| flight | 3 of 3 | 3 of 3 | 3 of 3 |
| cart | 3 of 3 | 3 of 3 | 3 of 3 |
| receipt | 3 of 3 | 3 of 3 | 3 of 3 |
| board | 3 of 3 | 3 of 3 | 3 of 3 |
| settings | 3 of 3 | 3 of 3 | 3 of 3 |

## Read this before posting

- Time runs from pressing Start to pressing Finish, so it leaves out startup and the spoken sentence for all three. The two automatic methods took roughly 30 seconds a job from sending the message to the last reply.
- OpenAI does not show tokens for Skydive. Its credits are an estimate: Skydive was on for 202 seconds across all 18 runs, OpenAI bills listening as well as acting, and Default speed is 50 credits a minute. Counting only Start to Finish would give about 3.5 a job.
- Unfinished automatic runs, counted as wrong and left out of the time: 0.
- Runs that used the shell or a page script and need checking: none.
- Steps the safety reviewer refused: Browser use 0, Computer use 0.
- This is a small test on six made-up web tasks, on one laptop. It says nothing about other apps.
