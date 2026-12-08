---
name: "governing-document-chronology"
description: "Dated chronology of a company's governing and financing documents (charter, bylaws, investors' rights, ROFR and co-sale, voting, stock plan, SPAs, SAFEs and notes, side letters, consents): which instrument is operative today, which amendments are read with it, and what each amended and restated version superseded. Use for folders with successive financing rounds, questions such as which IRA governs or what the current charter is, and before answering any question about rights under an agreement that has been amended or restated."
license: "MIT"
metadata:
  version: "1.0.0"
  author: "Benjamin Sovocool"
  language: "English"
  mike-display-name: "Governing Document Chronology"
  mike-type: "assistant"
  mike-availability: "add-on"
  practice: "Private Equity and Venture Capital"
  jurisdictions: "United States"
---

# Governing Document Chronology

Prevents one failure: reading every version of an agreement as if it were live, so a 2023 investors' rights agreement answers a 2025 question. Settle what is operative, amended and superseded before quoting anything.

## Rules

- An amendment layers: it changes the sections it names, and base and amendment are read together. Quote the amendment for those sections and the base for the rest.
- A restatement replaces: an "Amended and Restated" agreement supersedes the prior agreement and every earlier amendment to it, listed or not. A later amendment attaches to the restatement.
- Ordinals count: Second A&R supersedes A&R supersedes the original. A missing ordinal is a gap to report.
- Charters: a Certificate of Amendment (DGCL §242) amends the current certificate; an A&R Certificate (§245) integrates and supersedes it and its amendments; a Certificate of Designation amends.
- Drafts and unsigned copies are not operative and supersede nothing; report them as pending.
- Superseded is not irrelevant: it fixed the parties' rights at its time, and provisions may survive by their terms. Mark it superseded and keep it in the record.
- Side letters bind only their parties; they are not amendments.
- Transaction documents are not superseded by the next round: each SPA stays of record for its round. SAFEs and notes terminate on conversion under their terms; confirm the conversion from the SPA or a conversion notice.
- Dates come from the instrument's text ("made as of", "effective", the filing line). A date in a file name is a fallback, and is reported as one.

## Steps

1. Take the project's documents, or the folder the user names. Read every document that could be a governing or financing instrument. A file name, folder or index number is never evidence of what a document is, when it is dated, or whether it was signed.
2. For each, record from its text: family; original, amendment or restatement, with its ordinal; date and where the date came from; executed, unsigned or draft (signature block, adoption line, "DRAFT" header, placeholder dates); the prior instruments its recitals name; supersession or continuity language; the sections an amendment changes.
3. Build each family's chain in date order. Check every restatement's recitals against the document placed before it, by name and date. Place a document by its own date even when it is filed in another round's folder, and note the misfiling.
4. Settle transaction documents. For each SAFE or note, find the conversion in the priced round's SPA or a notice and cite it; if only a forward-looking covenant exists, cite it and say issuance is not evidenced; if nothing, say "conversion not evidenced". Record each side letter against the agreement it modifies and the party it binds.
5. List gaps: instruments the documents name or presuppose that the project lacks (prior agreements, recited approvals, schedules and exhibits). Do not infer their terms.
6. Write the chronology below. Every stated effect cites document and clause. Where the documents are silent, say so rather than supplying what a standard form would say.

For a project of more than about 60 documents, ask which folder holds the governing documents, or work folder by folder.

## Output

```
# Chronology: <company> governing and financing documents
As of <latest executed instrument>. <N> documents; <D> drafts or unsigned; <U> adoption unconfirmed; <G> gaps.

## Operative today
| Family | Operative instrument | Dated | Read together with | Supersedes |

## Chronology
| Date | Instrument | Family | Status | Event | Effect | Round | File |

## Pending (drafts and unsigned)
## Side letters and party-specific instruments
## Gaps and flags
```

- One chronology row per document, in date order. **Status** is one of: Operative; Read with operative (an amendment layered on the operative instrument); Superseded; Pending (draft or unsigned); Of record (an SPA, a consent or other transaction document); Converted (a SAFE or note that converted and terminated); Side letter.
- **Effect** cites what the document did to what: "supersedes the IRA of 2023-05-12 in its entirety (Recitals)"; "amends §1.2(c) (§1)"; "converted at the Series A Initial Closing (SPA §1.1); terminated (SAFE §5)".
- **Round**: the round the document names, or whose SPA lists it as a closing deliverable; "Series B (by date)" for a labelled inference; otherwise blank.
- **File**: the document's filename as the project lists it.

`assets/example-larkspur.md` is a short worked example on a six-document set.

## What it does NOT do

- Decides no legal effect the documents leave open (survival of rights, validity of an amendment adopted without the required consents, effect of an unfiled charter amendment). It reports what the documents say and flags what they do not.
- Treats no file name, folder or index number as evidence of date or status.
- Changes no document. Every chronology is a draft for attorney review.
