"""Read-only handoff verifier and minimal context export. Standard library only."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    failures = []
    items = (ROOT/"MANIFEST.sha256").read_text().splitlines()
    for line in items:
        expected, name = line.split("  ",1)
        target = ROOT/name
        if not target.is_file() or target.is_symlink() or digest(target) != expected:
            failures.append(name)
    if failures:
        raise ValueError("Files changed or missing. Review before relying on the handoff: "+", ".join(failures))
    packet = json.loads((ROOT/"context.json").read_text(encoding="utf-8"))
    snapshot = ROOT/packet["evidence"]
    if digest(snapshot) != packet["evidence_sha256"]:
        raise ValueError("Evidence changed")
    data = json.loads(snapshot.read_text())
    for claim in packet["claims"]:
        value = data
        for key in claim["location"].split("."):
            value = value[key]
        if value != claim["value"]:
            raise ValueError("Stale evidence at "+claim["location"])
    count = sum(r["globalQ"] < .05 for v in data["views"].values()
                for pair in v["contrasts"].values() for r in pair["data"].values())
    if count:
        raise ValueError("Global decisions changed, review research report")
    packet["verified"] = dict(files=len(items), claims=len(packet["claims"]), BH120_at_05=count)
    return packet


if __name__ == "__main__":
    try:
        print(json.dumps(verify(),indent=2))
    except (ValueError, OSError, KeyError) as exc:
        sys.exit(str(exc))
