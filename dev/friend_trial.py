#!/usr/bin/env python3
"""友人の PC で次のアプリの部品を裏で試す束を、署名して置く・取り下げる・結果を読む(ユーザーの PC。係は src/friendapp/trial.py)。

    py -3.12 dev/friend_trial.py publish <friend-trial-*.zip>   # 署名して <依頼の受付のフォルダ>/試し/ へ(ユーザーの OK の後だけ)
    py -3.12 dev/friend_trial.py withdraw                       # 取り下げる(動いている友人の PC も、次の項目を始める前に打ち切って消す)
    py -3.12 dev/friend_trial.py results                        # 届いた結果(作業データの app/friend-trials/)を一覧に。--json でそのまま

束を作るのは friend-requests の tools/build_friend_trial.py。署名は更新と同じ鍵(dev/signing_key.py)。
--out・--key・--pub・--dir は試し用(一時のフォルダと作り物の鍵)。"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(REPO, "src"), os.path.join(REPO, "dev")]
import _common  # noqa: E402
import friend_diag  # noqa: E402
import signing_key  # noqa: E402
from friendapp import signing, sync, trial  # noqa: E402
from human.friend import trials  # noqa: E402
from ytt import datadir, fsio  # noqa: E402

DAYS = 14   # この日数を過ぎた束は、まだ始めていない PC では動かない
WORK_MB = 1024   # 試しの作業の物(動画・ffmpeg の取り直し)に要る分


def default_out():
    d = friend_diag.default_dir()
    if not d:
        raise ValueError("依頼の受付のフォルダ(ホームの設定 intake.folder)が決まっていません")
    return os.path.join(os.path.dirname(d), trial.TRIALS.strip("/"))


def inspect(path):
    """zip を広げずに確かめる(形・名前・SHA-256)-> (manifest, 広げた大きさ)。だめなら ValueError"""
    with zipfile.ZipFile(path) as z:
        infos = {i.filename: i for i in z.infolist()}
        if len(infos) != len(z.infolist()) or "manifest.json" not in infos:
            raise ValueError("束に manifest.json が無いか、同じ名前が 2 つあります")
        raw = z.read("manifest.json")
        tmp = tempfile.mkdtemp(prefix="friend-trial-")
        try:
            p = os.path.join(tmp, "manifest.json")
            with open(p, "wb") as f:
                f.write(raw)
            m = trial.read_manifest(p, json.loads(raw.decode("utf-8")).get("id"))
        except trial.Broken as e:
            raise ValueError(str(e))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        if not trial.ID_RE.match(str(m["id"])) or set(infos) != set(m["files"]) | {"manifest.json"}:
            raise ValueError("束の中のファイルが manifest.json と違います")
        for rel, sha in m["files"].items():
            h = hashlib.sha256()
            with z.open(infos[rel]) as f:
                for buf in iter(lambda: f.read(1 << 20), b""):
                    h.update(buf)
            if h.hexdigest() != sha:
                raise ValueError("束の中身が manifest.json と違います: %s" % rel)
        if m.get("missing"):
            raise ValueError("まだ配れない束です: " + "・".join(str(x) for x in m["missing"]))
        return m, sum(i.file_size for i in infos.values())


def publish(path, out, key=None, pub=None, days=DAYS, now=None):
    """署名して置く(zip → latest.json)-> 置いた latest.json の中身"""
    m, unpacked = inspect(path)
    name, seed = signing_key.load(key)
    file = "friend-trial-%s.zip" % m["id"]
    size = os.path.getsize(path)
    doc = signing.sign({"v": 1, "kind": trial.KIND, "id": m["id"], "file": file, "size": size, "sha256": fsio.sha256_file(path), "unpacked": unpacked,
                        "need": size + unpacked + WORK_MB * 1024 ** 2, "expires": int((time.time() if now is None else now) + days * 86400)}, seed, name)
    trial.check_latest(doc, signing.load_keys(pub))   # 友人のアプリが通す形か(公開鍵が合わない・大きすぎる)を、置く前に
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, file)
    shutil.copyfile(path, dst + ".part")
    os.replace(dst + ".part", dst)
    fsio.write_json(os.path.join(out, "latest.json"), doc)
    for n in os.listdir(out):
        if trial.FILE_RE.match(n) and n != file:
            os.remove(os.path.join(out, n))
    return doc


def withdraw(out):
    """latest.json → zip の順に消す -> 消した名前"""
    gone = []
    for n in ["latest.json"] + [n for n in (os.listdir(out) if os.path.isdir(out) else []) if trial.FILE_RE.match(n)]:
        p = os.path.join(out, n)
        if os.path.isfile(p):
            os.remove(p)
            gone.append(n)
    return gone


def lines_of(d):
    t = d.get("trial") or {}
    pc = d.get("pc") or {}
    out = ["試し %s  %s  アプリ %s  %s  GPU %s" % (t.get("id"), t.get("state"), (d.get("app") or {}).get("version"), pc.get("windows"), (pc.get("gpu") or {}).get("name"))]
    if t.get("why") or t.get("needMB"):
        out.append("  理由: %s%s" % (t.get("why") or "", " 要る空き %s MB" % t["needMB"] if t.get("needMB") else ""))
    for r in t.get("items") or []:
        for i, a in enumerate(r.get("tries") or []):
            res = a.get("res") or {}
            out.append("  %-12s %-8s %6s 秒  %s" % (r.get("id") if i == 0 else "", a.get("state"), a.get("sec"), json.dumps(res, ensure_ascii=False)))
            if a.get("state") not in ("ok", "skip"):
                out += ["      | " + x for x in str(a.get("error") or a.get("tail") or "").splitlines()[-12:]]
    if t.get("left"):
        out.append("  まだ: " + "・".join(t["left"]))
    return out


def results(folder, as_json=False):
    names = sorted(n for n in (os.listdir(folder) if os.path.isdir(folder) else []) if n.endswith(".json"))
    docs = [d for d in (fsio.read_json_or(os.path.join(folder, n), None, kind=dict) for n in names) if d]
    if as_json:
        return json.dumps(docs, ensure_ascii=False, indent=1)
    return "\n".join(x for d in docs for x in lines_of(d)) or "まだ届いていません(%s)" % folder


def main(argv=None):
    _common.console_utf8()
    ap = argparse.ArgumentParser(prog="dev/friend_trial.py", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("publish")
    p.add_argument("zip")
    p.add_argument("--key")
    p.add_argument("--pub")
    p.add_argument("--out")
    w = sub.add_parser("withdraw")
    w.add_argument("--out")
    r = sub.add_parser("results")
    r.add_argument("--dir")
    r.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "publish":
            d = publish(a.zip, a.out or default_out(), a.key, a.pub)
            print("置きました: %s(%.1f MB・友人の PC で要る空き %.1f MB)" % (d["file"], d["size"] / 1e6, d["need"] / 1e6))
        elif a.cmd == "withdraw":
            print("取り下げました: %s" % ("・".join(withdraw(a.out or default_out())) or "置いた物はありません"))
        else:
            print(results(a.dir or os.path.join(datadir.locate("app", os.path.join(REPO, "src")), trials.OUT_DIR), a.json))
    except (ValueError, OSError, trial.Broken, sync.SyncError, zipfile.BadZipFile) as e:
        print("できませんでした: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
