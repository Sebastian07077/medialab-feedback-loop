"""Instagram API with Instagram Login (graph.instagram.com). No Facebook Page required.

Permissions: instagram_business_basic, instagram_business_manage_insights,
instagram_business_content_publish (publishing only). Standard Access is enough for an
app that only touches accounts we own, so App Review is not required for this use.
Reference: developers.facebook.com/documentation/instagram-platform
"""
import time

import requests

from .config import IG_API_VERSION, IG_BASE

# Reel metrics per Meta's media-insights reference. Some are flagged "in development";
# any metric the API rejects is retried alone and recorded as unavailable, never zero.
REEL_METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
                "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate", "reposts"]
MEDIA_FIELDS = ("id,caption,media_type,media_product_type,permalink,timestamp,"
                "like_count,comments_count,thumbnail_url")


class GraphError(Exception):
    def __init__(self, status, payload):
        self.status, self.payload = status, payload
        err = payload.get("error", {}) if isinstance(payload, dict) else {}
        self.code = err.get("code")
        super().__init__(f"HTTP {status}: {err.get('message', payload)}")

    @property
    def rate_limited(self):
        return self.code in (4, 17, 32, 613) or self.status == 429


class Instagram:
    def __init__(self, token: str, base: str = IG_BASE, version: str = IG_API_VERSION, session=None):
        self.token, self.base, self.version = token, base.rstrip("/"), version
        self.s = session or requests.Session()

    def _req(self, method, path, **params):
        params["access_token"] = self.token
        url = f"{self.base}/{self.version}/{path.lstrip('/')}" if not path.startswith("refresh") \
            else f"{self.base}/{path}"
        for attempt in range(3):
            r = self.s.request(method, url, params=params if method == "GET" else None,
                               data=params if method != "GET" else None, timeout=30)
            try:
                body = r.json()
            except ValueError:
                body = {"error": {"message": r.text[:300]}}
            if r.status_code < 400:
                return body
            e = GraphError(r.status_code, body)
            if r.status_code >= 500 and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise e

    # ---- host detection ----
    # Older apps get "Instagram login" tokens (graph.instagram.com, /me works). Apps created
    # since late 2026 get "Unified login", whose tokens may instead be Facebook-host tokens
    # (graph.facebook.com) where the Instagram account must be addressed by its id.
    ig_user_id = None
    FB_BASE = "https://graph.facebook.com"

    def detect(self):
        """Find the host and Instagram account id this token works with. Returns a log of attempts."""
        log = []
        try:
            if str(getattr(self, "token", "") or "").startswith("EAA"):
                raise GraphError(400, {"error": {"message": "Facebook token (EAA...), skipping Instagram host"}})
            me = self._req("GET", "me", fields="user_id,username")
            self.ig_user_id = str(me.get("user_id") or me.get("id"))
            log.append(f"instagram host ok: {me.get('username')}")
            return log
        except GraphError as e:
            log.append(f"graph.instagram.com /me: {e}")
        self.base = self.FB_BASE
        import os
        candidates = [os.environ["IG_USER_ID"]] if os.environ.get("IG_USER_ID") else []
        for path, fields in (("me/accounts", "instagram_business_account{id,username}"),
                             ("me", "id,name,instagram_business_account{id,username}"),
                             ("me/instagram_accounts", "id,username")):
            try:
                body = self._req("GET", path, fields=fields)
                log.append(f"graph.facebook.com /{path}: ok")
                items = body.get("data", [body])
                for it in items:
                    acct = it.get("instagram_business_account") or (it if "username" in it else None)
                    if acct and acct.get("id"):
                        candidates.append(str(acct["id"]))
            except GraphError as e:
                log.append(f"graph.facebook.com /{path}: {e}")
        if not candidates:
            raise GraphError(400, {"error": {"message": "could not find the Instagram account for this "
                                             "token. Attempts: " + " | ".join(log)}})
        self.ig_user_id = candidates[0]
        log.append(f"using facebook host with instagram id {self.ig_user_id}")
        return log

    def _who(self):
        return "me" if self.base != self.FB_BASE else self.ig_user_id

    # ---- read ----
    def me(self):
        if self.base == self.FB_BASE:
            r = self._req("GET", self.ig_user_id, fields="id,username,followers_count,media_count")
            r["user_id"] = r.get("id")
            return r
        return self._req("GET", "me", fields="user_id,username,followers_count,media_count")

    def list_media(self, limit=50):
        out, data = [], self._req("GET", f"{self._who()}/media", fields=MEDIA_FIELDS, limit=min(limit, 100))
        out.extend(data.get("data", []))
        return out[:limit]

    def media(self, media_id):
        return self._req("GET", media_id, fields=MEDIA_FIELDS)

    def insights(self, media_id, metrics=REEL_METRICS):
        """Returns ({metric: value}, [unavailable metrics])."""
        try:
            vals = self._parse(self._req("GET", f"{media_id}/insights", metric=",".join(metrics)))
            return vals, [m for m in metrics if m not in vals]
        except GraphError as e:
            if e.rate_limited or e.status in (401, 403) or e.code == 190:
                raise
        values, missing = {}, []          # one metric broke the batch: isolate it
        for m in metrics:
            try:
                v = self._parse(self._req("GET", f"{media_id}/insights", metric=m))
                values.update(v)
                if m not in v:
                    missing.append(m)
            except GraphError as e:
                if e.rate_limited or e.code == 190:
                    raise
                import sys
                print(f"insights {media_id} {m}: {e}", file=sys.stderr)   # visible in the Actions log
                missing.append(m)
        return values, missing

    def _parse(self, body):
        vals = {}
        for item in body.get("data", []):
            v = item.get("values", [{}])[0].get("value") if "values" in item else \
                item.get("total_value", {}).get("value")
            if v is not None:
                vals[item["name"]] = v
        return vals

    # ---- token ----
    def refresh_token(self):
        """Long-lived tokens last 60 days; refresh any time after 24 h old."""
        return self._req("GET", "refresh_access_token", grant_type="ig_refresh_token")

    # ---- publishing (only called from an approved publish_queue row) ----
    def create_reel_container(self, user_id, video_url, caption, trial=False):
        p = dict(media_type="REELS", video_url=video_url, caption=caption, share_to_feed="true")
        if trial:   # Trial Reels: shown to non-followers first
            p["trial_params"] = '{"graduation_strategy":"MANUAL"}'
        return self._req("POST", f"{user_id}/media", **p)["id"]

    def container_status(self, container_id):
        return self._req("GET", container_id, fields="status_code,status")

    def publish(self, user_id, container_id):
        return self._req("POST", f"{user_id}/media_publish", creation_id=container_id)["id"]

    def publishing_limit(self, user_id):
        return self._req("GET", f"{user_id}/content_publishing_limit", fields="quota_usage,config")
