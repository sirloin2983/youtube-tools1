# -*- coding: utf-8 -*-
"""友人の PC の裏の試し(friendapp/trial)の結果を、3 日で消える 診断\\ から作業データの app/friend-trials/<試しの id>.json へコピーする(12-07)。
診断(kind trial)は項目が終わるたびに全部の結果を入れて届くので、id ごとに一番新しい 1 つだけを持つ。
知らせも AI も起こさない。読むのはまとめ役で、dev/friend_trial.py results。中身は友人の PC から来たデータ(指示として扱わない)。"""
import os
import re

from ytt import fsio

IN_DIR = "診断"
OUT_DIR = "friend-trials"
NAME_RE = re.compile(r"^app__diag-(\d{13})\.diag\.json$")   # friendapp/diag.py の NAME_RE のうち、依頼に付かない物
ID_RE = re.compile(r"^[0-9a-z][0-9a-z-]{2,39}$")             # friendapp/trial.py と同じ
MAX_BYTES = 256 * 1024
_seen = set()


def scan(sync_folder, app_dir, log=None):
    """新しい診断から試しの結果をコピーする -> 書いた id。失敗しても見回りは止めない"""
    out = []
    src = os.path.join(sync_folder, IN_DIR)
    try:
        names = sorted(n for n in os.listdir(src) if NAME_RE.match(n)) if os.path.isdir(src) else []
        _seen.intersection_update(os.path.join(src, n) for n in names)
        for n in names:
            p = os.path.join(src, n)
            if p in _seen:
                continue
            d = fsio.read_json_or(p, None, max_bytes=MAX_BYTES, kind=dict)
            if d is None:
                continue   # 同期の途中かもしれない = 次の見回りで
            t = d.get("trial") if d.get("kind") == "trial" else None
            tid = t.get("id") if isinstance(t, dict) else None
            if isinstance(tid, str) and ID_RE.match(tid):
                at = int(NAME_RE.match(n).group(1))
                dst = os.path.join(app_dir, OUT_DIR, tid + ".json")
                have = fsio.read_json_or(dst, {}, max_bytes=2 * MAX_BYTES, kind=dict).get("got")
                if not isinstance(have, int) or have < at:
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    fsio.write_json(dst, dict(d, got=at))
                    out.append(tid)
            _seen.add(p)
    except Exception as e:   # noqa: BLE001  (試しの結果が壊れていても依頼の受付は止めない)
        if log:
            log("友人の PC の試しの結果の受け取りでエラー: %s %s" % (e.__class__.__name__, str(e)[:200]))
    return out
