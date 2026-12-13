"""Fake graph.instagram.com at the HTTP layer, so simulations exercise the real client code.
Not a model of real performance: it only produces plausible shapes to test the plumbing."""
import json
import math
import random
from datetime import timedelta

from .config import now

UNSUPPORTED = {"ig_reels_video_view_total_time"}   # simulate a metric Meta rejects


class _Resp:
    def __init__(self, code, body):
        self.status_code, self._b, self.text = code, body, json.dumps(body)

    def json(self):
        return self._b


class FakeSession:
    def __init__(self, posts, seed=7):
        """posts: list of dicts {id, caption, published_at, quality, duration_s}"""
        self.posts, self.rng, self.containers = posts, random.Random(seed), {}
        self.followers = 1000

    def _visible(self):
        return [p for p in self.posts if p["published_at"] <= now()]

    def request(self, method, url, params=None, data=None, timeout=None):
        q = params or data or {}
        path = url.split("graph.instagram.com/")[-1].split("/", 1)[-1] if "/v" in url else url.rsplit("/", 1)[-1]
        if path == "me":
            vis = self._visible()
            return _Resp(200, {"user_id": "1789", "username": "fake_town",
                               "followers_count": self.followers + sum(int(self._curve(p)[0] * 0.004) for p in vis),
                               "media_count": len(vis)})
        if path == "me/media":
            return _Resp(200, {"data": [{"id": p["id"], "caption": p["caption"], "media_type": "VIDEO",
                                         "media_product_type": "REELS", "permalink": f"https://instagram.com/reel/{p['id']}",
                                         "timestamp": p["published_at"].strftime("%Y-%m-%dT%H:%M:%S+0000")}
                                        for p in sorted(self._visible(), key=lambda p: p["published_at"], reverse=True)]})
        if path.endswith("/insights"):
            p = next(p for p in self.posts if p["id"] == path.split("/")[0])
            metrics = q["metric"].split(",")
            if UNSUPPORTED & set(metrics):
                return _Resp(400, {"error": {"message": "(#100) metric[0] must be one of ...", "code": 100}})
            views, reach = self._curve(p)
            q_ = p["quality"]
            vals = {"views": views, "reach": reach, "likes": int(reach * 0.04 * q_),
                    "comments": int(reach * 0.003 * q_), "shares": int(reach * 0.006 * q_ ** 1.5),
                    "saved": int(reach * 0.004 * q_), "reposts": int(reach * 0.001 * q_),
                    "ig_reels_avg_watch_time": int(1000 * p["duration_s"] * min(0.9, 0.3 * q_)),
                    "reels_skip_rate": round(max(10, 70 - 15 * q_), 1)}
            vals["total_interactions"] = vals["likes"] + vals["comments"] + vals["shares"] + vals["saved"]
            if (now() - p["published_at"]) < timedelta(hours=2):
                vals.pop("reels_skip_rate")          # e.g. not yet available early on
            return _Resp(200, {"data": [{"name": m, "period": "lifetime", "values": [{"value": vals[m]}]}
                                        for m in metrics if m in vals]})
        if path == "refresh_access_token":
            return _Resp(200, {"access_token": "IGAA-refreshed", "token_type": "bearer", "expires_in": 5184000})
        if path.endswith("/media") and method == "POST":
            cid = f"c{len(self.containers) + 1}"
            self.containers[cid] = q
            return _Resp(200, {"id": cid})
        if path in self.containers:
            return _Resp(200, {"status_code": "FINISHED", "id": path})
        if path.endswith("/media_publish"):
            c = self.containers[q["creation_id"]]
            mid = f"9{len(self.posts) + 100}"
            self.posts.append({"id": mid, "caption": c["caption"], "published_at": now(), "quality": 1.0, "duration_s": 65})
            return _Resp(200, {"id": mid})
        return _Resp(404, {"error": {"message": f"unknown path {path}", "code": 803}})

    def _curve(self, p):
        age_h = max(0.0, (now() - p["published_at"]).total_seconds() / 3600)
        total = 800 * p["quality"] ** 2.2
        views = int(total * (1 - math.exp(-age_h / 30)) + age_h * 0.5)
        return views, int(views * 0.78)
