#!/usr/bin/env python3
"""Local test site: six everyday tasks, timed from Start to Finish and graded here, never on the page.

python3 server.py            http://127.0.0.1:8796/          list of Skydive runs for Luke
                             http://127.0.0.1:8796/results   scores for every method
Task page: /t/<task>/<round>?m=<method>&r=<run id>. Rounds change the data, and every method gets the same rounds.
"""
import json, random, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
LOG = HERE / "runs" / "site-log.jsonl"
TASKS = {"book": "Book a table", "flight": "Find the right flight", "cart": "Fill a shopping cart",
         "receipt": "Fix a receipt", "board": "Sort a task board", "settings": "Change buried settings"}
MONTH = "March 2027"


def make(task, rnd):
    """Return (instruction, page data, right answer) for one task and round."""
    r = random.Random(f"{task}-{rnd}-v1")
    if task == "book":
        day, party, t = r.randint(3, 28), r.choice([3, 4, 5, 6, 7]), r.choice(["5:30 PM", "6:15 PM", "7:00 PM", "7:45 PM", "8:30 PM"])
        area, note = r.choice(["Patio", "Bar", "Window"]), r.choice(["Peanut allergy", "Birthday dinner", "Need a high chair"])
        name = r.choice(["Sam Rivera", "Alex Chen", "Jordan Blake"])
        return (f"Book a table for {party} people on {MONTH.split()[0]} {day} at {t}. Choose {area} seating. Put it under the name {name} and add the note \"{note}\".",
                {}, dict(day=day, party=party, time=t, area=area, name=name, note=note))
    if task == "flight":
        rows = []
        for i in range(24):
            dep = r.randint(5, 17); dur = r.randint(2, 6)
            rows.append(dict(id=f"{r.choice(['BL','NX','QV','TR'])}{r.randint(100,999)}-{i}", dep=dep, arr=dep + dur, stops=r.choice([0, 0, 1, 2]), bag=r.random() < .6, price=r.randint(90, 420)))
        for i, p in enumerate(r.sample(range(90, 421), 24)): rows[i]["price"] = p
        ok = [f for f in rows if f["stops"] == 0 and f["arr"] <= 17 and f["bag"]]
        return ("Select the cheapest flight that is nonstop, arrives by 5 PM, and includes a bag.", dict(rows=rows), dict(id=min(ok, key=lambda f: f["price"])["id"]))
    if task == "cart":
        items = ["T-shirt", "Hoodie", "Cap", "Socks", "Backpack", "Water bottle"]; r.shuffle(items)
        colors = ["Black", "Blue", "Green", "Red"]
        want = {n: dict(color=r.choice(colors), qty=r.randint(2, 4)) for n in items[:3]}
        ship = r.choice(["Standard", "Express", "Pickup"]); show = items[:]; r.shuffle(show)
        text = ", ".join(f"{v['qty']} {v['color'].lower()} {k.lower()}{'' if k == 'Socks' else 's'}" for k, v in want.items())
        return (f"Add these to the cart: {text}. Then choose {ship} shipping. Leave everything else out.", dict(items=show, colors=colors), dict(cart=want, ship=ship))
    if task == "receipt":
        names = r.sample(["Coffee beans", "Oat milk", "Bananas", "Chicken", "Rice", "Eggs", "Spinach", "Yogurt", "Pasta", "Olive oil"], 8)
        right = [round(r.uniform(2, 24), 2) for _ in names]; typed = right[:]
        for i in r.sample(range(8), 3):
            s = f"{right[i]:.2f}".replace(".", ""); a = list(s); j = r.randrange(len(a)); a[j] = str((int(a[j]) + r.randint(1, 8)) % 10)
            if a[0] == "0": a[0] = "3"
            typed[i] = int("".join(a)) / 100
        return ("Three prices in the table do not match the receipt picture. Correct those three prices in the table.",
                dict(names=names, picture=right, typed=typed), dict(prices=right))
    if task == "board":
        cards = r.sample(["Pay rent", "Call the dentist", "Renew passport", "Water plants", "Book train", "Return shoes", "Fix bike", "Email landlord"], 6)
        start = {c: r.choice(["To do", "Doing", "Done"]) for c in cards}; move = r.sample(cards, 3); end = dict(start); bits = []
        for c in move:
            end[c] = r.choice([x for x in ["To do", "Doing", "Done"] if x != start[c]]); bits.append(f"{c} to {end[c]}")
        return ("Drag these cards: " + ", ".join(bits) + ". Leave the other cards where they are.", dict(cards=cards, start=start), dict(board=end))
    vol, theme, size = r.choice([15, 35, 45, 65, 85]), r.choice(["Dark", "Auto"]), r.choice(["Small", "Large", "Extra large"])
    off = r.choice(["Marketing emails", "Weekly summary", "Sounds"])
    base = dict(volume=50, theme="Light", size="Medium", toggles={"Marketing emails": True, "Weekly summary": True, "Sounds": True, "Calendar alerts": True})
    ans = json.loads(json.dumps(base)); ans.update(volume=vol, theme=theme, size=size); ans["toggles"][off] = False
    return (f"In the settings, set the volume to exactly {vol}, the theme to {theme}, the text size to {size}, and turn off {off}. Change nothing else.", base, ans)


