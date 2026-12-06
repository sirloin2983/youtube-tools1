"""src/friendapp/trial.py(裏で試す係)と dev/friend_trial.py・src/human/friend/trials.py のテスト。作り物の束・鍵・Dropbox だけを使う。
リポジトリ直下で: py -3.12 -m unittest tests/friendapp/test_trial.py"""
import hashlib
import io
import json
import os
import sys
import threading
import time
import unittest
import zipfile
from unittest import mock

os.environ.setdefault("YTT_DATA_DIR", "inplace")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (os.path.join(ROOT, "src"), os.path.join(ROOT, "dev"), os.path.join(ROOT, "tests"), os.path.dirname(os.path.abspath(__file__))):
    if p not in sys.path:
        sys.path.insert(0, p)
import testkit  # noqa: E402
import friend_trial as P  # noqa: E402
import signing_key as K  # noqa: E402
from friendapp import diag as D, dropbox as X, signing, sync as S, trial as T  # noqa: E402
from human.friend import bugs, trials  # noqa: E402
from test_sync import FakeIo  # noqa: E402
from ytt import procs  # noqa: E402

RUN = r'''
import argparse, json, os, subprocess, sys, time
ap = argparse.ArgumentParser()
for k in ("--item", "--work", "--app", "--out"):
    ap.add_argument(k)
a = ap.parse_args()
open(os.path.join(a.work, "x"), "w").close()
if a.item == "crash":
    print("落ちた所 " + a.app); sys.exit(3)
if a.item == "slow":
    c = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    open(os.path.join(a.app, "pids.txt"), "a").write("%d %d\n" % (os.getpid(), c.pid))
    if not os.path.exists(os.path.join(a.app, "go.txt")):
        time.sleep(60)
    c.kill()
doc = {"state": "fail" if a.item == "bad" else "skip" if a.item == "skip" else "ok", "gpu": "NVIDIA", "path": os.path.join(a.work, "x"),
       "env": sorted(k for k in os.environ if k.startswith(("YTT", "FR_")) or k == "USERNAME"), "other": r"D:\動画 集\秘密\a.mp4"}
json.dump(doc, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
'''


def bundle(path, items, tid="t-1207", sec=30, change=None, **more):
    files = {"run.py": RUN.encode("utf-8"), "python/python.exe": b"MZ"}
    m = dict({"schema": 1, "id": tid, "run": "run.py", "items": [{"id": i, "sec": sec} for i in items],
              "files": {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}}, **more)
    files.update(change or {})
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("manifest.json", json.dumps(m))
        for k, v in files.items():
            z.writestr(k, v)
    return path


