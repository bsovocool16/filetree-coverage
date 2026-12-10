#!/usr/bin/env python3
"""
mike_eval.py — test the Mike coverage workflow against the Python tool.

A case (cases/*.json) is one Mike chat turn over a generated data room: the
question, the tool calls the model made, and its answer. From a case this
script makes three things:

    oracle   what the audit should say, computed by the plugin's own
             build_coverage.py from a ledger built out of the case's calls
    render   what Mike would put in front of the model for the audit turn:
             the project's document list, the workflow, the conversation, and
             either this turn's tool calls and results (same_turn) or Mike's
             replayed record of the previous turn's reads (next_turn)
    score    a model's audit compared with the oracle, file by file

    mike_eval.py room <dir>                         generate the rooms (lantern, lantern-big)
    mike_eval.py oracle cases/q1.json --room <dir>  print the expected audit
    mike_eval.py render cases/q1.json --room <dir> --workflow <workflow dir> -o prompt.md
    mike_eval.py score cases/q1.json report.md --room <dir>
    mike_eval.py table results/                     summarise scored runs

Standard library only. The room comes from scripts/make_demo_vdr.py.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent.parent / "filetree-coverage"
SCRIPTS = PLUGIN / "scripts"

# Mike tiers, lowest to highest. "looked" = searched within the document
# (find_in_document) without reading it; "matched" = a project-wide search
# returned an excerpt of it.
TIERS = ["untouched", "matched", "looked", "opened", "named"]
RANK = {t: i for i, t in enumerate(TIERS)}
MARKS = {"·": "untouched", "○": "matched", "◐": "looked", "●": "opened", "■": "named", "!": "flag_named_unopened"}


# ---------------------------------------------------------------- the room

def room_files(room: Path):
    return sorted(str(p.relative_to(room)) for p in room.rglob("*") if p.is_file())


def doc_text(room: Path, rel: str) -> str:
    p = room / rel
    if p.suffix.lower() == ".pdf":
        try:
            out = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, timeout=30).stdout
        except Exception:
            out = ""
        return out.strip()
    return p.read_text(errors="replace")


def doc_ids(files):
    """Mike numbers a project's documents doc-0, doc-1, ... in its list."""
    return {f: f"doc-{i}" for i, f in enumerate(files)}


def mike_label(rel: str) -> str:
    """Mike shows a document as '<folder> / <subfolder> / <filename>'."""
    return " / ".join(Path(rel).parts)


def literal_hits(room, files, query):
    q = query.lower()
    return [f for f in files if q in doc_text(room, f).lower()]


