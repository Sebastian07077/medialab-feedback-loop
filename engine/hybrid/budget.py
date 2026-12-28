"""Spending gate for paid generation. Nothing paid may be sent except through Gate.run().

A budget starts closed. It opens only with a cap and the reference of the owner's own approval.
Money is reserved before a call and settled after it, so parallel jobs cannot pass the cap together.
Every take is written to an append-only ledger, accepted or rejected.
"""
import contextlib
import fcntl
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PRICES = json.load(open(os.path.join(HERE, "prices.json")))
REQUIRED = ("shot", "description", "purpose", "model", "seconds", "max_attempts", "max_spend", "expected_gain", "cheaper_option")


class Refused(Exception):
    """The call was not sent and nothing was spent."""


def quote(model, seconds=None, items=1):
    """Price of one take in dollars, rounded up to the cent."""
    p = PRICES[model]
    if "per_item" in p:
        return math.ceil(round(p["per_item"] * items * 100, 6)) / 100
    if seconds is None or seconds <= 0:
        raise Refused(f"{model}: a length in seconds is needed")
    if seconds > p["max_seconds"]:
        raise Refused(f"{model}: {seconds} s is longer than the model allows ({p['max_seconds']} s)")
    s = max(math.ceil(seconds), p["min_seconds"])
    return math.ceil(round(p["per_second"] * s * (2 if p["billed_input"] else 1) * 100, 6)) / 100


class Gate:
    def __init__(self, ledger):
        self.path = ledger
        os.makedirs(os.path.dirname(os.path.abspath(ledger)), exist_ok=True)

    # ---------- ledger ----------
    @contextlib.contextmanager
    def _locked(self):
        with open(self.path + ".lock", "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            yield

    def rows(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path) as f:
            return [json.loads(line) for line in f if line.strip()]

    def _write(self, row):
        row = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **row}
        with open(self.path, "a") as f:
            f.write(json.dumps(row) + "\n")
            f.flush()
            os.fsync(f.fileno())

    # ---------- approvals ----------
    def approve(self, budget, cap, approval_ref):
        """approval_ref: where the owner said yes (a message or decision card id)."""
        if not approval_ref or cap <= 0:
            raise Refused("a budget needs a positive cap and the reference of the owner's approval")
        with self._locked():
            if any(r["type"] == "approval" and r["budget"] == budget for r in self.rows()):
                raise Refused(f"budget '{budget}' already exists; a larger cap needs a new approval under a new name")
            self._write({"type": "approval", "budget": budget, "cap": round(cap, 2), "approval_ref": approval_ref})

    def plan(self, budget, request):
        """Registers one shot with everything the owner must be able to read before money is spent."""
        missing = [k for k in REQUIRED if request.get(k) in (None, "", 0)]
        if missing:
            raise Refused("missing in the request: " + ", ".join(missing))
        one = quote(request["model"], request["seconds"])
        if one > request["max_spend"]:
            raise Refused(f"one take costs ${one:.2f}, more than this shot may spend")
        with self._locked():
            if self._cap(budget) is None:
                raise Refused(f"budget '{budget}' has no approval")
            if any(r["type"] == "plan" and r["budget"] == budget and r["shot"] == request["shot"] for r in self.rows()):
                raise Refused(f"shot '{request['shot']}' is already planned")
            self._write({"type": "plan", "budget": budget, "per_take": one, **{k: request[k] for k in REQUIRED}})

    def _cap(self, budget):
        return next((r["cap"] for r in self.rows() if r["type"] == "approval" and r["budget"] == budget), None)

    def committed(self, budget, shot=None):
        """Money spent plus money still reserved by running takes."""
        total = {}
        for r in self.rows():
            if r["budget"] != budget or (shot and r.get("shot") != shot):
                continue
            if r["type"] in ("reserve", "settle"):
                total[r["take"]] = r["usd"]
        return round(sum(total.values()), 2)

    # ---------- the only way to spend ----------
    def run(self, budget, shot, send):
        """Reserves the price, calls send(), records the outcome. send() returns the result file.

        A failed call keeps its reservation, because the provider may still have charged for it.
        correct() replaces the estimate once the provider's bill has been read.
        """
        with self._locked():
            cap = self._cap(budget)
            p = next((r for r in self.rows() if r["type"] == "plan" and r["budget"] == budget and r["shot"] == shot), None)
            if cap is None or p is None:
                raise Refused("no approved budget or no plan for this shot")
            takes = [r for r in self.rows() if r["type"] == "reserve" and r["budget"] == budget and r["shot"] == shot]
            if any(r["type"] == "review" and r["budget"] == budget and r["shot"] == shot and r["accepted"] for r in self.rows()):
                raise Refused("this shot already has an accepted take")
            if len(takes) >= p["max_attempts"]:
                raise Refused(f"all {p['max_attempts']} attempts are used")
            one = p["per_take"]
            if round(self.committed(budget, shot) + one, 2) > p["max_spend"]:
                raise Refused("the limit of this shot would be passed")
            if round(self.committed(budget) + one, 2) > cap:
                raise Refused(f"the approved cap of ${cap:.2f} would be passed")
            take = f"{shot}#{len(takes) + 1}"
            self._write({"type": "reserve", "budget": budget, "shot": shot, "take": take, "model": p["model"], "usd": one})
        try:
            result = send()
        except Exception as e:
            self._write({"type": "settle", "budget": budget, "shot": shot, "take": take, "usd": one, "status": "failed", "note": str(e)[:300]})
            raise
        self._write({"type": "settle", "budget": budget, "shot": shot, "take": take, "usd": one, "status": "done", "file": str(result)})
        return take, result

    def correct(self, budget, take, usd, note):
        """Replaces an estimate with the amount on the provider's bill."""
        with self._locked():
            r = next((r for r in self.rows() if r["type"] == "reserve" and r["budget"] == budget and r["take"] == take), None)
            if r is None or usd < 0 or not note:
                raise Refused("unknown take, negative amount or no note")
            self._write({"type": "settle", "budget": budget, "shot": r["shot"], "take": take, "usd": round(usd, 2), "status": "billed", "note": note})

    def review(self, budget, take, accepted, reason, usable_seconds=0.0):
        if not reason:
            raise Refused("a review needs a reason, also for accepted takes")
        with self._locked():
            r = next((r for r in self.rows() if r["type"] == "reserve" and r["budget"] == budget and r["take"] == take), None)
            if r is None:
                raise Refused("unknown take")
            self._write({"type": "review", "budget": budget, "shot": r["shot"], "take": take, "accepted": bool(accepted), "reason": reason, "usable_seconds": float(usable_seconds) if accepted else 0.0})

    def summary(self, budget):
        rows = [r for r in self.rows() if r["budget"] == budget]
        last = {r["take"]: r for r in rows if r["type"] == "review"}
        takes = {r["take"] for r in rows if r["type"] == "reserve"}
        good = [r for r in last.values() if r["accepted"]]
        seconds = sum(r["usable_seconds"] for r in good)
        spent, cap = self.committed(budget), self._cap(budget) or 0
        return {"cap": cap, "committed": spent, "left": round(cap - spent, 2), "takes": len(takes), "accepted": len(good), "rejected": len(last) - len(good),
                "unreviewed": len(takes) - len(last), "usable_seconds": seconds, "usd_per_usable_second": round(spent / seconds, 2) if seconds else None}
