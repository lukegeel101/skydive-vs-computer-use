"""Checks the graders and the published scores. Run: python3 -m unittest discover -s tests"""
import contextlib, copy, hashlib, importlib.util, io, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEED, HARD = ROOT / "round-1-speed", ROOT / "round-2-accuracy"


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder.name}-{name}", folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod


def rows(path): return [json.loads(x) for x in path.read_text().splitlines()]


class Results(unittest.TestCase):
    def test_right_answers_get_full_marks(self):
        for folder in (SPEED, HARD):
            s = load(folder, "server")
            for task in s.TASKS:
                for rnd in (1, 2, 3):
                    with self.subTest(folder.name, task=task, round=rnd):
                        g = s.grade(task, rnd, copy.deepcopy(s.make(task, rnd)[2]))
                        self.assertTrue(g is True or g[0] == g[1] > 0)

    def test_empty_and_wrong_answers_do_not(self):
        for folder in (SPEED, HARD):
            s = load(folder, "server")
            for task in s.TASKS:
                with self.subTest(folder.name, task=task):
                    self.assertIn(s.grade(task, 1, {}), (False, (0, s.make(task, 1)[2].__len__()), (0, 4)))
                    other = s.grade(task, 1, copy.deepcopy(s.make(task, 2)[2]))
                    self.assertTrue(other is False or other[0] < other[1])

    def test_saved_runs_grade_the_same_again(self):
        for folder in (SPEED, HARD):
            s = load(folder, "server"); saved = rows(folder / "runs/site-log.jsonl")
            for r in saved:
                if r["method"] not in ("skydive", "browser", "computer"): continue  # your own games
                g = s.grade(r["task"], r["round"], r["state"])
                self.assertEqual(g, r["correct"] if folder == SPEED else (r["right"], r["of"]), r["run"])

    def test_every_method_did_every_round_once(self):
        for folder in (SPEED, HARD):
            sky = [(r["task"], r["round"]) for r in rows(folder / "runs/site-log.jsonl") if r["method"] == "skydive"]
            auto = [(r["method"], r["task"], r["round"]) for r in rows(folder / "runs/tokens.jsonl")]
            self.assertEqual((len(sky), len(set(sky)), len(auto), len(set(auto))), (18, 18, 36, 36))

    def test_the_report_matches_the_saved_runs(self):
        for folder in (SPEED, HARD):
            before = (folder / "results.md").read_text()
            try:
                with contextlib.redirect_stdout(io.StringIO()): load(folder, "run").report()
                self.assertEqual((folder / "results.md").read_text(), before)
            finally: (folder / "results.md").write_text(before)

    def test_the_hard_test_has_not_changed_since_it_was_locked(self):
        for line in (HARD / "runs/locked.sha256").read_text().splitlines():
            digest, name = line.split()
            self.assertEqual(hashlib.sha256((HARD / name).read_bytes()).hexdigest(), digest, name)


if __name__ == "__main__": unittest.main()
