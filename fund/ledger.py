"""Append-only, hash-chained event log.

Every record of the system (sources, theses, predictions, orders, fills, NAV...)
is one JSON line. Each line carries the hash of the previous one, so editing or
deleting history breaks the chain and `ar verify` fails. History is never
rewritten: corrections are new events that reference the old ones.
"""
import datetime as dt
import hashlib
import json
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")  # all dates are US market dates

ID_PREFIX = {
    "source": "E", "signal": "S", "thesis": "T", "review": "R",
    "prediction": "P", "checkin": "C", "lesson": "L", "order": "O",
    "decision": "D", "note": "N", "triage": "G",
}


def now_et() -> dt.datetime:
    return dt.datetime.now(ET)


def today() -> str:
    return now_et().date().isoformat()


def _digest(prev: str, core: dict) -> str:
    payload = prev + json.dumps(core, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class Ledger:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.events = []
        if self.path.exists():
            with self.path.open(encoding="utf-8") as f:
                self.events = [json.loads(line) for line in f if line.strip()]

    # -- reading ----------------------------------------------------------
    def of(self, *types):
        return [e for e in self.events if e["type"] in types]

    def next_id(self, etype: str) -> str:
        n = sum(1 for e in self.events if e["type"] == etype) + 1
        return f"{ID_PREFIX[etype]}-{n:04d}"

    # -- writing ----------------------------------------------------------
    def append(self, etype: str, body: dict, date: str | None = None) -> dict:
        core = {
            "seq": len(self.events) + 1,
            "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "date": date or today(),
            "type": etype,
            "id": self.next_id(etype) if etype in ID_PREFIX else None,
            "body": body,
        }
        prev = self.events[-1]["hash"] if self.events else ""
        event = dict(core, prev=prev, hash=_digest(prev, core))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
        self.events.append(event)
        return event

    # -- integrity --------------------------------------------------------
    def verify(self) -> list[str]:
        errors, prev = [], ""
        for i, e in enumerate(self.events, 1):
            core = {k: e.get(k) for k in ("seq", "ts", "date", "type", "id", "body")}
            if e.get("seq") != i:
                errors.append(f"line {i}: seq is {e.get('seq')}")
            if e.get("prev") != prev:
                errors.append(f"line {i}: broken chain (prev hash mismatch)")
            if e.get("hash") != _digest(e.get("prev", ""), core):
                errors.append(f"line {i}: content does not match its hash (edited?)")
            prev = e.get("hash", "")
        return errors

    def verify_against_git(self, root: Path) -> list[str]:
        """The committed ledger must be a strict prefix of the working copy."""
        rel = self.path.resolve().relative_to(Path(root).resolve())
        r = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{rel.as_posix()}"],
                           capture_output=True)
        if r.returncode != 0:
            return []  # not committed yet
        committed = r.stdout.decode("utf-8")
        current = self.path.read_text(encoding="utf-8") if self.path.exists() else ""
        if not current.startswith(committed):
            return ["working ledger is not an append-only extension of the committed ledger"]
        return []
