# Worked examples: Document Coverage Audit

Both examples use the same fictional 63-document data room (Project Lantern, ten top-level folders). The documents, companies and figures are invented.

## Example 1: with a question, in the same turn

The user started the workflow with: "Which executives are entitled to change-of-control payments?" and wrote: "Expected: the 05 Employment folder."

This turn's tool calls:

1. A search across the project for "severance" returned excerpts of 5.03 Employment Agreement - CFO and 5.06 Collective Bargaining Agreement - Local 412.
2. Full reads of 5.02 Employment Agreement - CEO and 5.03 Employment Agreement - CFO.
3. A search inside 5.07 Retention Bonus Letters for "change in control", which returned one passage.

The answer: "The CEO and CFO both have double-trigger severance on a change of control under the Employment Agreement - CEO and the Employment Agreement - CFO. The Retention Bonus Letters add stay bonuses payable at closing."

The answer names the Retention Bonus Letters, but only a search inside them ran, so they get `!`. The collective bargaining agreement only came up as an excerpt, so it gets `○`. The reply is the answer followed by:

## Coverage
Evidence: this turn's tool calls.
Opened 2 of 63 · named and opened 2 · named, never opened 1 · searched within 0 · matched a search only 1

```text
01 Corporate                     ⬜⬜⬜⬜⬜⬜⬜
02 Financial                     ⬜⬜⬜⬜⬜
03 Material Contracts            ⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜
04 Intellectual Property         ⬜⬜⬜⬜⬜
05 Employment                    ⬜🟩🟩⬜⬜🟪🟥
06 Litigation                    ⬜⬜⬜⬜⬜⬜
07 Real Estate                   ⬜⬜⬜⬜⬜
08 Regulatory and Environmental  ⬜⬜⬜⬜⬜⬜⬜
09 Insurance                     ⬜⬜⬜⬜
10 Tax                           ⬜⬜⬜⬜
```
🟩 named and opened · 🟦 opened · 🟨 searched within · 🟪 matched a search · ⬜ not touched · 🟥 named, never opened

`■` named and opened · `●` opened · `◐` searched within · `○` matched a search · `·` not touched · `!` named, never opened

```text
· 01 Corporate/  (7 documents, none touched)
· 02 Financial/  (5 documents, none touched)
· 03 Material Contracts/  (13 documents, none touched)
· 04 Intellectual Property/  (5 documents, none touched)
05 Employment/
  · 5.01 Employee Census.txt
  ■ 5.02 Employment Agreement - CEO.txt
  ■ 5.03 Employment Agreement - CFO.txt
  · 5.04 Employee Handbook.txt
  · 5.05 2019 Equity Incentive Plan.txt
  ○ 5.06 Collective Bargaining Agreement - Local 412.txt
  ! 5.07 Retention Bonus Letters.txt
· 06 Litigation/  (6 documents, none touched)
· 07 Real Estate/  (5 documents, none touched)
· 08 Regulatory and Environmental/  (7 documents, none touched)
· 09 Insurance/  (4 documents, none touched)
· 10 Tax/  (4 documents, none touched)
```

### Named in the answer, never opened
- 5.07 Retention Bonus Letters.txt: searched within only

### Expected, not opened
- 5.01 Employee Census.txt: not touched
- 5.04 Employee Handbook.txt: not touched
- 5.05 2019 Equity Incentive Plan.txt: not touched
- 5.06 Collective Bargaining Agreement - Local 412.txt: matched a search
- 5.07 Retention Bonus Letters.txt: searched within only

The answer relies on 5.07 Retention Bonus Letters.txt without having read it: only one passage from a search inside it was seen, so check its terms before relying on the stay-bonus statement. Of the expected 05 Employment folder, five documents were not opened, including the 2019 Equity Incentive Plan. 61 of the project's 63 documents were not opened.

## Example 2: on the previous answer, in the next turn

The previous answer, to "What tax exposures does the company have?", was: "The main exposure is the Ohio sales and use tax assessment in the Sales and Use Tax Audit - Ohio. The State Nexus Study identifies filing obligations in three further states, and the Federal Income Tax Returns 2022-2024 show no open federal issues."

The user then started the workflow with: "Audit that answer against the whole 10 Tax folder." Their message began with the application's record:

```
[Application record of the tool calls that ran in your previous turn. Not typed by the user.]
- read_document → doc-59 ("10.01 Federal Income Tax Returns 2022-2024.txt")
- read_document → doc-61 ("10.03 Sales and Use Tax Audit - Ohio.txt")
```

The previous turn also ran a project search, but the record does not show searches, so the report uses no search marks. The answer names 10.02 State Nexus Study, which no read in the record covers, so it gets `!` even though the answer describes what the study says. The whole reply:

## Coverage
Evidence: the application's record of the previous turn's tool calls (full reads only; searches were not recorded).
Opened 2 of 63 · named and opened 2 · named, never opened 1 · searches not recorded

```text
01 Corporate                     ⬜⬜⬜⬜⬜⬜⬜
02 Financial                     ⬜⬜⬜⬜⬜
03 Material Contracts            ⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜
04 Intellectual Property         ⬜⬜⬜⬜⬜
05 Employment                    ⬜⬜⬜⬜⬜⬜⬜
06 Litigation                    ⬜⬜⬜⬜⬜⬜
07 Real Estate                   ⬜⬜⬜⬜⬜
08 Regulatory and Environmental  ⬜⬜⬜⬜⬜⬜⬜
09 Insurance                     ⬜⬜⬜⬜
10 Tax                           🟩🟥🟩⬜
```
🟩 named and opened · 🟦 opened · ⬜ not opened · 🟥 named, never opened

`■` named and opened · `●` opened · `◐` searched within · `○` matched a search · `·` not touched · `!` named, never opened

```text
· 01 Corporate/  (7 documents, none touched)
· 02 Financial/  (5 documents, none touched)
· 03 Material Contracts/  (13 documents, none touched)
· 04 Intellectual Property/  (5 documents, none touched)
· 05 Employment/  (7 documents, none touched)
· 06 Litigation/  (6 documents, none touched)
· 07 Real Estate/  (5 documents, none touched)
· 08 Regulatory and Environmental/  (7 documents, none touched)
· 09 Insurance/  (4 documents, none touched)
10 Tax/
  ■ 10.01 Federal Income Tax Returns 2022-2024.txt
  ! 10.02 State Nexus Study.txt
  ■ 10.03 Sales and Use Tax Audit - Ohio.txt
  · 10.04 Transfer Pricing Memo.txt
```

### Named in the answer, never opened
- 10.02 State Nexus Study.txt: not touched

### Expected, not opened
- 10.02 State Nexus Study.txt: not touched
- 10.04 Transfer Pricing Memo.txt: not touched

The answer states what 10.02 State Nexus Study.txt identifies, but the record shows no read of it; check it before relying on the three-state filing point. Of the expected 10 Tax folder, 10.02 State Nexus Study.txt and 10.04 Transfer Pricing Memo.txt were not opened. 61 of the project's 63 documents were not opened; searches in that turn were not recorded.
