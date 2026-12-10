---
name: "document-coverage-audit"
description: "Audit which project documents an answer actually rests on: what was opened, what only came up in a search, what the answer names without having opened, and which documents the reviewer expected that were never opened. Reports a one-screen colour map of the project, then its folder tree marked document by document. Use after a diligence or review answer that will be relied on, or together with a question to answer it and audit it in the same turn."
license: "MIT"
metadata:
  version: "1.0.0"
  author: "Benjamin Sovocool"
  language: "English"
  mike-display-name: "Document Coverage Audit"
  mike-type: "assistant"
  mike-availability: "add-on"
  practice: "Corporate and M&A"
  jurisdictions: "General"
---

# Document Coverage Audit

Show, document by document, how far the research behind an answer got. The audit records tool calls, not judgment: whether an untouched document mattered is the reviewer's call, and the audit certifies nothing.

## Evidence

Everything in the audit comes from one source, chosen by how the workflow was started:

- **With a question (same turn):** answer it as usual, then audit this turn's own tool calls and results.
- **On an earlier answer (next turn):** the evidence is the application's record of the previous turn's tool calls, the bulleted list marked as an application record at the start of the user's message. It lists full reads only: say that searches were not recorded and use no search marks. It covers only the immediately previous answer; for an older one, say it cannot be audited and stop. No record means nothing was opened.

Do not open, search or re-read any document while auditing, and leave the workflow's own reference documents out of the tree.

## Marks

Each project document gets the furthest mark it reached:

- `■` named in the answer, and opened
- `●` opened
- `◐` searched within (a search inside that one document; only the passages it returned were seen)
- `○` matched a search across the project (only an excerpt was seen)
- `·` not touched
- `!` named in the answer but never opened, in place of any other mark

**Named** means the answer contains the document's filename without its extension, its index number (such as 3.4.01), or the filename without the index number, ignoring case. A shorter name ("the Halvorsen MSA") is not a match; list it under possible references instead. Apply this mechanically, including where the answer names a document only to say it was not read or should be checked: the reviewer sees the same flag either way.

**Expected** documents come only from the user: the folders, index numbers or titles they name. Never supply an expected set yourself.

## Report

Map every document handle in the evidence to its folder path and filename from the project's document list, then write the report in this shape (same turn: after the answer; next turn: as the whole reply). The tree below is cut short; a real one covers every folder:

````
## Coverage
Evidence: this turn's tool calls.
Opened 9 of 486 · named and opened 7 · named, never opened 1 · searched within 2 · matched a search only 4

```text
01 Corporate                     ⬜⬜⬜⬜⬜⬜⬜
03 Material Contracts            🟩⬜⬜🟪⬜⬜🟥⬜🟨⬜⬜🟩⬜
11 Purchase Orders               🟩🟪🟪 +420 ⬜
```
🟩 named and opened · 🟦 opened · 🟨 searched within · 🟪 matched a search · ⬜ not touched · 🟥 named, never opened

`■` named and opened · `●` opened · `◐` searched within · `○` matched a search · `·` not touched · `!` named, never opened

```text
· 01 Corporate/  (7 documents, none touched)
03 Material Contracts/
  3.1 Customer Agreements/
    ■ 3.1.01 Master Supply Agreement - Halvorsen Marine.txt
    ○ 3.1.04 Standard Terms and Conditions of Sale.txt
    · 3.1.05 Amendment No. 2 - Halvorsen Marine (scanned).pdf
  3.4 Financing/
    ! 3.4.01 Credit Agreement - First Meridian Bank.txt
```

### Named in the answer, never opened
- 3.4.01 Credit Agreement - First Meridian Bank.txt: searched within only

### Expected, not opened
- 3.1.05 Amendment No. 2 - Halvorsen Marine (scanned).pdf: not touched

### Read by a script (text not seen)
### Possible references, never opened
````

- **The map** comes first: one row per top-level folder, in project order, with the folder name padded so the squares line up. Each row has one square per document in that folder and all its subfolders, in project order, coloured by its mark: 🟩 `■`, 🟦 `●`, 🟨 `◐`, 🟪 `○`, ⬜ `·`, 🟥 `!`. A folder holding more than 25 documents shows squares for its touched documents only, then ` +<n> ⬜` for the rest. Count squares against the document list: a row with too many or too few is wrong. Next turn, use the legend `🟩 named and opened · 🟦 opened · ⬜ not opened · 🟥 named, never opened`.
- **The tree** follows: folders in project order, indented two spaces per level. A folder in which no document was touched is one line, `· <folder>/  (<n> documents, none touched)`. In every other folder, each document gets its own line with its full filename, except that a folder holding more than 25 documents lists only its touched ones and then `· <n> more documents, none touched`.
- The counts line uses the same categories as the marks. Next turn, replace the search counts with "searches not recorded".
- Include each section below the tree only when it has entries. Give each entry its full filename and its mark in words. Under possible references, quote the answer's phrase and name the document it seems to mean.
- End with two or three sentences in this order: documents named but never opened (the answer discusses documents it did not read; check them first); expected documents not opened; how many of the project's documents were not opened.

`assets/example-lantern.md` is a worked audit of both kinds on a 63-document data room.

## What it does NOT do

- Judges no relevance and adds no expected documents of its own.
- Opens nothing to close a gap; checking a gap is a separate request.
- Sees only tool calls: a document whose text was returned was opened, whether or not it was used.
