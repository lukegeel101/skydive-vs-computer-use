# Skydive accuracy test results

Compared on the 18 task rounds every tested method has done. Browser use and computer use ran on gpt-6.1-terra at low effort.

| Method | Perfect runs | Answers right | Typical time (median) | Typical tokens (median) | Typical credits (median) |
|---|---|---|---|---|---|
| Skydive | 18 of 18 | 100% | 15 s | not shown by OpenAI | 35.6 (estimate) |
| Browser use | 13 of 18 | 88% | 37 s | 426,113 | 1.4 |
| Computer use | 15 of 18 | 94% | 52 s | 757,740 | 2.2 |

## Perfect runs by task

| Task | Skydive | Browser use | Computer use |
|---|---|---|---|
| audit | 3 of 3 | 2 of 3 | 3 of 3 |
| seats | 3 of 3 | 3 of 3 | 3 of 3 |
| thread | 3 of 3 | 3 of 3 | 3 of 3 |
| zones | 3 of 3 | 2 of 3 | 3 of 3 |
| room | 3 of 3 | 2 of 3 | 3 of 3 |
| live | 3 of 3 | 1 of 3 | 0 of 3 |

## Answers right by task

| Task | Skydive | Browser use | Computer use |
|---|---|---|---|
| audit | 100% | 67% | 100% |
| seats | 100% | 100% | 100% |
| thread | 100% | 100% | 100% |
| zones | 100% | 83% | 100% |
| room | 100% | 97% | 100% |
| live | 100% | 80% | 67% |

## Typical seconds by task

| Task | Skydive | Browser use | Computer use |
|---|---|---|---|
| audit | 10 | 54 | 34 |
| seats | 5 | 24 | 20 |
| thread | 27 | 11 | 54 |
| zones | 17 | 32 | 50 |
| room | 13 | 57 | 56 |
| live | 67 | 75 | 69 |

## Read this before posting

- Perfect means every answer in that run was right. Answers right gives partial credit, and each run counts the same.
- Automatic runs that never pressed Finish, counted as all wrong: 1.
- Runs that used the shell or a page script and need checking: none.
- This is a small test on six made-up web tasks, on one laptop. It says nothing about other apps.
