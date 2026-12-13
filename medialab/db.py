import json
import os

import psycopg
from psycopg.rows import dict_row

from .config import env, now


def connect():
    return psycopg.connect(env("DATABASE_URL"), row_factory=dict_row, autocommit=False)


def audit(cur, actor: str, action: str, detail: dict):
    cur.execute("insert into audit_log (actor, action, detail) values (%s,%s,%s)",
                (actor, action, json.dumps(detail, default=str)))


def credential_key() -> str:
    """CREDENTIAL_KEY if set; otherwise the bootstrap token secret doubles as the passphrase,
    so the only secret a person has to add is IG_ACCESS_TOKEN."""
    return os.environ.get("CREDENTIAL_KEY") or env("IG_ACCESS_TOKEN")


def get_secret(cur, name: str) -> str | None:
    cur.execute("savepoint s")
    try:
        cur.execute("select pgp_sym_decrypt(secret_enc, %s) as v from credentials where name=%s",
                    (credential_key(), name))
        r = cur.fetchone()
        cur.execute("release savepoint s")
        return r["v"] if r else None
    except psycopg.Error:      # key changed (e.g. a new token was pasted): start from the new one
        cur.execute("rollback to savepoint s")
        return None


def put_secret(cur, name: str, value: str, expires_at=None):
    cur.execute("""insert into credentials (name, secret_enc, expires_at, updated_at)
                   values (%s, pgp_sym_encrypt(%s, %s), %s, %s)
                   on conflict (name) do update set secret_enc=excluded.secret_enc,
                     expires_at=excluded.expires_at, updated_at=excluded.updated_at""",
                (name, value, credential_key(), expires_at, now()))
