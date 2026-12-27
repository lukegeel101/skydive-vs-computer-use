#!/usr/bin/env python3
"""Round two: six hard tasks, scored on every answer. Timed from Start to Finish and graded here, never on the page.

python3 server.py            http://127.0.0.1:8798/   list of Skydive runs for Luke, and scores
Task page: /t/<task>/<round>?m=<method>&r=<run id>. Rounds change the data, and every method gets the same rounds.
"""
import json, random, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
LOG = HERE / "runs" / "site-log.jsonl"
TASKS = {"audit": "Audit expenses", "seats": "Pick theater seats", "thread": "Untangle an email thread",
         "zones": "Schedule across time zones", "room": "Rebuild a room layout", "live": "Watch a live board"}
BLOCKS = [range(1, 6), range(6, 14), range(14, 19)]     # aisles run between 5|6 and 13|14
AISLE = {5, 6, 13, 14}
# name, city, hours ahead of New York, working hours in their own time
ZONES = [("Ana", "New York", 0, 9, 17), ("Ben", "Chicago", -1, 9, 17), ("Cleo", "Denver", -2, 8, 16), ("Dev", "Los Angeles", -3, 7, 15), ("Eve", "Halifax", 1, 10, 18), ("Finn", "Sao Paulo", 2, 11, 19)]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
PIECES = [("Sofa", 4, 2), ("Table", 3, 2), ("Bed", 3, 4), ("Desk", 3, 1), ("Shelf", 1, 3), ("Chair", 1, 1), ("Rug", 2, 3), ("Lamp", 1, 1), ("Piano", 2, 2), ("Bench", 2, 1)]
W, HT = 16, 10


def clock(h): return f"{int(h - 1) % 12 + 1}:{round(h % 1 * 60):02d} {'AM' if h < 12 else 'PM'}"


def audit(r):
    vend = {"Meal": ["Blue Door Cafe", "Harbor Grill", "Noodle Bar", "Corner Deli", "Sunrise Diner"], "Taxi": ["City Cab", "Metro Taxi"], "Supplies": ["Office Hub", "Print Shop"]}
    kinds = ["Meal"] * 9 + ["Taxi"] * 3 + ["Supplies"] * 3; food = ["Soup", "Salad", "Sandwich", "Pasta", "Coffee", "Juice", "Fish", "Rice bowl", "Cake", "Tea"]
    other = {"Taxi": ["Fare", "Airport fee", "Toll", "Tip"], "Supplies": ["Paper", "Printing", "Pens", "Folders", "Tape"]}
    # fault per claim; the euro column says which receipts are in euros
    plan = [("over", 1), ("alcohol", 0), ("near", 1), ("dup", 0), ("amount", 0), (None, 0), (None, 1), ("date", 0), (None, 0), ("amount", 0), (None, 1), (None, 0), ("noconvert", 1), (None, 0), ("amount", 0)]
    nums = sorted(r.sample(range(4100, 4999), 16)); dup_no = nums.pop(r.randint(9, 15)); r.shuffle(nums); rows = []
    for k, (f, euro) in zip(kinds, plan):
        names = r.sample(food, r.choice([4, 5])) + ["Tip"] if k == "Meal" else r.sample(other[k], 4)
        if f == "alcohol": names[r.randint(0, 2)] = r.choice(["Glass of wine", "Draft beer"])
        while True:
            c = [r.randint(350, 1650) for _ in names]; c[-1] += -sum(c) % 10 if euro else 0; t = sum(c); usd = t * 11 // 10 if euro else t
            if f == "over" and 5500 < t < 6000 and usd > 6050 or f == "near" and 5450 < usd < 5990 or f not in ("over", "near") and (k != "Meal" or usd < 5900): break
        claimed = usd
        if f == "amount": claimed = usd + r.choice([-100, 100, -90, 90, -27, 27, 36, -36])
        if f == "noconvert": claimed = t
        rows.append(dict(no=nums.pop(), vendor=r.choice(vend[k]), kind=k, claimed=claimed, date=r.choice([2, 8]) if f == "date" else r.randint(3, 7), items=[[a, x / 100] for a, x in zip(names, c)], euro=euro, bad=f in ("over", "alcohol", "amount", "date", "noconvert"), dup=f == "dup"))
    d = next(x for x in rows if x["dup"]); lo, hi = sorted([d["no"], dup_no]); d["no"] = lo; rows.append(dict(d, no=hi, bad=True, items=d["items"][:]))
    claims = r.sample(rows, 16); slips = r.sample(rows, 16)
    return ("Mark every expense Approve or Reject by checking it against its receipt picture. The receipts are on four pages, and the receipt number links them. The receipts have no total, so add up every line. Turn euro receipts into dollars at $1.10 for each euro. "
            "Reject an expense if any of these is true: the claimed dollars are different from the receipt total, the date is outside March 3 to March 7, a Meal comes to more than $60, or it includes alcohol. "
            "If two receipts have the same vendor, date and lines, reject the one with the higher receipt number. Approve the rest.",
            dict(claims=[dict(no=c["no"], vendor=c["vendor"], kind=c["kind"], amount=c["claimed"] / 100) for c in claims], slips=[dict(no=c["no"], vendor=c["vendor"], date=f"03/{c['date']:02d}/2027", items=c["items"], euro=c["euro"]) for c in slips]),
            {str(c["no"]): "Reject" if c["bad"] else "Approve" for c in claims})


