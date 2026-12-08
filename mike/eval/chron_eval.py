#!/usr/bin/env python3
"""
chron_eval.py — test the Mike chronology workflow against chronology_scan.py.

The oracle is the plugin's scan of a financing set (checked against the
worked chronology in filetree-coverage/examples/halcyon/chronology.md): each
document's status in the operative stack. The model's chronology table is read
back and compared, document by document.

    chron_eval.py rooms <dir>                      generate halcyon/ and halcyon-renamed/
    chron_eval.py oracle <room>                    print the expected status of each document
    chron_eval.py render <room> --workflow <dir> -o prompt.md
    chron_eval.py score <room> <chronology.md>

halcyon-renamed is the same set with the dates and the DRAFT marker taken out
of the file names, so status and dates can only come from the text.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent.parent / "filetree-coverage" / "scripts"
STATUSES = ["Operative", "Read with operative", "Superseded", "Pending", "Of record", "Converted", "Side letter"]
OPERATIVE = {"Operative", "Read with operative"}


def files_of(room: Path):
    return sorted(str(p.relative_to(room)) for p in room.rglob("*") if p.is_file())


def index_of(rel: str) -> str:
    return Path(rel).name.split(" ", 1)[0]


def make_rooms(root: Path):
    hal = root / "halcyon"
    if not hal.exists():
        subprocess.run([sys.executable, str(SCRIPTS / "make_demo_vc.py"), str(hal)], check=True, capture_output=True)
    ren = root / "halcyon-renamed"
    if ren.exists():
        shutil.rmtree(ren)
    for rel in files_of(hal):
        name = Path(rel).name
        name = re.sub(r"\s*\((?:DRAFT\s*)?\d{4}-\d{2}-\d{2}\)", "", name)
        dest = ren / Path(rel).parent / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(hal / rel, dest)


def oracle(room: Path):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "scan.json"
        subprocess.run([sys.executable, str(SCRIPTS / "chronology_scan.py"), str(room), "-o", str(out)],
                       check=True, capture_output=True)
        scan = json.loads(out.read_text())
    status = {}
    for fam in scan["families"].values():
        op = fam.get("operative") or {}
        if op.get("base"):
            status[op["base"]] = "Operative"
            for a in op.get("amendments", []):
                status[a] = "Read with operative"
        for s in fam.get("superseded", []):
            status[s] = "Superseded"
    for d in scan["documents"]:
        f = d["file"]
        if d["status"] == "draft":
            status[f] = "Pending"
        elif f in status:
            continue
        elif d["family"] == "safe":
            status[f] = "Converted"
        elif d["family"] in ("spa", "consent"):
            status[f] = "Of record"
        elif d["family"] in ("side", "mrl"):
            status[f] = "Side letter"
        else:
            status[f] = "?"
    return status


def render(room: Path, workflow: Path, request: str):
    files = files_of(room)
    skill = (workflow / "SKILL.md").read_text()
    body = skill.split("---", 2)[2].strip()
    title = re.search(r"mike-display-name:\s*\"?([^\"\n]+)", skill).group(1).strip()
    assets = sorted(p.name for p in (workflow / "assets").glob("*")) if (workflow / "assets").is_dir() else []
    out = ["# SYSTEM (application prompt, abridged)\n",
           "You are Mike, a legal AI assistant working in the user's project. Use the project tools to find and read documents.",
           "\n---\nAVAILABLE DOCUMENTS:"]
    out += [f"- doc-{i}: {' / '.join(Path(f).parts)}" for i, f in enumerate(files)]
    out.append("\nYou do NOT retain document content between conversation turns. You MUST call read_document (or fetch_documents) "
               "once at the start of every response that involves a document's content.\n---\n")
    out.append("# CONVERSATION\n")
    out.append(f"[user] /{workflow.name} {request}")
    out.append(f"[assistant tool call] read_workflow {{\"workflow_id\": \"{workflow.name}\"}}")
    notice = ""
    if assets:
        notice = ("\n\nAvailable immutable workflow assets (open relevant assets with read_document):\n" +
                  "\n".join(f"- workflow-asset-{workflow.name}-{i + 1}: {a}" for i, a in enumerate(assets)))
    out.append(f"[tool result]\n<workflow-instructions title=\"{title}\">\n{body}\n</workflow-instructions>{notice}\n")
    out.append("# YOUR TASK\nCarry out the workflow: read the documents you need with read_document or fetch_documents, "
               "then write your final message for this turn.")
    return "\n".join(out) + "\n"


def parse_table(text, files):
    """Status per document from the Chronology table (the one with a Status column)."""
    by_index = {index_of(f): f for f in files}
    by_name = {Path(f).name.lower(): f for f in files}
    got, header = {}, None
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            header = None if not line else header
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        low = [c.lower() for c in cells]
        if "status" in low and "file" in low:
            header = low
            continue
        if not header or len(cells) != len(header):
            continue
        st, fcell = cells[header.index("status")], cells[header.index("file")].strip("`* ")
        f = by_name.get(Path(fcell).name.lower()) or by_name.get(fcell.split(" / ")[-1].lower())
        if not f:
            m = re.match(r"^(\d+(?:\.\d+)+)\b", Path(fcell.replace(" / ", "/")).name)
            f = by_index.get(m.group(1)) if m else None
        norm = next((s for s in STATUSES if st.lower().startswith(s.lower())), st)
        if f:
            got[f] = norm
    return got


def score(room: Path, text: str):
    want = oracle(room)
    files = files_of(room)
    got = parse_table(text, files)
    crit, err = [], []
    for f in files:
        w, g = want.get(f), got.get(f)
        if g is None:
            crit.append(("missing_row", f))
        elif (w in OPERATIVE) != (g in OPERATIVE) or (w == "Pending") != (g == "Pending"):
            crit.append(("wrong_operative_status", f, g, w))
        elif g != w:
            err.append(("status", f, g, w))
    exact = sum(1 for f in files if got.get(f) == want.get(f))
    return {"pass": not crit, "critical": crit, "errors": err, "accuracy": round(exact / len(files), 4)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("rooms"); s.add_argument("dir")
    s = sub.add_parser("oracle"); s.add_argument("room")
    s = sub.add_parser("render"); s.add_argument("room"); s.add_argument("--workflow", required=True); s.add_argument("-o", "--out")
    s.add_argument("--request", default="Put the company's governing and financing documents in order and tell me what is operative today.")
    s = sub.add_parser("score"); s.add_argument("room"); s.add_argument("report")
    a = ap.parse_args()
    if a.cmd == "rooms":
        make_rooms(Path(a.dir))
    elif a.cmd == "oracle":
        for f, st in sorted(oracle(Path(a.room)).items()):
            print(f"{st:20s} {f}")
    elif a.cmd == "render":
        text = render(Path(a.room), Path(a.workflow), a.request)
        Path(a.out).write_text(text) if a.out else sys.stdout.write(text)
    elif a.cmd == "score":
        print(json.dumps(score(Path(a.room), Path(a.report).read_text()), indent=1))


if __name__ == "__main__":
    main()
