# Mike port: Document Review Coverage pack

A no-script version of filetree-coverage for [mike-workflows](https://github.com/open-legal-products/mike-workflows). Mike cannot run Python yet, so each tool becomes a workflow (a SKILL.md plus flat example assets) that the model follows by reading.

```
document-review-coverage-pack/
  pack.yaml
  document-coverage-audit/        SKILL.md + assets/example-lantern.md
  governing-document-chronology/  SKILL.md + assets/example-larkspur.md
eval/                             oracle-based evals (not part of the PR)
```

License: the pack is MIT, author Benjamin Sovocool. The Python plugin in this repo stays PolyForm Noncommercial.

## Submitting to mike-workflows

1. Fork open-legal-products/mike-workflows and copy `document-review-coverage-pack/` into `assistant-workflows/`.
2. Run `python3 workflow-schema/validate-workflows.py` (passes: 171 workflows, 11 packs at upstream 20bed20).
3. Open the PR with the text in `PR.md`.

## How it was tested

The Python tools are the oracles. `build_coverage.py` grades the coverage audit, and `chronology_scan.py` grades the chronology. Subagents stood in for Mike's model: each got Mike's system prompt, document list and the workflow, and read room files in place of `read_document`. A real Mike API run is still worth doing before release.

### Document Coverage Audit

`eval/mike_eval.py` builds a 63-document data room (`lantern`) and a 486-document one (`lantern-big`), renders 11 cases, and scores each report file by file. Since round 5 the report opens with a colour map (one row of emoji squares per top-level folder), and the scorer checks every square against the oracle. A run fails on any critical error: marking an unopened document as opened, or missing a document that was named or expected but never opened.

Cases cover same-turn and next-turn audits, answers built only from the file list, an answer quoting a document from memory, script reads, aliases, index-number references, a 486-document room, and a request to audit an older answer (must refuse).

| Round | Model | Runs | Passed |
|---|---|---|---|
| 1 | Sonnet, Haiku | 16 | 15 (Haiku missed a document named only as "should check"; one sentence added) |
| 2 | Sonnet, Haiku | 9 | 9 |
| 3 | Haiku | 11 | 11 |
| 4 | Haiku (same-turn cases) | 6 | 6 |
| Ablation: evidence rules removed | Haiku | 10 | 10, so the rules were cut |
| 5: colour map added | Haiku (all 11), Sonnet (4) | 15 | 15, every map square matched the oracle |

Remaining non-critical noise: Haiku sometimes lists a document matched only by alias under "named, never opened".

### Governing Document Chronology

`eval/chron_eval.py` grades the chronology table against the scan on the 26-document Halcyon set, and on a copy with dates and DRAFT markers stripped from filenames, so the model has to date from the text.

| Room | Sonnet | Haiku |
|---|---|---|
| halcyon | 26/26 rows, statuses correct | 26/26 |
| halcyon-renamed | 26/26 | 26/26 |

### Re-running

```
cd eval
python3 -m unittest test_eval            # scorer self-tests
python3 mike_eval.py room /tmp/rooms     # build rooms
./run_round.sh /tmp/ev/rN /tmp/rooms     # render prompts; have a model write <case>.<model>.md
./score_round.sh /tmp/ev/rN /tmp/rooms
python3 chron_eval.py rooms /tmp/chron
python3 chron_eval.py render /tmp/chron/halcyon --workflow ../document-review-coverage-pack/governing-document-chronology
python3 chron_eval.py score /tmp/chron/halcyon <output.md>
```
