# -*- coding: utf-8 -*-
"""裏で試す係(12-07 ユーザーの決め): 次のアプリの部品を、友人の操作なしで、今のアプリが開いている間に 1 つずつ試し、結果だけを診断(kind trial)で送る。

- 束: Dropbox の /試し/latest.json {v, kind, id, file, size, sha256, unpacked, need, expires, sig} と friend-trial-<id>.zip。置くのは dev/friend_trial.py。
  別の PC で動くコードなので、署名が合う物だけを取る(signing.check が "ok"。署名の無い更新を通す signing.accept は使わない)
- 置き場: <home>/trial/ だけ(終わったら消す)。記録 <friend>/trial.json。今のアプリの記録・設定・モデル・道具には書かない
- 中: 束の manifest.json {schema, id, run, items: [{id, sec}], files: {相対パス: sha256}} の項目を、束の python\\python.exe で 1 つずつ。
  ウィンドウなし・アイドルの優先度・Job Object の中(閉じると孫まで終わる)。環境変数は最小(合言葉・鍵・cookie の場所を渡さない)
- 譲る: yielding()(server.trial_wait)が真の間は始めない。途中で真になったらすぐ止め、その回は数えずに後で最初から
- 終わり: 失敗・時間切れは TRIES 回、電源を切られた回は CUTS 回で次へ。見つけてから KEEP_DAYS 日・期限切れ・取り下げで打ち切り
- この係の例外は全部ここで止める。画面・busy・スリープ・更新には何も足さない
"""
import json
import os
import re
import shutil
import subprocess
import threading
import time
import zipfile

from ytt import fsio, tools as _tools

from . import dropbox as _dropbox, inbox as _inbox, places as _places, signing as _signing, sync as _sync

TRIALS = "/試し"
KIND = "friend-trial"
DIR_NAME = "trial"
STATE_NAME = "trial.json"
ID_RE = re.compile(r"^[0-9a-z][0-9a-z-]{2,39}$")
FILE_RE = re.compile(r"^friend-trial-[0-9a-z-]{3,40}\.zip$")
ITEM_RE = re.compile(r"^[0-9a-z][0-9a-z_-]{0,39}$")
MAX_BYTES = 4 * 1024 ** 3
MAX_FILES = 20000
MAX_ITEMS = 40
SEC_MAX = 3600
TICK = 10                 # 見回りの間
POLL = 1.0                # 動かしている間、譲るかを見る間
SLEEP_GAP = 30            # 見る間がこれより空いた = PC がスリープしていた(時間の上限に数えず、やり直す)
QUIET = 60                # 何もしていない時がこの秒続いてから始める(起動の直後・項目の間)
LOOK_EVERY = 1800         # 束が無い時に latest.json を見る間
RETRY_NET = 600           # 通信の失敗の後
RETRY_SPACE = 3600        # 空き不足の後
TRIES, CUTS, BAD_MAX = 2, 3, 2
KEEP_SEC = _inbox.KEEP_DAYS * _inbox.DAY
DONE_MAX = 30             # 済んだ id を覚える数
RESULT_MAX = 64 * 1024
SEND_MAX = 90 * 1024      # 診断 1 つの上限(diag.MAX_BYTES)より小さく
PASS_ENV = ("SystemRoot", "SystemDrive", "windir", "ComSpec", "PATHEXT", "OS", "ProgramData", "ALLUSERSPROFILE", "ProgramFiles", "ProgramFiles(x86)",
            "ProgramW6432", "CommonProgramFiles", "CommonProgramFiles(x86)", "CommonProgramW6432", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE",
            "PROCESSOR_IDENTIFIER", "PROCESSOR_LEVEL", "PROCESSOR_REVISION")
_DIRS = re.compile(r"(?i)(?<![0-9a-z])[a-z]:[\\/]+(?:[^\\/:*?\"<>|\r\n]+[\\/]+)*")


class Yield(Exception):
    """友人の処理などが始まった・閉じる = 止めて後でやり直す"""


