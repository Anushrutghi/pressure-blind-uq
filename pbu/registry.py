"""Append-only experiment registry (specs/registry_spec.md, S6)."""
import json, uuid, hashlib, subprocess, platform, datetime
from . import ROOT

REGISTRY = ROOT / "registry" / "runs.jsonl"


def _git():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "--", ".", ":!registry"], cwd=ROOT,
                                    capture_output=True, text=True).stdout.strip())
        return h or None, dirty
    except Exception:
        return None, None


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def log(event, **fields):
    commit, dirty = _git()
    rec = {
        "run_id": str(uuid.uuid4()),
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "event": event, "git_commit": commit, "git_dirty": dirty,
        "hardware": {"machine": platform.machine(), "processor": platform.processor()},
        **fields,
    }
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    with open(REGISTRY, "a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
    return rec


def events(name=None):
    if not REGISTRY.exists():
        return []
    out = [json.loads(l) for l in REGISTRY.read_text().splitlines() if l.strip()]
    return [e for e in out if name is None or e["event"] == name]
