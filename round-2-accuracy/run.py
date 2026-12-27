#!/usr/bin/env python3
"""Run browser use and computer use through the six hard tasks with the ChatGPT app in Codex mode, on the model Skydive uses. Skydive runs are done by hand.
Before starting, pick GPT-6.1 Terra at Light effort in the app. It uses the screen, so leave the Mac alone while it runs.
Build the small click helper once first: swiftc click.swift -o runs/click

python3 run.py                       all missing runs (6 tasks x 3 rounds x 2 methods), then the report
python3 run.py --trial               one task per method first, to check cost and that both tools work
python3 run.py --film room          one browser-use run that is not scored, for recording (add --method computer)
python3 run.py --report              write results.md from what is on file
Stops at once on a usage limit; run it again later and it carries on. Never buys credits.
"""
import argparse, json, os, statistics, subprocess, sys, time, urllib.request
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent; RUNS = HERE / "runs"; TOKENS = RUNS / "tokens.jsonl"; SITE = "http://127.0.0.1:8798"
EMPTY = Path.home() / "Documents/Codex/skydive-test-empty"  # the chats open here, so the answers are out of reach
MODEL, EFFORT = "gpt-6.1-terra", "low"
RATE = dict(input=25, cached=1.25, output=125)  # credits per 1M tokens, Standard speed
WEEK_STOP = 93                                  # stop here, so the week's limit is not used up by this test
SKYDIVE_PER_MIN = 50                            # credits, Default speed
SKYDIVE_SESSION = 768                           # seconds, Dec 27: it was on for 813 s in the macOS log, less about 45 s for two repeated runs that are not counted
OF = dict(audit=16, seats=4, thread=10, zones=2, room=10, live=5)  # answers in each task
SAY = "Press Start, do the task shown on the page, then press Finish."
ONLY = " Work only through the page on screen. Do not use shell commands, files, web requests or page scripts, and do not read the page's source."
TASKS = ["audit", "seats", "thread", "zones", "room", "live"]
NAMES = dict(skydive="Skydive", browser="Browser use", computer="Computer use")


def rows(path): return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def site_up():
    try: urllib.request.urlopen(SITE + "/log", timeout=3); return None
    except OSError:
        p = subprocess.Popen([sys.executable, "server.py"], cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5); return p


def osa(line): return subprocess.run(["osascript", "-e", line], capture_output=True, text=True).stdout.strip()