@unittest.skipUnless(os.name == "nt", "Windows だけ")
class TrialTest(unittest.TestCase):
    def setUp(self):
        self.tmp = testkit.tempdir(self, "friendtrial-")
        self.key, self.pub = os.path.join(self.tmp, "signing.key"), os.path.join(self.tmp, "pub.json")
        K.new(self.key, self.pub)
        home = os.path.join(self.tmp, "home")
        data = os.path.join(home, "data")
        self.places = {"home": home, "data": data, "friend": os.path.join(data, "app", "friendapp"), "outbox": os.path.join(data, "app", "outbox")}
        os.makedirs(self.places["friend"])
        self.t, self.busy, self.logs = [time.time()], [False], []
        self.io = FakeIo(self.clock)
        self.env = dict(os.environ, YTT_FRIEND_LAUNCHER="1", YTT_FRIEND_TOKEN="secret-token", USERNAME="tarou")
        self.sync = mock.Mock(config=lambda: "cfg", client_factory=lambda cfg, cancelled: self.io)
        self.new()

    def clock(self):
        return self.t[0]

    def new(self, **kw):
        """アプリを開き直した"""
        self.diag = D.Diag(self.places, clock=self.clock, env=self.env, gpu_fn=lambda: {"name": "RTX", "vendor": "nvidia", "vramGB": 12})
        self.tr = T.Trial(self.places, lambda: self.busy[0], self.sync, self.diag, clock=self.clock, log=self.logs.append, env=self.env,
                          keys=signing.load_keys(self.pub), launch=lambda cmd, *a: T.start([sys.executable] + cmd[1:], *a), poll=0.05, quiet=0, **kw)
        self.addCleanup(self.tr.stop)

    def put(self, items, **kw):
        z = bundle(os.path.join(self.tmp, "b.zip"), items, **kw)
        out = os.path.join(self.tmp, "試し")
        doc = P.publish(z, out, self.key, self.pub, now=self.t[0])
        for n in os.listdir(out):
            with open(os.path.join(out, n), "rb") as f:
                self.io.put("/試し/" + n, f.read())
        return doc

    def ticks(self, n):
        for _ in range(n):
            self.tr.tick()
            self.t[0] += T.RETRY_SPACE
        return self.sent()

    def sent(self):
        box = self.places["outbox"]
        got = []
        for n in sorted(os.listdir(box)) if os.path.isdir(box) else []:
            with open(os.path.join(box, n), encoding="utf-8") as f:
                got.append(json.load(f))
        return got

    def test_runs_all_reports_and_cleans(self):
        self.put(["a", "crash", "bad", "skip"])
        docs = self.ticks(8)
        self.assertEqual([d["trial"]["state"] for d in docs], ["running", "running", "running", "done"])
        last = docs[-1]
        self.assertEqual({i["id"]: (i["state"], len(i["tries"])) for i in last["trial"]["items"]},
                         {"a": ("ok", 1), "crash": ("crash", 2), "bad": ("fail", 2), "skip": ("skip", 1)})
        self.assertEqual((last["kind"], last["code"], last["pc"]["gpu"]["name"]), ("trial", "trial", "RTX"))
        res = last["trial"]["items"][0]["tries"][0]["res"]
        self.assertEqual((res["env"], res["gpu"]), ([], "NVIDIA"))   # 合言葉・名前を渡していない
        text = json.dumps(last, ensure_ascii=False)
        for word in (self.tmp.replace("\\", "\\\\"), "secret-token", "動画 集", "tarou"):
            self.assertNotIn(word, text)
        self.assertIn("落ちた所 <app>", text)
        self.assertFalse(os.path.exists(os.path.join(self.places["home"], "trial")))
        self.io.downloads.clear()
        self.new()
        self.ticks(3)   # 済んだ束は二度と動かさない
        self.assertEqual((self.io.downloads, len(self.sent())), ([], 4))

    def pids(self):
        with open(os.path.join(self.places["home"], "pids.txt")) as f:
            return [int(x) for x in f.read().split()]

    def slow(self):
        """slow を別の糸で動かし、孫まで起きるのを待つ"""
        t = threading.Thread(target=self.tr.tick)
        t.start()
        p = os.path.join(self.places["home"], "pids.txt")
        end = time.time() + 20
        while time.time() < end and not (os.path.exists(p) and len(self.pids()) % 2 == 0 and self.pids()):
            time.sleep(0.05)
        return t

    def gone(self, pids):
        end = time.time() + 10
        while time.time() < end and any(procs.pid_alive(p) for p in pids):
            time.sleep(0.05)
        self.assertFalse([p for p in pids if procs.pid_alive(p)])

    def test_yields_to_friend_and_starts_over(self):
        self.put(["slow"])
        t = self.slow()
        self.busy[0] = True
        t.join(10)
        self.gone(self.pids())
        self.assertEqual(self.sent(), [])
        self.ticks(1)
        self.assertEqual(len(self.pids()), 2)   # 忙しい間は始めない
        self.busy[0] = False
        time.sleep(0.1)   # 様子は poll 秒ごとに見る
        open(os.path.join(self.places["home"], "go.txt"), "w").close()
        docs = self.ticks(1)
        self.assertEqual((docs[-1]["trial"]["state"], docs[-1]["trial"]["items"][0]["tries"][0]["state"]), ("done", "ok"))
        self.assertEqual((len(docs[-1]["trial"]["items"][0]["tries"]), docs[-1]["trial"]["cuts"]), (1, {}))

    def test_stop_kills_children_and_next_start_continues(self):
        self.put(["a", "slow"])
        self.ticks(1)
        t = self.slow()
        self.tr.stop()
        t.join(10)
        self.gone(self.pids())
        self.io.downloads.clear()
        open(os.path.join(self.places["home"], "go.txt"), "w").close()
        self.new()
        docs = self.ticks(1)
        self.assertEqual((docs[-1]["trial"]["state"], [i["state"] for i in docs[-1]["trial"]["items"]]), ("done", ["ok", "ok"]))
        self.assertEqual(self.io.downloads, [])   # 束は取り直さず、残りだけ

    def test_power_cut_is_counted_and_damaged_bundle_is_fetched_again(self):
        self.put(["a", "b"])
        self.ticks(1)
        p = os.path.join(self.places["friend"], "trial.json")
        for n in range(T.CUTS):
            with open(p, encoding="utf-8") as f:
                st = json.load(f)
            st["cur"]["running"] = "b"
            with open(p, "w", encoding="utf-8") as f:
                json.dump(st, f)
            self.new()
            self.tr._load()
        run = os.path.join(self.places["home"], "trial", "t-1207", "run.py")
        with open(run, "wb") as f:
            f.write(b"\0" * 10)
        self.io.downloads.clear()
        docs = self.ticks(1)
        self.assertEqual({i["id"]: i["state"] for i in docs[-1]["trial"]["items"]}, {"a": "ok", "b": "cut"})
        self.assertEqual(len(self.io.downloads), 1)

    def test_timeout(self):
        self.put(["slow"], sec=1)
        docs = self.ticks(2)
        self.assertEqual([t["state"] for t in docs[-1]["trial"]["items"][0]["tries"]], ["timeout", "timeout"])
        self.gone(self.pids())

    def test_never_runs_unsigned_wrong_or_expired(self):
        doc = self.put(["a"])
        base = {k: v for k, v in doc.items() if k != "sig"}
        with mock.patch.object(self.tr, "launch") as run:
            for d in (base, dict(doc, sha256="0" * 64), dict(doc, id="other-1"), dict(doc, sig=dict(doc["sig"], key="x")), [], "x"):
                self.io.put("/試し/latest.json", json.dumps(d).encode("utf-8"))
                self.ticks(1)
            name, seed = K.load(self.key)
            for d in (dict(base, expires=int(self.t[0]) - 1), dict(base, kind="update"), dict(base, file="../x.zip"), dict(base, unpacked=True)):
                self.io.put("/試し/latest.json", json.dumps(signing.sign(d, seed, name)).encode("utf-8"))
                self.ticks(1)
            run.assert_not_called()
        self.assertEqual((self.io.downloads, self.sent()), ([], []))

    def test_wrong_zip_is_not_run_and_reported(self):
        self.put(["a"])
        self.io.put("/試し/friend-trial-t-1207.zip", b"x" * 100)
        with mock.patch.object(self.tr, "launch") as run:
            docs = self.ticks(3)
            run.assert_not_called()
        self.assertEqual([d["trial"]["state"] for d in docs], ["broken"])
        self.assertFalse(os.path.exists(os.path.join(self.places["home"], "trial")))

    def test_zip_slip(self):
        z = os.path.join(self.tmp, "slip.zip")
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("../../x.py", "x")
        with self.assertRaises(ValueError):
            self.tr._extract(z, os.path.join(self.tmp, "a", "b"), {"unpacked": 100})
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "x.py")))

    def test_no_space_reports_once_and_three_days_end(self):
        self.put(["a"])
        self.new(disk_min=lambda: 10 ** 9)
        docs = self.ticks(3)
        self.assertEqual([d["trial"]["state"] for d in docs], ["nospace"])
        self.assertEqual(self.io.downloads, [])
        self.t[0] += T.KEEP_SEC
        self.assertEqual(self.ticks(2)[-1]["trial"]["state"], "expired")
        self.assertIsNone(self.tr.state["cur"])

    def test_withdraw_stops_before_next_item(self):
        self.put(["a", "b"])
        self.ticks(1)
        self.io.files.clear()
        docs = self.ticks(1)
        self.assertEqual((docs[-1]["trial"]["state"], docs[-1]["trial"]["left"]), ("withdrawn", ["b"]))

    def test_never_breaks_the_app(self):
        self.put(["a"])
        self.io.fail["/試し/latest.json"] = X.DropboxError("通信", 0)
        self.ticks(1)
        self.io.fail["/試し/latest.json"] = RuntimeError("思わぬ例外")
        self.ticks(1)
        self.tr.yielding = mock.Mock(side_effect=RuntimeError)
        self.ticks(1)
        self.assertEqual(self.sent(), [])

    def test_only_from_exe_and_not_on_maker_pc(self):
        self.assertTrue(self.tr.enabled())
        os.makedirs(os.path.join(self.places["data"], "app"), exist_ok=True)
        with open(os.path.join(self.places["data"], "app", "prefs.json"), "w") as f:
            json.dump({"intake": {"folder": "D:/x"}}, f)
        self.assertFalse(self.tr.enabled())
        os.remove(os.path.join(self.places["data"], "app", "prefs.json"))
        self.env["YTT_FRIEND_LAUNCHER"] = ""
        self.assertFalse(self.tr.enabled())

    def test_fit(self):
        rows = [{"id": "i%d" % i, "state": "fail", "tries": [{"tail": "あ" * 5000}] * 2} for i in range(T.MAX_ITEMS)]
        got = T.fit(rows)
        self.assertEqual(len(got), T.MAX_ITEMS)
        self.assertLessEqual(len(json.dumps(got, ensure_ascii=False).encode("utf-8")), T.SEND_MAX)

    # ---------------------------------------------------------------- ユーザーの PC の側
    def test_publish_refuses_bad_bundles_and_withdraws(self):
        out = os.path.join(self.tmp, "試し")
        for kw in ({"change": {"run.py": b"x"}}, {"change": {"more.py": b"x"}}, {"missing": ["使う許しの文"]}, {"tid": "../x"}):
            with self.assertRaises(ValueError):
                P.publish(bundle(os.path.join(self.tmp, "b.zip"), ["a"], **kw), out, self.key, self.pub)
        self.assertFalse(os.path.exists(out))
        self.put(["a"], tid="t-old")
        self.put(["a"])
        self.assertEqual(sorted(os.listdir(out)), ["friend-trial-t-1207.zip", "latest.json"])
        P.withdraw(out)
        self.assertEqual(os.listdir(out), [])

    def test_results_are_kept_without_waking_ai(self):
        self.put(["a", "bad"])
        self.ticks(4)
        folder, app = os.path.join(self.tmp, "受付"), os.path.join(self.tmp, "homeapp")
        os.makedirs(folder)
        os.rename(self.places["outbox"], os.path.join(folder, "診断"))
        names = os.listdir(os.path.join(folder, "診断"))
        self.assertTrue(all(S._diag.NAME_RE.match(n) and not bugs.NAME_RE.match(n) for n in names))
        trials.scan(folder, app)
        self.assertEqual(trials.scan(folder, app), [])
        text = P.results(os.path.join(app, trials.OUT_DIR))
        self.assertIn("試し t-1207  done", text)
        self.assertIn("bad", text)
        with mock.patch("sys.stdout", io.StringIO()) as o:
            self.assertEqual(P.main(["results", "--dir", os.path.join(app, trials.OUT_DIR), "--json"]), 0)
        self.assertEqual(json.loads(o.getvalue())[0]["trial"]["state"], "done")


if __name__ == "__main__":
    unittest.main()
