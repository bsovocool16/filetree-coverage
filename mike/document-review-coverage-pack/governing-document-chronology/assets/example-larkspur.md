# Worked example: Governing Document Chronology

A short example on an invented seven-document set for Larkspur Bio, Inc. Every name, date and term is fictional. It shows the output shape and the calls the rules require; a real chronology cites more clauses.

What the documents say, in brief:

- **1.01 Certificate of Incorporation.** Filed February 3, 2020.
- **1.02 Amended and Restated Certificate of Incorporation.** Effective on filing, September 14, 2022. It "restates, integrates and further amends" the certificate filed February 3, 2020.
- **2.01 SAFE - Juniper Seed Fund.** Payment "on or about June 10, 2021". It converts automatically on an Equity Financing (§1(a)) and terminates on issuance of the conversion shares (§5).
- **3.01 Series A Preferred Stock Purchase Agreement.** Made as of September 14, 2022. "The SAFE issued to Juniper Seed Fund shall convert at the Initial Closing" (§1.3).
- **3.02 Investors' Rights Agreement.** Made as of September 14, 2022, and executed.
- **3.03 Amendment No. 1 to Investors' Rights Agreement.** Made as of November 2, 2023, and executed. It amends §4.1 by raising the Major Investor threshold, and says "Except as amended hereby, the Agreement remains in full force and effect" (§2).
- **3.04 Amended and Restated Investors' Rights Agreement.** Its header reads "DRAFT 3/1/2025". The "as of" date is blank, the signature lines are blank, and its recitals name the IRA of September 14, 2022 "as amended". It is filed in the Series A folder.

```
# Chronology: Larkspur Bio, Inc. governing and financing documents
As of 2023-11-02 (Amendment No. 1 to the Investors' Rights Agreement). 7 documents; 1 draft or unsigned; 0 adoption unconfirmed; 1 gap.

## Operative today
| Family | Operative instrument | Dated | Read together with | Supersedes |
|---|---|---|---|---|
| Charter | Amended and Restated Certificate of Incorporation | 2022-09-14 | — | Certificate of Incorporation (2020-02-03) |
| Investors' Rights | Investors' Rights Agreement | 2022-09-14 | Amendment No. 1 (2023-11-02): §4.1 | — |

## Chronology
| Date | Instrument | Family | Status | Event | Effect | Round | File |
|---|---|---|---|---|---|---|---|
| 2020-02-03 | Certificate of Incorporation | Charter | Superseded | Original; filed February 3, 2020 (filing line) | Superseded by the A&R Certificate of 2022-09-14 (its preamble) | Formation | 1.01 Certificate of Incorporation.txt |
| 2021-06-10 | SAFE: Juniper Seed Fund | SAFE | Converted | Original; date is the payment date in the text | Converted at the Series A Initial Closing (SPA §1.3); terminated (SAFE §5) | Seed | 2.01 SAFE - Juniper Seed Fund.txt |
| 2022-09-14 | Amended and Restated Certificate of Incorporation | Charter | Operative | Restatement; effective on filing September 14, 2022 | Restates and supersedes the 2020 certificate (preamble) | Series A | 1.02 Amended and Restated Certificate of Incorporation.txt |
| 2022-09-14 | Series A Preferred Stock Purchase Agreement | SPA | Of record | Original; made as of September 14, 2022 | Series A sale; Juniper SAFE converts at the Initial Closing (§1.3) | Series A | 3.01 Series A Preferred Stock Purchase Agreement.txt |
| 2022-09-14 | Investors' Rights Agreement | Investors' Rights | Operative | Original; made as of September 14, 2022; executed | Read with Amendment No. 1 for §4.1 | Series A | 3.02 Investors' Rights Agreement.txt |
| 2023-11-02 | Amendment No. 1 to Investors' Rights Agreement | Investors' Rights | Read with operative | Amendment; made as of November 2, 2023; executed | Amends §4.1, Major Investor threshold (§1); rest of the IRA continues (§2) | — | 3.03 Amendment No. 1 to Investors' Rights Agreement.txt |
| (2025-03-01, draft header) | Amended and Restated Investors' Rights Agreement (DRAFT) | Investors' Rights | Pending | Draft; "as of" blank; unsigned | Not operative; supersedes nothing. If signed it would restate the IRA as amended (Recitals) | — | 3.04 Amended and Restated Investors' Rights Agreement.txt |

## Pending (drafts and unsigned)
- 3.04 Amended and Restated Investors' Rights Agreement: a draft (header, blank date and signatures). Until it is signed, the 2022 IRA read with Amendment No. 1 governs. It is filed in the Series A folder, but nothing in it ties it to Series A.

## Side letters and party-specific instruments
None in the set.

## Gaps and flags
- Schedules: the IRA's Schedule A (Investors) is not in the set, so the parties and their holdings cannot be confirmed.
- The SAFE conversion rests on SPA §1.3 alone. No conversion notice or stock ledger is in the set.
```

Points the example turns on: the 2020 certificate is superseded by the restatement, not amended by it. The amendment is read with the IRA, not in place of it. The draft restatement supersedes nothing, even though its title says "Amended and Restated". The SAFE is "Converted" on the strength of the SPA clause, with the missing notice flagged.