def send_button():
    x, y, w, h = [int(v) for v in osa('tell application "System Events" to tell process "ChatGPT" to get {position, size} of window 1').split(", ")]
    return [str((x + 241 + x + w) // 2 + 346), str(y + h - 38)]


def wait_for_quiet(seconds=8, limit=1500):
    """Nobody has touched the keyboard or mouse for a while. Returns False if the Mac stays in use."""
    t = time.time()
    while time.time() - t < limit:
        line = next(x for x in subprocess.run(["ioreg", "-c", "IOHIDSystem"], capture_output=True, text=True).stdout.splitlines() if "HIDIdleTime" in x)
        if int(line.split("=")[1]) / 1e9 >= seconds: return True
        time.sleep(3)
    return False


def close_safari_tabs():
    osa(f'if application "Safari" is running then tell application "Safari" to close (every tab of every window whose URL starts with "{SITE}")')


def session(run, since):
    """The app's own local record of this chat, which holds the tokens."""
    for f in sorted((Path.home() / ".codex/sessions").glob(time.strftime("%Y/%m/%d") + "/*.jsonl"), key=os.path.getmtime, reverse=True)[:6]:
        if os.path.getmtime(f) >= since and run in f.read_text(errors="ignore"): return f


def one(method, task, rnd, scored=True, limit=900):
    """One new chat in the ChatGPT app (Codex mode, model picked there): browser use only works for chats the app starts."""
    run = f"{method if scored else 'film'}-{task}-{rnd}-{int(time.time())}"; url = f"{SITE}/t/{task}/{rnd}?m={method if scored else 'film'}&r={run}"
    if method == "browser": prompt = f"[@Browser](plugin://browser@openai-bundled) Open {url} in the in-app browser. {SAY}{ONLY}"
    else:
        close_safari_tabs(); subprocess.run(["open", "-a", "Safari", url]); time.sleep(3)
        prompt = f"[@Computer](plugin://computer-use@openai-bundled) Use the Safari window that shows {url}. {SAY}{ONLY}"
    EMPTY.mkdir(parents=True, exist_ok=True); t = time.time()
    subprocess.run(["open", f"codex://threads/new?path={quote(str(EMPTY), safe='')}&prompt={quote(prompt, safe='')}"]); time.sleep(4)
    if osa('tell application "System Events" to get name of first process whose frontmost is true') != "ChatGPT": print("Skipped: ChatGPT is not in front, so someone is using the Mac.", flush=True); return "busy"
    subprocess.run([str(RUNS / "click"), *send_button()]); events, f, done = [], None, False
    while time.time() - t < limit and not done:
        time.sleep(1); f = f or session(run, t)
        if f: events = [json.loads(x) for x in f.read_text().splitlines() if x.endswith("}")]; done = any(e["payload"].get("type") in ("task_complete", "turn_aborted") for e in events if e["type"] == "event_msg")
        elif time.time() - t > 45: print("Skipped: the chat did not start, trying again.", flush=True); return "busy"
        elif int(time.time() - t) % 12 == 0: subprocess.run([str(RUNS / "click"), *send_button()])  # the first click sometimes does not register
    if any(e["payload"].get("type") == "turn_aborted" for e in events): print("Skipped: the app cut this chat off, trying again.", flush=True); return "busy"
    pay = [e["payload"] for e in events]; ctx = next((e["payload"] for e in events if e["type"] == "turn_context"), {})
    if any("usage limit" in json.dumps(p).lower() for p in pay if p.get("type") == "error"): print("Stopped: OpenAI says the usage limit is reached."); return None
    if ctx.get("model") != MODEL or ctx.get("effort") != EFFORT: print(f"Stopped: the app is on {ctx.get('model')} at {ctx.get('effort')}, not {MODEL} at {EFFORT}. Pick it in the app first."); return None
    counts = [p for p in pay if p.get("type") == "token_count" and p.get("info")]; use = counts[-1]["info"]["total_token_usage"] if counts else {}
    u = {k: use.get(k, 0) for k in ("input_tokens", "cached_input_tokens", "output_tokens")}
    credits = ((u["input_tokens"] - u["cached_input_tokens"]) * RATE["input"] + u["cached_input_tokens"] * RATE["cached"] + u["output_tokens"] * RATE["output"]) / 1e6
    calls = [(p.get("name"), str(p.get("arguments") or p.get("input"))) for p in pay if p.get("type") in ("function_call", "custom_tool_call")]
    refused = sum("rejected due to unacceptable risk" in json.dumps(p) for p in pay if str(p.get("type")).endswith("call_output"))
    site = next((r for r in rows(RUNS / "site-log.jsonl") if r["run"] == run), None)
    row = dict(run=run, method=method, task=task, round=rnd, total_seconds=round(time.time() - t, 1), has_tokens=bool(use), **u, credits=round(credits, 2), calls=len(calls), refused=refused,
               shell_commands=sum(n != "js" for n, _ in calls), page_scripts=sum(any(w in c for w in ("evaluate(", "fetch(", "innerHTML", "cdp")) for _, c in calls), weekly_percent=(counts[-1].get("rate_limits") or {}).get("primary", {}).get("used_percent") if counts else None,
               timed_out=not done, finished=bool(site), correct=bool(site and site["correct"]), right=site["right"] if site else 0, of=OF[task], seconds=site["seconds"] if site else None, session=str(f))
    if scored:
        with TOKENS.open("a") as out: out.write(json.dumps(row) + "\n")
    flags = "".join(f", {k} {row[k]}" for k in ("refused", "shell_commands", "page_scripts") if row[k])
    print(f"{NAMES[method]:13}{task:9}round {rnd}: {str(row['right']) + ' of ' + str(row['of']) + ' right' if site else 'did not finish'}, {row['seconds']} s on the task, {u['input_tokens'] + u['output_tokens']:,} tokens, {credits:.1f} credits{flags}, week {row['weekly_percent']}%", flush=True)
    return row


def latest(rs):
    d = {}
    for r in rs: d[r["task"], r["round"]] = r
    return d


def first(rs):
    """Skydive keeps its memory between runs, so a repeat of the same round is not a fresh try."""
    d = {}
    for r in rs: d.setdefault((r["task"], r["round"]), r)
    return d


def report():
    """Accuracy first: every separate answer counts, and each run is worth the same."""
    site = rows(RUNS / "site-log.jsonl"); tok = rows(TOKENS)
    sets = {m: latest([r for r in tok if r["method"] == m]) for m in ("browser", "computer")}
    sets["skydive"] = {k: dict(r, finished=True) for k, r in first([r for r in site if r["method"] == "skydive"]).items()}
    shared = set.intersection(*(set(s) for s in sets.values() if s)) if any(sets.values()) else set()
    med = lambda xs, f: f.format(statistics.median(xs)) if xs else "-"
    share = lambda s: f"{100 * statistics.mean(r['right'] / r['of'] for r in s):.0f}%" if s else "-"
    pick = lambda m, t=None: [sets[m][k] for k in sorted(shared) if k in sets[m] and t in (None, k[0])]
    out = ["# Skydive accuracy test results", "", f"Compared on the {len(shared)} task rounds every tested method has done. Browser use and computer use ran on {MODEL} at {EFFORT} effort.", "",
           "| Method | Perfect runs | Answers right | Typical time (median) | Typical tokens (median) | Typical credits (median) |", "|---|---|---|---|---|---|"]
    for m in ("skydive", "browser", "computer"):
        s = pick(m)
        if not s: out.append(f"| {NAMES[m]} | not run yet | - | - | - | - |"); continue
        sky = SKYDIVE_SESSION and f"{SKYDIVE_SESSION / len(s) / 60 * SKYDIVE_PER_MIN:.1f} (estimate)"
        out.append(f"| {NAMES[m]} | {sum(r['correct'] for r in s)} of {len(s)} | {share(s)} | {med([r['seconds'] for r in s if r['seconds'] is not None], '{:.0f} s')} | "
                   + (f"not shown by OpenAI | {sky or 'not measured yet'} |" if m == "skydive" else f"{med([r['input_tokens'] + r['output_tokens'] for r in s if r['has_tokens']], '{:,.0f}')} | {med([r['credits'] for r in s if r['has_tokens']], '{:.1f}')} |"))
    for title, cell in (("Perfect runs by task", lambda s: f"{sum(r['correct'] for r in s)} of {len(s)}" if s else "-"), ("Answers right by task", share),
                        ("Typical seconds by task", lambda s: med([r["seconds"] for r in s if r["seconds"] is not None], "{:.0f}"))):
        out += ["", f"## {title}", "", "| Task | " + " | ".join(NAMES.values()) + " |", "|---|---|---|---|"] + [f"| {t} | " + " | ".join(cell(pick(m, t)) for m in NAMES) + " |" for t in TASKS]
    bad = [r["run"] for r in tok if r["shell_commands"] or r["page_scripts"]]
    out += ["", "## Read this before posting", "", "- Perfect means every answer in that run was right. Answers right gives partial credit, and each run counts the same.",
            f"- Automatic runs that never pressed Finish, counted as all wrong: {sum(not r['finished'] for m in ('browser', 'computer') for r in pick(m))}.",
            f"- Runs that used the shell or a page script and need checking: {', '.join(bad) or 'none'}.",
            "- This is a small test on six made-up web tasks, on one laptop. It says nothing about other apps."]
    (HERE / "results.md").write_text("\n".join(out) + "\n"); print("\n".join(out))


def main():
    a = argparse.ArgumentParser(); a.add_argument("--trial", action="store_true"); a.add_argument("--report", action="store_true"); a.add_argument("--film", choices=TASKS); a.add_argument("--method", choices=["browser", "computer"])
    a = a.parse_args(); RUNS.mkdir(exist_ok=True)
    if a.report: return report()
    mine = site_up(); methods = [a.method] if a.method else ["browser", "computer"]
    try:
        if a.film: one(a.method or "browser", a.film, 9, scored=False); return
        done = {(r["method"], r["task"], r["round"]) for r in rows(TOKENS)}
        todo = [(m, t, r) for r in (1, 2, 3) for t in TASKS for m in (methods if (r + TASKS.index(t)) % 2 else methods[::-1]) if (m, t, r) not in done]
        if a.trial: todo = [x for x in todo if x[1:] == ("seats", 1)]
        fails = 0
        for x in todo:
            row, tries = "busy", 0
            while row == "busy" and tries < 6: row = one(*x) if wait_for_quiet() else None; tries += 1
            if row == "busy": print("Stopped: this run would not start after 6 tries."); break
            if row is None: break
            if row['timed_out']: print('Stopped: a chat was still working after 15 minutes. Stop it in the app before going on.'); break
            if (row['weekly_percent'] or 0) >= WEEK_STOP: print(f"Stopped: {row['weekly_percent']}% of the weekly limit is used, and the rest is left for the Skydive runs."); break
            fails = 0 if row["finished"] else fails + 1
            if fails == 3: print("Stopped: three runs in a row did not finish, so something is broken."); break
        report()
    finally:
        close_safari_tabs()
        if mine: mine.terminate()


if __name__ == "__main__": main()