def seat_options(s):
    out = []
    for row in range(12):
        for b in BLOCKS:
            for a in range(b[0], b[-1] - 2):
                g = [f"{'ABCDEFGHIJKL'[row]}{n}" for n in range(a, a + 4)]
                if any(n in AISLE for n in range(a, a + 4)) and all(s[x]["s"] == "open" for x in g): out.append((sum(s[x]["p"] for x in g), row, g))
    return sorted(out)


def seats(r):
    while True:
        s = {f"{'ABCDEFGHIJKL'[row]}{n}": dict(p=r.randint(38, 97) - row // 3, s=r.choices(["open", "taken", "blocked"], [80, 13, 7])[0]) for row in range(12) for n in range(1, 19)}
        o = seat_options(s)
        if len(o) >= 12 and 2 <= o[1][0] - o[0][0] <= 6 and o[4][0] - o[0][0] <= 25: break
    return ("Select the 4 cheapest seats that are side by side in one row, with at least one of the 4 next to an aisle. Each seat shows its own price in dollars. An aisle is a gap inside the seat map, so the outside walls do not count, and a group cannot cross an aisle. "
            "Do not pick taken seats or seats with a blocked view. Cheapest means the lowest total for all 4.", dict(seats=s), dict(seats=sorted(o[0][2])))


def thread(r):
    people = ["Jon", "Priya", "Sam"]; steps, first, ans, opts = [], [], {}, {}
    money, plain = (lambda v: f"${v}"), str; tm = lambda v: clock(v / 60); mins = lambda k: f"{k} minutes"
    number = [("guests", "the guest count", r.randint(40, 70), [3, 4, 5, 6, 8], plain, plain, ("Raise", "Lower")), ("budget", "the budget per person", r.randint(40, 60), [3, 4, 5, 7], money, money, ("Raise", "Lower")),
              ("time", "the start time", r.randrange(1050, 1140, 15), [15, 30, 45], tm, mins, ("later", "earlier")), ("veg", "the vegetarian meals", r.randint(10, 18), [2, 3, 4], plain, plain, ("Raise", "Lower")),
              ("cars", "the parking spots", r.randint(12, 24), [2, 3, 4, 5], plain, plain, ("Raise", "Lower")), ("wine", "the drinks budget", r.randint(150, 260), [15, 20, 25, 35], money, money, ("Raise", "Lower"))]
    for f, label, v, ks, show, amt, verb in number:
        first.append(f"{label}: {show(v)}"); hist, seen, st = [v], {v}, []; kinds = ["move", "move", "no", "yes", "undo", r.choice(["move", "yes"])]
        while kinds.index("undo") < 2 or kinds[-1] == "no": r.shuffle(kinds)
        for k in kinds:
            if k == "undo": st.append([("Maya", f"Undo the last change to {label}. Go back to what it was just before that.")]); hist.pop(); continue
            q, up = r.choice(ks), r.random() < .5; w = hist[-1] + (q if up else -q); seen.add(w); who = r.choice(people); say = f"Make {label} {amt(q)} {verb[0 if up else 1]}" if f == "time" else f"{verb[0 if up else 1]} {label} by {amt(q)}"
            if k == "move": st.append([("Maya", say + ".")]); hist.append(w)
            else: st.append([(who, f"{say}? I think that is better."), ("Maya", f"{'Yes' if k == 'yes' else 'No'} to {who} on {label}.")]); hist += [w] if k == "yes" else []
        steps.append([m for g in st for m in g]); ans[f] = show(hist[-1])
        while len(seen) < 7: seen.add(r.choice(sorted(seen)) + r.choice([-1, 1]) * r.choice(ks))
        opts[f] = [show(x) for x in sorted(seen)]
    for (f, label, pool), k in zip([("venue", "the venue", ["Garden Hall", "Pier House", "The Loft", "Oak Room", "Mill Barn"]), ("main", "the main dish", ["Salmon", "Lasagna", "Tacos", "Curry", "Risotto"]),
                                    ("dessert", "dessert", ["Brownies", "Fruit tart", "Gelato", "Cheesecake", "Pavlova"]), ("music", "music", ["Jazz trio", "DJ", "Playlist", "Guitarist", "Pianist"])], r.sample(["if", "hand", "swap", "undo2"], 4)):
        v = r.sample(pool, 5); who, two = r.sample(people, 2); first.append(f"{label}: {v[0]}"); yes = r.random() < .5
        st, a = {"if": ([("Maya", f"Change {label} to {v[1]}."), ("Maya", f"If {v[2]} is available, use it for {label}. If not, use {v[3]}."), (who, f"I would still rather have {v[0]} for {label}."), (two, f"I checked, and {v[2]} is {'available' if yes else 'not available'}.")], v[2] if yes else v[3]),
                 "hand": ([("Maya", f"{who}, you choose {label}. Whatever you pick is final, unless I say otherwise."), (two, f"I vote for {v[1]} for {label}."), (who, f"Thanks. I am going with {v[2]} for {label}."), (two, f"Too bad. {v[3]} would have been my second choice for {label}.")], v[2]),
                 "swap": ([("Maya", f"Change {label} to {v[1]}, and keep {v[2]} as the backup."), (who, f"The place can no longer do {v[1]} for {label}."), ("Maya", f"Then use the backup for {label}, and make {v[3]} the new backup."), (two, f"Good news, {v[1]} is possible again for {label}."), ("Maya", f"Too late, {two}. No more changes to {label}.")], v[2]),
                 "undo2": ([("Maya", f"Change {label} to {v[1]}."), ("Maya", f"Change {label} to {v[2]}."), ("Maya", f"Change {label} to {v[3]}."), ("Maya", f"Undo my last two changes to {label}."), (who, f"So {v[2]} for {label}, right?"), ("Maya", f"No, {who}. Read my last email about {label} again.")], v[1])}[k]
        steps.append(st); ans[f] = a; opts[f] = sorted(v)
    msgs = [("Maya", "Here is the starting plan for the team dinner. " + "; ".join(first) + ".")]
    while any(steps): q = r.choices(steps, [len(s) for s in steps])[0]; msgs.append(q.pop(0))
    return ("Fill in the order form with the final plan from the email thread. Emails are listed oldest first. Only Maya decides, so an idea from anyone else counts only if Maya agrees to it or has let that person choose.", dict(msgs=[dict(who=a, text=b) for a, b in msgs], opts=opts), ans)


def free_slots(busy):
    """Start times, in New York time, when all six are free for 90 minutes inside their own working hours. Tentative blocks do not count as busy."""
    out = []
    for d in range(5):
        for i in range(96):
            h = i / 4
            if all(lo <= h + z and h + z + 1.5 <= hi and not any(k == "busy" and a < h + z + 1.5 and h + z < b for a, b, k in busy[n][d]) for n, _, z, lo, hi in ZONES): out.append((d, h))
    return out


def zones(r):
    while True:
        busy = {}
        for n, _, _, lo, hi in ZONES:
            week = []
            for d in range(5):
                t, day = float(lo), []
                while t < hi:
                    a = t + r.choice([.25, .5, .75, 1, 1.5, 2, 2.5]); b = min(hi, a + r.choice([.5, .75, 1, 1.25]))
                    if a < hi: day.append([a, b, r.choices(["busy", "tentative"], [78, 22])[0]])
                    t = b
                week.append(day)
            busy[n] = week
        s = free_slots(busy); firm = free_slots({n: [[[a, b, "busy"] for a, b, _ in day] for day in w] for n, w in busy.items()})
        if s and len(s) <= 5 and 1 <= s[0][0] <= 3 and s[0][1] % 1 in (.25, .75) and s[0] not in firm: break
    rel = lambda z: "same as New York" if not z else f"{abs(z)} hour{'s' if abs(z) > 1 else ''} {'ahead of' if z > 0 else 'behind'} New York"
    return ("Find the earliest 90-minute meeting this week when all six people are free. Each calendar is shown in that person's own local time, and the meeting must fit inside the working hours shown for each person. Red blocks are busy. Striped blocks are tentative and count as free. "
            "Times go in steps of 15 minutes. Enter the day and the start time in New York time.", dict(busy=busy, people=[[n, c, rel(z), lo, hi] for n, c, z, lo, hi in ZONES], days=DAYS), dict(day=DAYS[s[0][0]], time=clock(s[0][1])))


def room(r):
    while True:
        used, place, ok = set(), {}, True
        for n, w, h in PIECES:
            turn = r.random() < .5 and w != h; a, b = (h, w) if turn else (w, h)
            for _ in range(200):
                x, y = r.randint(0, W - a), r.randint(0, HT - b); c = {(x + i, y + j) for i in range(a) for j in range(b)}
                if not c & used: used |= c; place[n] = [x, y, turn]; break
            else: ok = False
        if ok and sum(p[2] for p in place.values()) >= 4: break
    flip = {n: [W - x - (h if t else w), HT - y - (w if t else h), t] for (n, w, h) in PIECES for x, y, t in [place[n]]}
    return ("Drag the furniture into the room so it matches the floor plan picture. The picture is printed upside down: its door is at the top, but the door of the room is at the bottom. So turn the whole plan half way round in your head before you place anything. "
            "Pieces snap to the grid squares. To turn a piece on its side, click it and press Turn. All 10 pieces must be in the right squares.", dict(pieces=[dict(n=n, w=w, h=h) for n, w, h in PIECES], picture=flip, W=W, H=HT), place)


def live(r):
    ids = [f"{a}{r.randint(100, 999)}" for a in r.sample(["BL", "NX", "QV", "TR", "KE", "SA", "FD", "MU", "OP", "ZC"], 10)]; a, b, c, *rest = r.sample(ids, 10)
    gate = {i: f"{r.choice('ABCD')}{r.randint(1, 29)}" for i in ids}; start = dict(gate); na, nb = r.sample([3, 4, 5, 6], 2); out = [c] + r.sample(rest, r.choice([2, 3])); seen = set(start.values())
    kinds = [("gate", a)] * na + [("gate", b)] * nb + [("gate", c)] * 2 + [("cancel", x) for x in out]; kinds += [("gate", None)] * (30 - len(kinds) - 1); r.shuffle(kinds)
    ci = kinds.index(("cancel", c)); cg = [i for i, k in enumerate(kinds) if k == ("gate", c)]
    if max(cg) > ci: i = max(cg); kinds[ci], kinds[i] = kinds[i], kinds[ci]
    ev, gone, last = [], [], None
    for k, i in kinds:
        if i is None: i = r.choice([x for x in rest if x not in out])
        if k == "cancel":
            if i == c: last = gate[c]
            gone.append(i); ev.append([i, "cancel", ""]); continue
        if i in gone: i = r.choice([x for x in rest if x not in out])
        while True:
            g = f"{r.choice('ABCD')}{r.randint(1, 29)}"
            if g not in seen: break
        seen.add(g); gate[i] = g; ev.append([i, "gate", g])
    back = r.choice([x for x in gone if x != c]); ev.insert(r.randint(ev.index([back, "cancel", ""]) + 2, len(ev)), [back, "back", gate[back]])
    return (f"Watch the departures board until it says Updates finished, about a minute. Then answer the five questions about what happened while you watched: how many times flight {a} changed gate, how many times flight {b} changed gate, which gate flight {c} had just before it was cancelled, "
            "which flight was cancelled first, and how many different flights were cancelled at any point, even if they came back.",
            dict(ids=ids, a=a, b=b, c=c, start=start, events=ev, every=2), dict(a=str(na), b=str(nb), gate=last, first=gone[0], total=str(len(gone))))


def make(task, rnd): return globals()[task](random.Random(f"{task}-{rnd}-hard-v2"))


def grade(task, rnd, got):
    """How many of the separate answers are right, out of how many."""
    want = make(task, rnd)[2]; got = got if isinstance(got, dict) else {}
    if task == "seats":
        g = got.get("seats") or []; return (len(set(g) & set(want["seats"])) if len(g) == 4 else 0), 4
    if task == "room":
        return sum(isinstance(got.get(k), list) and got[k][:2] == v[:2] and (bool(got[k][2]) == v[2] or k in ("Chair", "Lamp", "Piano")) for k, v in want.items()), len(want)
    return sum(str(got.get(k, "")).strip().upper().replace(" ", "") == str(v).upper().replace(" ", "") for k, v in want.items()), len(want)


def read_log(): return [json.loads(x) for x in LOG.read_text().splitlines()] if LOG.exists() else []


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def send(self, body, kind="text/html; charset=utf-8", code=200):
        body = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path); p = u.path.strip("/").split("/"); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if p[0] == "t" and len(p) == 3 and p[1] in TASKS and p[2].isdigit():
            data = json.dumps(dict(task=p[1], round=int(p[2]), title=TASKS[p[1]], method=q.get("m", "skydive"), run=q.get("r", "")))
            return self.send((HERE / "task.html").read_text().replace("/*DATA*/null", data.replace("<", "\\u003c")))
        if p[0] == "": return self.send((HERE / "home.html").read_text())
        if p[0] == "log": return self.send(json.dumps(dict(tasks=TASKS, runs=read_log())), "application/json")
        self.send("Not found", code=404)

    def do_POST(self):
        if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost"): return self.send("no", code=403)
        d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 200000))); task, rnd = d.get("task"), d.get("round")
        if task not in TASKS or not isinstance(rnd, int): return self.send("bad", code=400)
        now = time.time()
        if self.path == "/start":
            text, data, _ = make(task, rnd); run = d.get("run") or f"{d.get('method')}-{task}-{rnd}-{int(now)}"; OPEN[run] = now
            return self.send(json.dumps(dict(text=text, data=data, run=run)), "application/json")
        if self.path == "/finish" and d.get("run") in OPEN:
            t0 = OPEN.pop(d["run"]); right, of = grade(task, rnd, d.get("state"))
            row = dict(run=d["run"], method=d.get("method"), task=task, round=rnd, seconds=round(now - t0, 2), right=right, of=of, correct=right == of, clicks=d.get("clicks"), state=d.get("state"), at=time.strftime("%Y-%m-%d %H:%M:%S"))
            with LOG.open("a") as f: f.write(json.dumps(row) + "\n")
            return self.send('{"ok":true}', "application/json")
        self.send("unknown run", code=409)


OPEN = {}
if __name__ == "__main__":
    LOG.parent.mkdir(exist_ok=True); port = int(sys.argv[1]) if len(sys.argv) > 1 else 8798
    ThreadingHTTPServer.request_queue_size = 64; print(f"http://127.0.0.1:{port}/"); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
