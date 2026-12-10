## Summary

Adds the **Document Review Coverage** add-on pack (MIT, Benjamin Sovocool) with two workflows:

- **Document Coverage Audit**: opens with a one-screen colour map of the project (a row of squares per folder, one per document), then draws the folder tree with each document marked by how the answer used it (named and opened, opened, searched within, matched a search, not touched) and flags documents the answer names but never opened. It works on the current turn, or on the previous answer via the application's record of reads.
- **Governing Document Chronology**: orders charters, bylaws, financing agreements, amendments and side letters, and settles which instrument in each family is operative, read with the operative one, superseded, pending or converted before anything is quoted.

Both are reading-only ports of a Python tool and need no scripts. They were tested against the Python tool as an oracle: the coverage audit passed 11/11 cases, with every map square checked (data rooms of 63 and 486 documents), and the chronology got 26/26 statuses right on a 26-document venture set, including a copy with dates stripped from filenames.

One asset (`example-lantern.md`) quotes the application's record of prior reads verbatim, because the workflow has to recognise that record. The instructions themselves name no tools.

## Checklist

- [x] Workflow folder, `name`, and `mike-display-name` slug match.
- [x] Workflow or pack version was updated according to `VERSIONING.md` (new pack, 1.0.0).
- [x] Instructions are lightweight and harness-neutral.
- [x] New or adapted content complies with `PROVENANCE.md` (original work by the author, released as MIT).
- [ ] Tabular instructions were regenerated when the canonical baseline changed (not applicable).
- [ ] Column names are unique and indexes are contiguous from zero (not applicable).
- [x] `python3 workflow-schema/validate-workflows.py` passes.
- [x] No required license, notice, or attribution information was removed.