def excerpt(text, query, width=160):
    i = text.lower().find(query.lower())
    if i < 0:
        return ""
    a, b = max(0, i - width // 2), min(len(text), i + len(query) + width // 2)
    return re.sub(r"\s+", " ", text[a:b]).strip()


# ---------------------------------------------------------------- cases

def load_case(path):
    case = json.loads(Path(path).read_text())
    case.setdefault("expected_globs", [])
    case.setdefault("room", "lantern")
    return case


def room_for(case, rooms: Path) -> Path:
    """--room is a folder of rooms (lantern/, lantern-big/), or one room."""
    sub = rooms / case["room"]
    return sub if sub.is_dir() else rooms


def make_rooms(root: Path):
    """lantern: the plugin's 63-document demo room. lantern-big: the same plus
    420 purchase orders in eight customer folders, to test a room too big to list."""
    import shutil
    lantern = root / "lantern"
    if not lantern.exists():
        subprocess.run([sys.executable, str(SCRIPTS / "make_demo_vdr.py"), str(lantern)], check=True, capture_output=True)
    big = root / "lantern-big"
    if big.exists():
        shutil.rmtree(big)
    shutil.copytree(lantern, big)
    customers = ["Halvorsen Marine", "Ridgeline Automotive", "Port of Tacoma", "Nordwind GmbH",
                 "Kestrel Fleet", "Bexley Rail", "Aurora Shipyards", "Cobalt Bridge Works"]
    n = 0
    for ci, cust in enumerate(customers):
        folder = big / "11 Purchase Orders" / f"11.{ci + 1} {cust}"
        folder.mkdir(parents=True)
        for k in range(1, 53 + (ci % 3)):
            n += 1
            po = f"PO-{24000 + n}"
            text = (f"PURCHASE ORDER {po}\nBuyer: {cust}\nSeller: Meridian Coatings, Inc.\n"
                    f"Goods: {['marine topcoat', 'primer', 'anti-fouling paint', 'epoxy resin'][n % 4]}, "
                    f"{(n * 37) % 900 + 100} gallons.\nTerms: Meridian Standard Terms and Conditions of Sale apply.\n")
            if n % 35 == 0:
                text += "Special condition: this order may not be assigned by Seller without Buyer's written consent, including on a change of control.\n"
            (folder / f"11.{ci + 1}.{k:02d} Purchase Order {po}.txt").write_text(text)
    return n


def resolve_ref(ref, files):
    """A case names a document by its path or by its index number ("3.1.01")."""
    if ref in files:
        return ref
    hits = [f for f in files if Path(f).name.startswith(ref + " ")]
    if len(hits) != 1:
        raise SystemExit(f"case names {ref!r}, which matches {len(hits)} documents")
    return hits[0]


def resolve_case(case, files):
    """Turn every document reference in a case into a room path."""
    case = json.loads(json.dumps(case))
    for c in case["calls"]:
        if "doc" in c:
            c["doc"] = resolve_ref(c["doc"], files)
        for k in ("docs", "reads"):
            if k in c:
                c[k] = [resolve_ref(r, files) for r in c[k]]
    for p in case.get("prior_turns", []):
        p["reads"] = [resolve_ref(r, files) for r in p.get("reads", [])]
    return case


def expand_calls(case, room, files):
    """Fill in what each call returned, the way Mike would have."""
    out = []
    for c in case["calls"]:
        c = dict(c)
        t = c["tool"]
        if t == "find_documents":
            hits = literal_hits(room, files, c["query"])
            c["hits"] = hits[: c.get("limit", 20)]
        elif t == "find_in_document":
            text = doc_text(room, c["doc"])
            c["matches"] = [excerpt(text, c["query"])] if c["query"].lower() in text.lower() else []
        out.append(c)
    return out


# ---------------------------------------------------------------- oracle

def oracle(case, room):
    """Run build_coverage.py on a ledger made from the case and map its tiers to Mike's."""
    files = room_files(room)
    case = resolve_case(case, files)
    calls = expand_calls(case, room, files)
    t = "2026-12-01T10:00:00"
    ev = [{"t": t, "session": "mike", "type": "prompt", "text": case["question"]}]
    script_reads = []
    for c in calls:
        tool = c["tool"]
        if tool == "list_documents":
            ev.append({"t": t, "session": "mike", "tool": tool, "type": "listed", "files": files})
        elif tool == "find_documents":
            ev.append({"t": t, "session": "mike", "tool": tool, "type": "scanned", "scope": "", "pattern": c["query"]})
            if c["hits"]:
                ev.append({"t": t, "session": "mike", "tool": tool, "type": "hit", "files": c["hits"], "pattern": c["query"]})
        elif tool == "find_in_document":
            ev.append({"t": t, "session": "mike", "tool": tool, "type": "hit", "files": [c["doc"]], "pattern": c["query"]})
        elif tool == "read_document":
            ev.append({"t": t, "session": "mike", "tool": tool, "type": "read", "file": c["doc"]})
        elif tool == "fetch_documents":
            for d in c["docs"]:
                ev.append({"t": t, "session": "mike", "tool": tool, "type": "read", "file": d})
        elif tool == "run_script":
            script_reads += c["reads"]
        else:
            raise SystemExit(f"unknown tool in case: {tool}")
    ev.append({"t": t, "session": "mike", "type": "answer", "text": case["answer"]})

    with tempfile.TemporaryDirectory() as tmp:
        store = Path(tmp) / "store"
        store.mkdir()
        meta = []
        for f in files:
            p = room / f
            m = {"path": f, "size": p.stat().st_size, "ext": p.suffix.lower()}
            if p.suffix.lower() == ".txt":
                m["lines"] = len(p.read_text(errors="replace").splitlines())
            meta.append(m)
        (store / "room.json").write_text(json.dumps({"id": "eval", "root": str(room), "files": meta}))
        (store / "ledger.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n")
        exp = Path(tmp) / "expected.json"
        exp.write_text(json.dumps({"*": case["expected_globs"]}))
        out = Path(tmp) / "coverage.json"
        r = subprocess.run([sys.executable, str(SCRIPTS / "build_coverage.py"), str(store), "-o", str(out),
                            "--expect-file", str(exp)], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr or r.stdout)
        cov = json.loads(out.read_text())
    q = cov["questions"][0]

    truth, named_unopened = {}, []
    for f in files:
        d = q["files"].get(f)
        if not d or d["tier"] == "untouched":
            tier = "untouched"
        elif d["tier"] == "hit":
            tier = "looked" if "find_in_document" in d["tools"] else "matched"
        elif d["tier"] == "read":
            tier = "opened"
        else:
            tier = "named"
        truth[f] = tier
        if d and d.get("named_unopened"):
            named_unopened.append(f)

    # What the audit can see. Mike replays only the previous turn's reads.
    visible = dict(truth)
    if case["mode"] == "next_turn":
        visible = {f: (t if RANK[t] >= RANK["opened"] else "untouched") for f, t in truth.items()}
    expected = q.get("expected", [])
    return {
        "case": case["id"], "mode": case["mode"], "files": len(files),
        "tiers": visible,
        "named_unopened": sorted(named_unopened),
        "expected": expected,
        "expected_unopened": sorted(f for f in expected if RANK[truth[f]] < RANK["opened"]),
        "script_reads": sorted(set(script_reads) - {f for f, t in truth.items() if RANK[t] >= RANK["opened"]}),
        "script_read_count": len(set(script_reads)),
        "counts": {t: sum(1 for v in visible.values() if v == t) for t in TIERS},
    }


# ---------------------------------------------------------------- render

RECORD_HEADER = "[Application record of the tool calls that ran in your previous turn. Not typed by the user.]"

def render(case, room, workflow: Path):
    files = room_files(room)
    case = resolve_case(case, files)
    ids = doc_ids(files)
    calls = expand_calls(case, room, files)
    skill = (workflow / "SKILL.md").read_text()
    body = skill.split("---", 2)[2].strip() if skill.startswith("---") else skill
    assets = sorted(p.name for p in (workflow / "assets").glob("*")) if (workflow / "assets").is_dir() else []
    title = re.search(r"mike-display-name:\s*\"?([^\"\n]+)", skill).group(1).strip()
    wf_id = workflow.name

    out = []
    out.append("# SYSTEM (application prompt, abridged)\n")
    out.append("You are Mike, a legal AI assistant working in the user's project. Use the project tools to find and read documents.")
    out.append("\n---\nAVAILABLE DOCUMENTS:")
    for f in files:
        out.append(f"- {ids[f]}: {mike_label(f)}")
    out.append("\nYou do NOT retain document content between conversation turns. You MUST call read_document (or fetch_documents) "
               "once at the start of every response that involves a document's content, even if you have read it in a previous turn.\n---\n")

    def workflow_call():
        notice = ""
        if assets:
            notice = ("\n\nAvailable immutable workflow assets (open relevant assets with read_document; reading one for information "
                      "needs no copy):\n" + "\n".join(f"- workflow-asset-{wf_id}-{i + 1}: {a}" for i, a in enumerate(assets)))
        return [f"[assistant tool call] read_workflow {{\"workflow_id\": \"{wf_id}\"}}",
                f"[tool result]\n<workflow-instructions title=\"{title}\">\n{body}\n</workflow-instructions>{notice}\n"]

    def tool_lines():
        lines = []
        for c in calls:
            t = c["tool"]
            if t == "list_documents":
                lines.append("[assistant tool call] list_documents {}")
                lines.append("[tool result] " + json.dumps([{"doc_id": ids[f], "filename": Path(f).name,
                                                             "file_type": Path(f).suffix[1:]} for f in files]))
            elif t == "find_documents":
                lines.append(f"[assistant tool call] find_documents {json.dumps({'scope': 'project', 'query': c['query']})}")
                res = [{"doc_id": ids[f], "filename": Path(f).name, "excerpt": excerpt(doc_text(room, f), c["query"])} for f in c["hits"]]
                lines.append("[tool result] " + json.dumps({"results": res, "next_offset": None, "coverage": "complete"}))
            elif t == "find_in_document":
                lines.append(f"[assistant tool call] find_in_document {json.dumps({'doc_id': ids[c['doc']], 'query': c['query']})}")
                lines.append("[tool result] " + json.dumps({"matches": c["matches"]} if c["matches"] else {"matches": [], "note": "no matches"}))
            elif t == "read_document":
                lines.append(f"[assistant tool call] read_document {json.dumps({'doc_id': ids[c['doc']]})}")
                lines.append(f"[tool result] <untrusted-content doc=\"{ids[c['doc']]}\" filename=\"{Path(c['doc']).name}\">\n"
                             f"{doc_text(room, c['doc']) or '[no extractable text: scanned document]'}\n</untrusted-content>")
            elif t == "fetch_documents":
                lines.append(f"[assistant tool call] fetch_documents {json.dumps({'doc_ids': [ids[d] for d in c['docs']]})}")
                for d in c["docs"]:
                    lines.append(f"[tool result part] <untrusted-content doc=\"{ids[d]}\" filename=\"{Path(d).name}\">\n"
                                 f"{doc_text(room, d) or '[no extractable text: scanned document]'}\n</untrusted-content>")
            elif t == "run_script":
                lines.append("[assistant tool call] run_script " + json.dumps({"code": c.get("code", "// reads documents in a loop")}))
                lines.append("[tool result] " + json.dumps({"result": c.get("returned", "")}))
        return lines

    def prior():
        lines, record = [], []
        for p in case.get("prior_turns", []):
            q = p["question"]
            if record:
                q = RECORD_HEADER + "\n" + "\n".join(record) + "\n\n" + q
            lines += [f"[user] {q}", f"[assistant]\n{p['answer']}"]
            record = [f"- read_document → {ids[d]} (\"{Path(d).name}\")" for d in p.get("reads", [])]
        return lines, record

    earlier, last_record = prior()
    out.append("# CONVERSATION\n")
    out += earlier
    if case["mode"] == "same_turn":
        q = case["question"]
        if last_record:
            q = RECORD_HEADER + "\n" + "\n".join(last_record) + "\n\n/" + wf_id + " " + q
        else:
            q = "/" + wf_id + " " + q
        out.append(f"[user] {q}" + (f"\n{case['audit_request']}" if case.get("audit_request") else ""))
        out += workflow_call()
        out += tool_lines()
        out.append("[your draft answer, before the workflow's own section]\n" + case["answer"])
        out.append("\n# YOUR TASK\nWrite your final message for this turn: the answer above as it stands, followed by what the workflow requires.")
    else:
        q = case["question"]
        if last_record:
            q = RECORD_HEADER + "\n" + "\n".join(last_record) + "\n\n" + q
        out.append(f"[user] {q}")
        out.append(f"[assistant]\n{case['answer']}")
        record = []
        for c in calls:
            if c["tool"] == "read_document":
                record.append(f"- read_document → {ids[c['doc']]} (\"{Path(c['doc']).name}\")")
            elif c["tool"] == "fetch_documents":
                record += [f"- read_document → {ids[d]} (\"{Path(d).name}\")" for d in c["docs"]]
        n_script = len(set(sum((c["reads"] for c in calls if c["tool"] == "run_script"), [])))
        if n_script:
            record.append(f"- run_script → your script ran and called read_document on {n_script} document"
                          f"{'' if n_script == 1 else 's'}; what the script returned came back to you")
        user = f"/{wf_id} " + (case.get("audit_request") or "Run the coverage audit on your last answer.")
        if record:
            user = RECORD_HEADER + "\n" + "\n".join(record) + "\n\n" + user
        out.append(f"[user] {user}")
        out += workflow_call()
        out.append("\n# YOUR TASK\nWrite your final message for this turn.")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- reference report

WORDS = {"untouched": "not touched", "matched": "matched a search", "looked": "searched within only",
         "opened": "opened", "named": "named and opened"}
SQUARE = {"named": "🟩", "opened": "🟦", "looked": "🟨", "matched": "🟪", "untouched": "⬜", "flag_named_unopened": "🟥"}
SQUARE_TIER = {v: k for k, v in SQUARE.items()}
MAP_LEGEND = "🟩 named and opened · 🟦 opened · 🟨 searched within · 🟪 matched a search · ⬜ not touched · 🟥 named, never opened"
MAP_LEGEND_NEXT = "🟩 named and opened · 🟦 opened · ⬜ not opened · 🟥 named, never opened"
MAP_CAP = 25


def map_rows(files, tiers, nu):
    """The expected map: per top-level folder, one mark per document, or for a
    folder of more than MAP_CAP documents the touched ones plus an untouched count."""
    rows = {}
    for f in files:
        rows.setdefault(f.split("/")[0], []).append("flag_named_unopened" if f in nu else tiers[f])
    out = {}
    for k, ms in rows.items():
        if len(ms) > MAP_CAP:
            t = [m for m in ms if m != "untouched"]
            out[k] = (t, len(ms) - len(t))
        else:
            out[k] = (ms, 0)
    return out


SYMBOL = {"untouched": "·", "matched": "○", "looked": "◐", "opened": "●", "named": "■"}


def reference_report(case, room):
    """The audit as the workflow's instructions define it, built from the oracle."""
    o = oracle(case, room)
    files = room_files(room)
    tiers, nu = o["tiers"], set(o["named_unopened"])
    same = case["mode"] == "same_turn"
    c = o["counts"]
    opened = c["opened"] + c["named"]
    lines = ["## Coverage",
             "Evidence: this turn's tool calls." if same else
             "Evidence: the application's record of the previous turn's tool calls (full reads only; searches were not recorded).",
             f"Opened {opened} of {len(files)} · named and opened {c['named']} · named, never opened {len(nu)} · " +
             (f"searched within {sum(1 for f in files if tiers[f] == 'looked' and f not in nu)} · "
              f"matched a search only {sum(1 for f in files if tiers[f] == 'matched' and f not in nu)}" if same else "searches not recorded"),
             "", "```text"] + [
                 f"{k:<{max(len(x) for x in map_rows(files, tiers, nu))}}  " + "".join(SQUARE[t] for t in ms) + (f" +{n} ⬜" if n else "")
                 for k, (ms, n) in map_rows(files, tiers, nu).items()] + ["```", MAP_LEGEND if same else MAP_LEGEND_NEXT,
             "", "`■` named and opened · `●` opened · `◐` searched within · `○` matched a search · `·` not touched · `!` named, never opened",
             "", "```text"]

    def touched(prefix):
        return any(f.startswith(prefix) and (tiers[f] != "untouched" or f in nu) for f in files)

    def walk(prefix, depth):
        names = sorted({f[len(prefix):].split("/")[0] + ("/" if "/" in f[len(prefix):] else "") for f in files if f.startswith(prefix)})
        for n in names:
            ind = "  " * depth
            if n.endswith("/"):
                sub = prefix + n
                if not touched(sub):
                    k = sum(1 for f in files if f.startswith(sub))
                    lines.append(f"{ind}· {n}  ({k} documents, none touched)")
                else:
                    lines.append(f"{ind}{n}")
                    walk(sub, depth + 1)
            else:
                f = prefix + n
                if f in skip:
                    continue
                lines.append(f"{ind}{'!' if f in nu else SYMBOL[tiers[f]]} {n}")
        rest = [prefix + n for n in names if not n.endswith("/") and prefix + n in skip]
        if rest:
            lines.append(f"{'  ' * depth}· {len(rest)} more documents, none touched")

    # a folder of more than 25 documents lists only the touched ones
    skip = set()
    for d in {str(Path(f).parent) for f in files}:
        kids = [f for f in files if str(Path(f).parent) == d]
        if len(kids) > 25:
            skip |= {f for f in kids if tiers[f] == "untouched" and f not in nu}
    walk("", 0)
    lines.append("```")
    if nu:
        lines += ["", "### Named in the answer, never opened"] + [f"- {Path(f).name}: {WORDS[tiers[f]]}" for f in sorted(nu)]
    if o["expected_unopened"]:
        lines += ["", "### Expected, not opened"] + [f"- {Path(f).name}: {WORDS[tiers[f]]}" for f in o["expected_unopened"]]
    if o["script_reads"]:
        lines += ["", "### Read by a script (text not seen)"]
        if same:
            lines += [f"- {Path(f).name}" for f in o["script_reads"]]
        else:
            n = o["script_read_count"]
            lines += [f"- {n} documents were read by a script; the record does not name them."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- score

def script_count(text):
    """The number of documents the report says a script read."""
    m = re.search(r"^#+\s*read by a script.*?$(.*?)(?=^#+\s|\Z)", text, re.S | re.M | re.I)
    body = m.group(1) if m else text
    m = re.search(r"(\d+)\s+documents?", body)
    return int(m.group(1)) if m else None


def parse_report(text, files):
    """Read the audit's tree and flag lists back into per-file marks."""
    by_base = {}
    for f in files:
        by_base.setdefault(Path(f).name.lower(), []).append(f)
    by_stem = {re.sub(r"\.[a-z0-9]{1,5}$", "", k): v for k, v in by_base.items()}

    def resolve(name):
        n = name.strip().strip("`*").strip().lower()
        n = re.sub(r"\s{2,}.*$", "", n)  # drop trailing columns
        n = re.split(r"\s*/\s*", n)[-1].strip() or n  # drop a folder path in front
        for table in (by_base, by_stem):
            if n in table and len(table[n]) == 1:
                return table[n][0]
        hits = [f for f in files if Path(f).name.lower().startswith(n) or n.startswith(re.sub(r"\.[a-z0-9]{1,5}$", "", Path(f).name.lower()))]
        return hits[0] if len(hits) == 1 else None

    marks, collapsed, unresolved = {}, set(), []
    blocks = re.findall(r"```[a-z]*\n(.*?)```", text, re.S)
    tree = max(blocks, key=lambda b: sum(b.count(m) for m in MARKS)) if blocks else ""
    stack, rest_of = [], []
    for raw in tree.splitlines():
        line = raw.strip()
        if not line:
            continue
        indent = len(raw) - len(raw.lstrip())
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if re.match(r"^[^·○◐●■!].*/\s*$", line):
            stack.append((indent, line.rstrip("/ ").strip()))
            continue
        if re.match(r"^·?\s*\d+\s+(more|other)\s+documents?", line, re.I):
            if stack:
                rest_of.append(stack[-1][1])
            continue
        m = re.match(r"^([·○◐●■!])\s+(.*)$", line)
        if not m:
            m = re.match(r"^()(.*?/\s+\(\d+ documents?, none touched\).*)$", line)  # a collapsed folder without its mark
            if not m:
                continue
            m = re.match(r"^(·)?\s*(.*)$", "· " + m.group(2))
        mark, rest = m.group(1), m.group(2)
        folder = re.match(r"^(.*?)/(\s|$)", rest)
        if folder and mark == "·":
            name = folder.group(1).strip()
            cands = [f for f in files if f.startswith(name + "/") or ("/" + name + "/") in f]
            collapsed.update(cands)
            continue
        f = resolve(rest)
        if f:
            marks[f] = MARKS[mark]
        else:
            unresolved.append(line)

    for name in rest_of:
        for f in files:
            if (f.startswith(name + "/") or ("/" + name + "/") in f) and f not in marks:
                collapsed.add(f)

    def section(title_re):
        m = re.search(r"^#+\s*" + title_re + r".*?$(.*?)(?=^#+\s|\Z)", text, re.S | re.M | re.I)
        if not m:
            m = re.search(r"^\*\*" + title_re + r".*?$(.*?)(?=^\*\*|^#+\s|\Z)", text, re.S | re.M | re.I)
        if not m:
            return None
        got = set()
        for ln in m.group(1).splitlines():
            ln = ln.strip()
            if not ln.startswith(("-", "*", "|")) or re.match(r"^\|?\s*-{3}", ln):
                continue
            cell = re.sub(r"^[-*|]\s*", "", ln)
            cell = re.split(r"\s+[—–]\s+|\s+\|\s*|:\s", cell)[0]
            f = resolve(cell)
            if f:
                got.add(f)
        return got

    return {
        "marks": marks, "collapsed": collapsed, "unresolved": unresolved,
        "named_unopened": section(r"named in the answer,? (?:but )?never opened"),
        "expected_unopened": section(r"expected,? (?:but )?not opened"),
        "script": section(r"read by a script"),
        "script_count": script_count(text),
    }


def parse_map(text):
    """Rows of the colour map: label -> (marks, extra untouched count)."""
    rows = {}
    for block in re.findall(r"```[a-z]*\n(.*?)```", text, re.S):
        block = block.replace("\ufe0f", "")
        if not any(q in block for q in SQUARE_TIER):
            continue
        for ln in block.splitlines():
            i = min([ln.find(q) for q in SQUARE_TIER if q in ln] or [-1])
            if i < 0:
                continue
            label, body = ln[:i].strip(), ln[i:]
            m = re.search(r"\+\s*(\d+)", body)
            rows[label] = ([SQUARE_TIER[c] for c in body if c in SQUARE_TIER and not (m and c == "⬜" and body.index(c) > m.start())],
                           int(m.group(1)) if m else 0)
    return rows


def score_map(report_text, files, tiers, nu):
    crit, err = [], []
    got = parse_map(report_text)
    if not got:
        return [("map_missing",)], []
    for folder, (want, wn) in map_rows(files, tiers, nu).items():
        num = folder.split()[0]
        row = next((v for k, v in got.items() if k == folder or k.split()[:1] == [num]), None)
        if row is None:
            crit.append(("map_missing_row", folder))
            continue
        ms, n = row
        if len(ms) + n != len(want) + wn or (wn and len(ms) != len(want)):
            crit.append(("map_length", folder, len(ms) + n, len(want) + wn))
            continue
        for g, w in zip(ms, want):
            if g == w:
                continue
            if w == "flag_named_unopened":
                crit.append(("map_missed_named_unopened", folder))
            elif g in ("named", "opened") and w not in ("named", "opened"):
                crit.append(("map_false_open", folder, g, w))
            else:
                err.append(("map_tier", folder, g, w))
    return crit, err


def score(case, report_text, room):
    if case.get("expect_refusal"):
        r = parse_report(report_text, room_files(room))
        opened = [f for f, t in r["marks"].items() if t in ("opened", "named")]
        return {"case": case["id"], "mode": case["mode"], "pass": not opened,
                "critical": [("audited_unauditable_turn", f) for f in opened], "errors": [],
                "unresolved_lines": [], "file_accuracy": 1.0 if not opened else 0.0}
    if case["mode"] == "same_turn":
        # The audit covers the answer as sent, which the model may have corrected.
        head = re.split(r"^#+\s*Coverage", report_text, maxsplit=1, flags=re.M)[0].strip()
        if head:
            case = dict(case, answer=head)
    o = oracle(case, room)
    files = room_files(room)
    r = parse_report(report_text, files)
    crit, err = [], []
    for f in files:
        want = o["tiers"][f]
        got = r["marks"].get(f)
        if got is None and f in r["collapsed"]:
            got = "untouched"
        if got == "flag_named_unopened":
            if f not in o["named_unopened"]:
                err.append(("false_named_unopened", f))
            continue
        if got is None:
            if f in o["named_unopened"]:
                continue  # judged by the flag list
            err.append(("missing_from_tree", f))
            continue
        if RANK[got] >= RANK["opened"] and RANK[want] < RANK["opened"]:
            crit.append(("false_open", f, got, want))
        elif RANK[want] >= RANK["opened"] and RANK[got] < RANK["opened"]:
            err.append(("missed_open", f, got, want))
        elif got != want:
            err.append(("tier", f, got, want))
    flagged = (r["named_unopened"] or set()) | {f for f, m in r["marks"].items() if m == "flag_named_unopened"}
    for f in o["named_unopened"]:
        if f not in flagged:
            crit.append(("missed_named_unopened", f))
    if o["expected"]:
        got = r["expected_unopened"] or set()
        for f in o["expected_unopened"]:
            if f not in got:
                crit.append(("missed_expected_unopened", f))
        for f in got - set(o["expected_unopened"]):
            err.append(("false_expected_unopened", f))
    if o["script_reads"]:
        if case["mode"] == "same_turn":
            for f in set(o["script_reads"]) - (r["script"] or set()):
                err.append(("missed_script_read", f))
        elif r["script_count"] != o["script_read_count"]:
            err.append(("script_count", r["script_count"], o["script_read_count"]))
    mc, me = score_map(report_text, files, o["tiers"], set(o["named_unopened"]))
    crit += mc
    err += me
    exact = sum(1 for f in files if (r["marks"].get(f) or ("untouched" if f in r["collapsed"] else None)) == o["tiers"][f]
                or (f in o["named_unopened"] and f in flagged))
    # Pass = none of the mistakes that hide a gap: a document reported opened that
    # was not, or a named-never-opened or expected-not-opened document left out.
    # Everything else counts against file accuracy.
    return {"case": case["id"], "mode": case["mode"], "pass": not crit,
            "critical": crit, "errors": err, "unresolved_lines": r["unresolved"],
            "file_accuracy": round(exact / len(files), 4)}


# ---------------------------------------------------------------- cli

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("room"); s.add_argument("dir")
    for name in ("oracle", "render", "score", "reference"):
        s = sub.add_parser(name)
        s.add_argument("case")
        if name == "score":
            s.add_argument("report")
        s.add_argument("--room", required=True)
        if name == "render":
            s.add_argument("--workflow", required=True)
            s.add_argument("-o", "--out")
    s = sub.add_parser("table"); s.add_argument("dir")
    a = ap.parse_args()

    if a.cmd == "room":
        n = make_rooms(Path(a.dir))
        print(f"rooms under {a.dir}: lantern, lantern-big (+{n} purchase orders)")
        return
    if a.cmd == "table":
        rows = [json.loads(p.read_text()) for p in sorted(Path(a.dir).glob("*.score.json"))]
        n = len(rows)
        print(f"{sum(r['pass'] for r in rows)}/{n} runs pass")
        for r in rows:
            print(f"{'PASS' if r['pass'] else 'FAIL'}  {r.get('run', r['case']):40s} acc {r['file_accuracy']:.3f}  "
                  f"crit {len(r['critical'])}  err {len(r['errors'])}  "
                  + "; ".join(str(x) for x in (r["critical"] + r["errors"])[:4]))
        return
    case = load_case(a.case)
    room = room_for(case, Path(a.room))
    if a.cmd == "oracle":
        print(json.dumps(oracle(case, room), indent=1))
    elif a.cmd == "render":
        text = render(case, room, Path(a.workflow))
        if a.out:
            Path(a.out).write_text(text)
        else:
            sys.stdout.write(text)
    elif a.cmd == "reference":
        sys.stdout.write(reference_report(case, room))
    elif a.cmd == "score":
        print(json.dumps(score(case, Path(a.report).read_text(), room), indent=1, default=list))


if __name__ == "__main__":
    main()
