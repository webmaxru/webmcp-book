# Editorial log — Appendix B: Glossary

the editor, 2 November 2026. Targeted edit as planned (a glossary is reference text, so no voice rewrite of 158 definitions). Old: about 7,100 words. New: about 7,400 words (two new entries).

## Pass 1 — voice draft
- Intro: first person for the re-check ("I checked every entry again against the 27 October 2026 draft"). Definitions stay neutral reference prose.

## Pass 2 — substantive edit
- New entries: `use-webmcp-tool`, two-sided opt-in.
- Extended entries: `outputSchema` (#254), RegisteredTool (#348), `requestUserInteraction()` (#204 as PR, requestUserInput modes), `usewebmcp` (Chrome's pointer change), `debugging` (Chrome 156), TAG (26 Oct comment), TPAC (past tense).
- Dates moved to 27 Oct draft / 2 Nov checks where re-verified.
- house compliance: 30+ semicolons removed. Chapter pointers "*Chapter 5; Chapter 6; Appendix A.*" became "*Chapter 5, Chapter 6 and Appendix A.*", and prose semicolons became full stops (each checked for sense).

## Pass 3 — fidelity
- Kept: all 158 original terms and B.2 running examples, all footnotes appb-1…31 (five updated with re-read dates).
- Corrected: #204 described as an issue → it is a pull request.
- Added footnotes appb-32 (open PRs), appb-33 (Imperative API page), appb-34 (spec §6.3.4).
- Removed: nothing.
- Self-check: 0 placeholders, 0 semicolons outside code, 0 raw HTML, footnotes all defined and used.

## Pass: serious technical prose (22 November 2026)

Register override: professional developer book. Blog scaffolding and named fictional people reduced. Protected spans unchanged.

- Point: The glossary stays a reference. Section B.2 no longer defines fictional people who have been removed from the chapters this pass was allowed to edit.
- What changed (voice/register), with one before/after pair if you changed the opening:
  - Before: “Section B.2 covers the book’s running examples and the people in them.”
  - After: “Section B.2 covers the book’s running examples.”
  - Deleted the B.2 entries **Kari** and **Lars** only. No other entry was rewritten.
- Generalized: nothing inside a surviving definition. The two deleted entries were the character definitions.
- Kept on purpose: every B.1 term, Fjord Table, Helpdesk Widget, Ledgerly, Supportly, Test Agent, Trailhead, and “I checked every entry again against the 27 October 2026 draft”. Footnotes untouched. No renumbering.
- Flags: None. Lars remains a Chapter 1 character outside this assignment. The glossary no longer defines him, per the contract, so a reader of Chapter 1 will not find a B.2 entry. Jonas was never an entry.

## Pass: waitForToolsUntil (27 November 2026)

`ModelContext` has four methods. New entries: tools ready and `waitForToolsUntil()`. The flux note says the draft date is 24 November 2026 and that pull request #375 was still open on 27 November. Sources and the listing ledger: `editorial/fidelity-ledger-wait-for-tools-until.md`.

## December 2026 actualization (23 December 2026)

New `window.toolManager`/`ToolManager`, `naturalLanguageProperties`, generic tool and dual-shape helper entries; related entries updated. Reconciliation 23 Dec: helper entry states the throw/no-synthesis policy. Note `appb-dec` added.

Text edits only. Nothing was run, built or tested from the cloned repositories in this pass (execution-risk block, recorded in `VALIDATION.md`). December claims are dated and sourced in the chapter notes. Shared evidence: `editorial/fidelity-ledger-dec-2026.md`.

## Verification hedge update (23 December 2026)

Hedge updated after the 23 December 2026 verification runs. The `ToolManager` entry now records the mock-exercised regrouping next to the unchanged no-Chrome-build-verified hedge. Origin-trial dates remain not primary-verified. Shared evidence: `editorial/fidelity-ledger-dec-2026.md` and `VALIDATION.md`.

## Specified-API rewrite (30 December 2026)

Rewritten to teach the specified API first (`window.toolManager.registerTool(tool)`, `naturalLanguageProperties`, enum hints, `ToolSource`, `tool.execute()` JSON value), with the trial API in Chrome and Edge as the transition bridged by Listing 5.3's helper. One specification, breaking-renamed before shipping. Status checked 30 December 2026: origin trials in Chrome and Edge, targeting Chrome 162. Evidence: `editorial/fidelity-ledger-specified-api.md`. Dated Chromium 156 observations keep their dates; listings changed in this pass are pending demos-repository sync and retest (see VALIDATION.md).