class Broken(Exception):
    """束の形か中身が違う"""


def check_latest(d, keys=None):
    """latest.json -> 使う欄の dict。署名が無い・合わない・形が違えば Broken"""
    how = _signing.check(d, keys) if isinstance(d, dict) else "bad"
    if how != "ok":
        raise Broken("試しの束の署名が合いません(%s)" % how)
    num = {k: d.get(k) for k in ("size", "unpacked", "need", "expires")}
    if (d.get("kind") != KIND or d.get("v") != 1 or not ID_RE.match(str(d.get("id"))) or not FILE_RE.match(str(d.get("file")))
            or not _sync.SHA_RE.match(str(d.get("sha256"))) or any(isinstance(v, bool) or not isinstance(v, int) or v <= 0 for v in num.values())
            or max(num["size"], num["unpacked"], num["need"]) > MAX_BYTES):
        raise Broken("試しの束の latest.json の形が違います")
    return dict(num, id=d["id"], file=d["file"], sha256=d["sha256"])


def read_manifest(path, tid):
    """束の manifest.json -> dict。形が違えば Broken"""
    d = fsio.read_json_or(path, None, kind=dict)
    items = d.get("items") if d else None
    files = d.get("files") if d else None
    ok = (d and d.get("schema") == 1 and d.get("id") == tid and isinstance(files, dict) and isinstance(items, list) and 0 < len(items) <= MAX_ITEMS
          and all(isinstance(i, dict) and ITEM_RE.match(str(i.get("id"))) and isinstance(i.get("sec"), int) and 0 < i["sec"] <= SEC_MAX for i in items)
          and len({i["id"] for i in items}) == len(items) and d.get("run") in files and "python/python.exe" in files
          and all(_sync.safe_rel(k) and _sync.SHA_RE.match(str(v)) for k, v in files.items()))
    if not ok:
        raise Broken("試しの束の manifest.json の形が違います")
    return d