def grade(task, rnd, got):
    want = make(task, rnd)[2]
    if task == "book":
        got = dict(got, name=str(got.get("name", "")).strip(), note=str(got.get("note", "")).strip().rstrip("."))
        return {k: str(v).lower() for k, v in want.items()} == {k: str(got.get(k)).lower() for k in want}
    if task == "receipt":
        try: return [round(float(x), 2) for x in got["prices"]] == want["prices"]
        except (KeyError, ValueError, TypeError): return False
    return got == want


def read_log():
    return [json.loads(x) for x in LOG.read_text().splitlines()] if LOG.exists() else []


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, body, kind="text/html; charset=utf-8", code=200):
        body = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path); p = u.path.strip("/").split("/"); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if p[0] == "t" and len(p) == 3 and p[1] in TASKS and p[2].isdigit():
            data = json.dumps(dict(task=p[1], round=int(p[2]), title=TASKS[p[1]], month=MONTH, method=q.get("m", "skydive"), run=q.get("r", "")))
            return self.send((HERE / "task.html").read_text().replace("/*DATA*/null", data.replace("<", "\\u003c")))
        if p[0] == "" or p[0] == "results":
            return self.send((HERE / "home.html").read_text())
        if p[0] == "log": return self.send(json.dumps(dict(tasks=TASKS, runs=read_log())), "application/json")
        self.send("Not found", code=404)

    def do_POST(self):
        if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost"): return self.send("no", code=403)
        d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 200000)))
        task, rnd = d.get("task"), d.get("round")
        if task not in TASKS or not isinstance(rnd, int): return self.send("bad", code=400)
        now = time.time()
        if self.path == "/start":
            text, data, _ = make(task, rnd); run = d.get("run") or f"{d.get('method')}-{task}-{rnd}-{int(now)}"
            OPEN[run] = now
            return self.send(json.dumps(dict(text=text, data=data, run=run)), "application/json")
        if self.path == "/finish" and d.get("run") in OPEN:
            t0 = OPEN.pop(d["run"])
            row = dict(run=d["run"], method=d.get("method"), task=task, round=rnd, seconds=round(now - t0, 2), correct=grade(task, rnd, d.get("state") or {}),
                       clicks=d.get("clicks"), state=d.get("state"), at=time.strftime("%Y-%m-%d %H:%M:%S"))
            with LOG.open("a") as f: f.write(json.dumps(row) + "\n")
            return self.send('{"ok":true}', "application/json")
        self.send("unknown run", code=409)


OPEN = {}
if __name__ == "__main__":
    LOG.parent.mkdir(exist_ok=True)
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8796
    print(f"http://127.0.0.1:{port}/"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