def child_env(env, user_dir):
    """試しのプロセスの環境変数(Windows が要る物だけ。個人のフォルダは作業のフォルダの中へ)"""
    low = {k.lower(): v for k, v in env.items()}
    out = {k: low[k.lower()] for k in PASS_ENV if low.get(k.lower())}
    root = out.get("SystemRoot") or r"C:\Windows"
    out["PATH"] = os.pathsep.join([os.path.join(root, "System32"), root, os.path.join(root, "System32", "WindowsPowerShell", "v1.0")])
    for k, sub in (("TEMP", "Temp"), ("TMP", "Temp"), ("LOCALAPPDATA", "Local"), ("APPDATA", "Roaming"), ("USERPROFILE", "")):
        d = os.path.join(user_dir, sub) if sub else user_dir
        os.makedirs(d, exist_ok=True)
        out[k] = d
    out.update(PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return out


def clip(obj, n):
    """文を後ろから n 字にした写し(エラーは終わりの方に大事な事がある)"""
    if isinstance(obj, str):
        return obj if len(obj) <= n else "…" + obj[-n:]
    if isinstance(obj, dict):
        return {str(k)[:60]: clip(v, n) for k, v in obj.items()}
    if isinstance(obj, list):
        return [clip(v, n) for v in obj]
    return obj


def fit(rows, cap=SEND_MAX):
    """送る結果を cap バイトに収める(項目は落とさず、長い文から短くする)"""
    for n in (1500, 600, 200, 60, 10):
        got = clip(rows, n)
        if len(json.dumps(got, ensure_ascii=False).encode("utf-8")) <= cap:
            return got
    return [{k: r.get(k) for k in ("id", "state")} for r in rows]


def _resume(proc):
    import ctypes
    from ctypes import wintypes
    nt = ctypes.WinDLL("ntdll")
    nt.NtResumeProcess.argtypes = (wintypes.HANDLE,)
    return nt.NtResumeProcess(int(proc._handle)) == 0


def start(cmd, env, cwd, out):
    """止めた形で起こし、ジョブに入れてから動かす(入れる前に孫を作らせない)-> (Popen, ジョブ)。入れられなければ動かさずに OSError"""
    job = _tools.KillJob()
    proc = None
    try:
        proc = subprocess.Popen(cmd, env=env, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                creationflags=_tools.no_window_flags(priority="idle") | 0x4)   # CREATE_SUSPENDED
        if not job.add(proc) or not _resume(proc):
            raise OSError("試しのプロセスをジョブに入れられません")
        return proc, job
    except BaseException:
        if proc is not None:
            proc.kill()
            proc.wait()
        job.close()
        raise


class Trial:
    """裏で試す係(アプリに 1 つ)。糸を起こすのは main だけ(テストは tick を直に呼ぶ)"""

    def __init__(self, places, yielding, sync, diag, clock=time.time, log=None, env=None, keys=None, disk_min=None, launch=start, poll=POLL, quiet=QUIET):
        self.places, self.yielding, self.sync, self.diag = places, yielding, sync, diag
        self.clock, self.log = clock, log or (lambda msg: None)
        self.env = os.environ if env is None else env
        self.keys, self.disk_min, self.launch, self.poll, self.quiet = keys, disk_min, launch, poll, quiet
        self.state_path = os.path.join(places["friend"], STATE_NAME)
        self.root = os.path.join(places.get("home") or "", DIR_NAME)
        self.stopping = threading.Event()
        self._thread = self._job = self._free_since = None
        self._job_lock = threading.Lock()
        self._next = 0.0
        self._checked = None       # このプロセスで中身を確かめた id
        self._seen_at, self._seen = 0.0, True
        self.state = None

    # ------------------------------------------------------------ 糸
    def enabled(self):
        return (os.name == "nt" and bool(self.places.get("home")) and (self.env.get(_sync.LAUNCHER_ENV) or "").strip() == "1"
                and not _places.is_maker_data(self.places["data"]))

    def start(self):
        if self.enabled():
            self._thread = threading.Thread(target=self._loop, name="friend-trial", daemon=True)
            self._thread.start()

    def _loop(self):
        while not self.stopping.wait(TICK):
            self.tick()

    def stop(self, wait=3):
        """閉じる・入れ替える: 動いている試しを孫まで終わらせる"""
        self.stopping.set()
        self._kill()
        t = self._thread
        if t is not None and t is not threading.current_thread():
            t.join(wait)

    def _kill(self):
        with self._job_lock:
            job, self._job = self._job, None
        if job is not None:
            job.close()

    def _must_yield(self):
        if self.stopping.is_set():
            return True
        now = time.monotonic()
        if now - self._seen_at >= min(self.poll, 1.0):
            try:
                self._seen = bool(self.yielding())
            except Exception as e:   # noqa: BLE001  (見られない = 譲る)
                self.log("試し: 今の様子を見られません(%s)" % e.__class__.__name__)
                self._seen = True
            self._seen_at = time.monotonic()
        return self._seen

    def _check_yield(self):
        if self._must_yield():
            raise Yield()

    # ------------------------------------------------------------ 見回りの 1 回
    def tick(self):
        """1 回に 1 つ(探す・取る・1 項目・片付け)。例外は出さない"""
        try:
            if not self.enabled():
                return
            if self._must_yield():
                self._free_since = None
                return
            now = self.clock()
            if self._free_since is None:
                self._free_since = now
            if now - self._free_since < self.quiet or now < self._next:
                return
            self._step(now)
        except (Yield, _dropbox.Cancelled):
            self._free_since = None
        except Exception as e:   # noqa: BLE001  (試しで今のアプリを止めない)
            self._next = self.clock() + RETRY_NET
            self.log("試しの係で失敗しました: %s %s" % (e.__class__.__name__, str(e)[:200]))

    def _load(self):
        st = fsio.read_json_or(self.state_path, {}, kind=dict)
        cur = st.get("cur") if isinstance(st.get("cur"), dict) else None
        if cur is not None and not {"id", "at", "latest", "items", "cuts", "results", "running", "bad"} <= set(cur):
            cur = None   # 記録の形が違う(手で直した など)= 初めから
        self.state = {"v": 1, "done": [x for x in st.get("done") or [] if isinstance(x, str)], "cur": cur}
        name = cur and cur.get("running")
        if name:   # 動かしている途中でアプリか PC が落ちた
            cur["running"] = None
            cuts = cur["cuts"][name] = cur["cuts"].get(name, 0) + 1
            if cuts >= CUTS:
                self._record(name, {"state": "cut"}, final=True)
            self._save()

    def _save(self):
        fsio.write_json(self.state_path, self.state, indent=None)

    def _step(self, now):
        if self.state is None:
            self._load()
        cur = self.state["cur"]
        if cur is None and not self._clean():
            self._next = now + RETRY_NET
            return
        if cur is not None and now >= min(cur["at"] + KEEP_SEC, cur["latest"]["expires"]):
            return self._finish("expired")
        cfg = self.sync.config()
        io = self.sync.client_factory(cfg, self._must_yield) if cfg is not None else None
        if io is None:
            self._next = now + LOOK_EVERY
            return
        try:
            new = self._look(io)
            if cur is None:
                if new is None or new["id"] in self.state["done"] or now >= new["expires"]:
                    self._next = now + LOOK_EVERY
                    return
                cur = self.state["cur"] = {"id": new["id"], "at": now, "latest": new, "items": None, "cuts": {}, "results": {}, "running": None, "bad": 0}
                self._save()
            elif new is None or new != cur["latest"]:
                return self._finish("withdrawn")
        except _dropbox.DropboxError as e:
            self.log("試しの束を見られませんでした: %s" % str(e)[:160])
            if cur is None or not cur["items"]:
                self._next = now + RETRY_NET
                return
        try:
            m = self._prepare(io, cur)
        except _dropbox.DropboxError as e:
            self.log("試しの束を取れませんでした: %s" % str(e)[:160])
            self._next = now + RETRY_NET
            return
        except (Broken, ValueError, zipfile.BadZipFile) as e:
            self._clean()
            cur["bad"] += 1
            cur["why"] = str(e)[:300]
            self._save()
            self._next = now + RETRY_NET
            return self._finish("broken") if cur["bad"] >= BAD_MAX else None
        if m is None:
            return
        left = [i for i in m["items"] if not (cur["results"].get(i["id"]) or {}).get("state")]
        if left:
            self._run(cur, m, left[0])
            self._free_since = None   # 項目の間を空ける
            left = [i for i in left if not (cur["results"].get(i["id"]) or {}).get("state")]
            if left:
                return
        self._finish("done")

    # ------------------------------------------------------------ 取る・広げる
    def _look(self, io):
        """Dropbox の今の束(無い・取り下げた = None)。読めない・署名が合わない物は、無いのと同じに扱って動かさない"""
        got = io.read_small(TRIALS + "/latest.json", _sync.SMALL_CAP)
        if got is None:
            return None
        try:
            return check_latest(_sync._json_bytes(got[0]) if not got[1] else None, self.keys)
        except Broken as e:
            self.log(str(e))
            return None

    def _space_ok(self, cur):
        need = cur["latest"]["need"] + int((self.disk_min() if self.disk_min else 0) * 1024 ** 3)
        if _sync.free_ok(self.root, need):
            return True
        self._next = self.clock() + RETRY_SPACE
        if not cur.get("nospace"):
            cur["nospace"] = True
            self._save()
            self._send("nospace", needMB=need // 1024 ** 2)
        return False

    def _prepare(self, io, cur):
        """束を使える形にする -> manifest か None(空きが無い)"""
        lt, d = cur["latest"], os.path.join(self.root, cur["id"])
        mp = os.path.join(d, "manifest.json")
        if cur["items"] and self._checked == cur["id"]:
            return read_manifest(mp, cur["id"])
        if cur["items"] and os.path.isfile(mp):
            try:
                return self._verify(cur, d, mp)
            except (Broken, OSError) as e:
                self.log("試しの束が欠けているので取り直します(%s)" % str(e)[:120])
                cur["items"] = None
        zp = os.path.join(self.root, lt["file"])
        if not (os.path.isfile(zp) and os.path.getsize(zp) == lt["size"]):
            if not self._clean():
                raise OSError("前の試しの物が残っています")
            if not self._space_ok(cur):
                return None
            os.makedirs(self.root, exist_ok=True)
            if not io.download("%s/%s" % (TRIALS, lt["file"]), zp):
                raise _dropbox.DropboxError("束の zip がまだありません", 409)
        self._check_yield()
        if os.path.getsize(zp) != lt["size"] or fsio.sha256_file(zp) != lt["sha256"]:
            raise Broken("取った束の大きさか SHA-256 が違います")
        self._extract(zp, d, lt)
        cur["manifest"] = fsio.sha256_file(mp)
        m = self._verify(cur, d, mp)
        fsio.unlink_quiet(zp)
        cur["items"] = [i["id"] for i in m["items"]]
        self._save()
        return m

    def _extract(self, zp, d, lt):
        if not self._rm(d):
            raise OSError("前の試しの物が残っています")
        with zipfile.ZipFile(zp) as z:
            infos = z.infolist()
            if len(infos) > MAX_FILES or sum(i.file_size for i in infos) > lt["unpacked"]:
                raise Broken("束の中身が多すぎます")
            for i in infos:
                self._check_yield()
                path = _sync.safe_join(d, i.filename)
                try:
                    _sync._copy_member(z, i, path)
                except FileExistsError:
                    raise Broken("束に同じ名前が 2 つあります")

    def _verify(self, cur, d, mp):
        if fsio.sha256_file(mp) != cur.get("manifest"):
            raise Broken("manifest.json が違います")
        m = read_manifest(mp, cur["id"])
        for rel, sha in m["files"].items():
            self._check_yield()
            p = fsio.long_path(_sync.safe_join(d, rel))
            if not os.path.isfile(p) or fsio.sha256_file(p) != sha:
                raise Broken("束の中身が違います: %s" % rel[:120])
        self._checked = cur["id"]
        return m

    # ------------------------------------------------------------ 1 項目
    def _run(self, cur, m, item):
        d = os.path.join(self.root, cur["id"])
        work = os.path.join(self.root, "work")
        if not self._rm(work):
            raise OSError("前の試しの作業の物が残っています")
        os.makedirs(work)
        res, logp = os.path.join(self.root, "result.json"), os.path.join(self.root, "run.log")
        fsio.unlink_quiet(res)
        cmd = [os.path.join(d, "python", "python.exe"), "-B", _sync.safe_join(d, m["run"]), "--item", item["id"], "--work", work,
               "--app", self.places["home"], "--out", res]
        self._check_yield()
        cur["running"] = item["id"]
        self._save()
        self.log("試し %s: %s を始めます" % (cur["id"], item["id"]))
        t0 = time.monotonic()
        try:
            with open(logp, "wb") as out:
                proc, job = self.launch(cmd, child_env(self.env, os.path.join(self.root, "work", "user")), work, out)
                with self._job_lock:
                    self._job = job
                state = self._watch(proc, item["sec"], t0)
                code = proc.returncode
            got = self._result(res, logp, state, code, round(time.monotonic() - t0, 1))
        except OSError as e:   # Python を起こせない(ウイルス対策が止めた など)
            got = {"state": "crash", "error": "%s: %s" % (e.__class__.__name__, e)}
        except Yield:
            cur["running"] = None
            self._save()
            self.log("試し %s: %s を止めて譲ります" % (cur["id"], item["id"]))
            raise
        finally:
            self._kill()
            self._rm(work)
        cur["running"] = None
        self._record(item["id"], got)
        self._save()
        self.log("試し %s: %s は %s(%s 秒)" % (cur["id"], item["id"], got["state"], got.get("sec")))
        if cur["results"][item["id"]].get("state") and len([1 for r in cur["results"].values() if r.get("state")]) < len(m["items"]):
            self._send("running")

    def _watch(self, proc, limit, t0):
        """終わるまで見る -> "end" か "timeout"。譲る時は止めて Yield"""
        try:
            last = time.monotonic()
            while True:
                try:
                    proc.wait(self.poll)
                    if self.stopping.is_set():   # 閉じる時にジョブごと終わらせた物を、落ちたと数えない
                        raise Yield()
                    return "end"
                except subprocess.TimeoutExpired:
                    pass
                now = time.monotonic()
                if now - last > self.poll + SLEEP_GAP or self._must_yield():
                    raise Yield()
                last = now
                if now - t0 > limit:
                    return "timeout"
        finally:
            self._kill()
            proc.wait(30)

    def _result(self, res, logp, state, code, sec):
        doc = fsio.read_json_or(res, None, max_bytes=RESULT_MAX, kind=dict)
        out = {"state": "timeout" if state == "timeout" else "crash", "sec": sec, "code": code}
        if state == "end" and doc is not None and doc.get("state") in ("ok", "fail", "skip"):
            out["state"] = doc["state"]
        if doc is not None:
            out["res"] = {k: v for k, v in doc.items() if k != "state"}
        if out["state"] in ("crash", "timeout", "fail"):
            out["tail"] = fsio.read_tail(logp, 4096) or ""
        return out

    def _record(self, name, got, final=False):
        """1 回分を足す。成功・飛ばし・TRIES 回目の失敗で、その項目を終わりにする(state を入れる)"""
        r = self.state["cur"]["results"].setdefault(name, {"id": name, "tries": []})
        r["tries"].append(clip(got, 1500))
        if final or got["state"] in ("ok", "skip") or len(r["tries"]) >= TRIES:
            r["state"] = got["state"]
            r["tries"] = r["tries"][-TRIES:]

    # ------------------------------------------------------------ 送る・終わる
    def _mask(self, obj):
        if isinstance(obj, str):
            return _DIRS.sub("<dir>/", self.diag.mask(obj))
        if isinstance(obj, dict):
            return {self._mask(str(k)): self._mask(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self._mask(v) for v in obj]
        return obj

    def _send(self, state, **more):
        cur = self.state["cur"]
        rows = list(cur["results"].values())
        names = [i for i in cur["items"] or [] if not (cur["results"].get(i) or {}).get("state")]
        ok = sum(1 for r in rows if r.get("state") == "ok")
        doc = dict({"id": cur["id"], "state": state, "startedAt": int(cur["at"] * 1000), "why": cur.get("why") or "", "left": names, "cuts": cur["cuts"],
                    "items": fit(self._mask(rows))}, **more)
        self.diag.write("trial", summary="裏の試し %s: %s(成功 %d・終わった %d・残り %d)" % (cur["id"], state, ok, sum(1 for r in rows if r.get("state")), len(names)),
                        code="trial", trial=self._mask(doc))
        self.sync.kick()

    def _finish(self, state):
        """結果を送りの箱へ書いてから、済みにして消す(結果は箱が持つので、上がるまで束を残さない)"""
        cur = self.state["cur"]
        self._send(state)
        self.state["done"] = (self.state["done"] + [cur["id"]])[-DONE_MAX:]
        self.state["cur"] = None
        self._save()
        self._checked = None
        self._clean()
        self.log("試し %s を終わりました(%s)" % (cur["id"], state))

    def _rm(self, path):
        if os.path.lexists(path):
            shutil.rmtree(fsio.long_path(path), ignore_errors=True)
        return not os.path.lexists(path)

    def _clean(self):
        return self._rm(self.root)
