# Editorial log — Appendix A: API Quick Reference

the editor, 2 November 2026. Old: 3,981 words (Oct 15 text in book/manuscript). New: about 5,260 words (IDL listing unchanged; growth is the new Section A.9, the #361 box and the two-sided opt-in paragraph).

## Pass 1 — voice draft
- Intro rewritten in first person as the author ("the page I keep open while I write tool code"), with the validation stamp split into two short paragraphs: what was checked (27 Oct draft, identical IDL) and how it was tested (Chromium 156.0.8078.4, 25/25 re-run 2 Nov).
- Reference sentences kept terse (it is a reference appendix), but semicolon chains split into short sentences, "Please note:", "To be precise:", "I treat the two names as one family" added where Maxim's voice fits without padding.
- No anecdotes added. The only first-person claims are the author's own testing and judgement.

## Pass 2 — substantive edit (professional-writing-editor)
- Structure: A.1–A.8 kept (they map 1:1 to chapters). New A.9 "Proposals that would change this page" (Table A.9) so readers know which open PRs would invalidate which table. Summary moved to A.10 and extended by two bullets.
- Added a "Still in flux: which column is right" box under Table A.5 for issue #361 (editor ruling 26 Oct).
- A.6 gained one paragraph naming the spec's new two-sided opt-in section, replacing the first edition's implicit reliance on the old TODO.
- Listing labels converted to the house format (`**Listing A.1** `path` — title`).
- Slop check: no triads added, no "it's worth noting", no summary-style section endings except the Summary section itself.

## Pass 3 — voice recheck + fidelity check
Every number, API name, URL and claim of the Oct 15 text was kept, corrected or deliberately updated:
- Corrected: spec date 15 Oct → 27 Oct 2026 (IDL unchanged), editor count 3 → 4, issues #224/#234 status date 15 Oct → 2 Nov (still open), Table A.7 caption date.
- Added with sources: Chrome 153 (unregister without cancel), Chrome 155 (JSON-string input deprecated), Chrome 156 (`debugging`, no `window.ontool*`), `executeTool()` null on navigation, #361 ruling, PR #326 two-sided opt-in, PR #334 hints text, PR #350 explainer fix, Chrome 156 stable / 157 date, open PRs #348/#254/#204/#355/#358.
- Kept verbatim: Listing A.1 (byte-identical to the 27 Oct IDL index after normalising whitespace), Listing A.2, Tables A.1–A.8 cells (wording-only edits to remove semicolons), every error message string quoted from Chromium.
- Removed: nothing technical. The phrase "Chromium 156’s trial still ships it" became "Chromium 156 still ships it behind the same flag" (more precise).
- Self-checks: 0 placeholders, 0 semicolons in prose/tables/footnotes, 0 raw HTML, footnotes all defined and used, listings byte-identical to demo files.

## Pass: serious technical prose (22 November 2026)

Register override: professional developer book. Blog scaffolding and named fictional people reduced. Protected spans unchanged.

- Point: Reference appendix. The IDL, tables, and tested behaviour were left alone. Only sentences that were blog scaffolding or taste-based first person changed.
- What changed (voice/register), with one before/after pair if you changed the opening: Before: “This is the page I keep open while I write tool code, and I hope it earns the same place on your second screen. It collects the whole WebMCP surface in one spot.” After: “This appendix collects the whole WebMCP surface in one spot.” Also removed “The good news first:”, “Please note:” before the in-flight-call limit, and the filler “please” before “don’t parse them.”
- Generalized: None.
- Kept on purpose: “I re-ran all 25”, “I tested all of them”, “I treat the two names as one family”, and “I list them because”. Footnote checks (“I compared”, “I couldn’t check”) were not edited. No Lars, Kari, or Jonas in this file.
- Flags (gaps, unsupported claims, likely factual problems). Write "None" if none. The fidelity checker reports one missing quote on this file, and it reported the same quote before this pass. The baseline string jumps from the A.4 heading to “Runs a tool” by skipping the `executeTool` code fence. The fence is still in the file. It was not restored by deleting the fence. Separately, this appendix treats pull request #254 (`outputSchema`) as merged on 2 November 2026. Chapter 15’s charter paragraph and summary, and Appendix D’s still-in-flux note, still call #254 an open pull request. Not corrected here.

## Pass: waitForToolsUntil (27 November 2026)

Appendix A’s IDL is the 24 November 2026 index, including `waitForToolsUntil`. New Section A.3. Old sections A.3–A.10 are now A.4–A.11. The method throws. Those throws were not in the Chromium 156 probes. Sources and the listing ledger: `editorial/fidelity-ledger-wait-for-tools-until.md`.

## Follow-up: listing roles (27 November 2026)

Section A.3 no longer cites Listing 5.7 and Listing 10.12 as the same call. Listing 5.7 is the rollback inside the promise. Listing 10.12 leaves a successful registration in place. The same paragraph says Listings 5.7, 10.12 and 17.2 catch the synchronous `InvalidStateError` or `NotAllowedError`. The IDL excerpt and the numbered steps are unchanged. Not run in a browser.

## December 2026 actualization (23 December 2026)

Dual-shape reference: Listing A.1 spec IDL through PR #429, new Table A.0, updated tables, execution feature-detect. Note `appa-dec` added. Declarative event home under `toolManager` undefined.

Text edits only. Nothing was run, built or tested from the cloned repositories in this pass (execution-risk block, recorded in `VALIDATION.md`). December claims are dated and sourced in the chapter notes. Shared evidence: `editorial/fidelity-ledger-dec-2026.md`.

## Verification hedge update (23 December 2026)

Hedges updated after the 23 December 2026 verification runs. Suite re-ran on Chromium 156, 26 checks passed, flat shape. Error-table row for missing `naturalLanguageProperties` fields now separates the untested browser Web IDL conversion from the helper's mock-exercised `TypeError`. Other not-tested rows, the JavaScript-value return and the draft date stamp hedges unchanged. Shared evidence: `editorial/fidelity-ledger-dec-2026.md` and `VALIDATION.md`.

## Specified-API rewrite (30 December 2026)

Rewritten to teach the specified API first (`window.toolManager.registerTool(tool)`, `naturalLanguageProperties`, enum hints, `ToolSource`, `tool.execute()` JSON value), with the trial API in Chrome and Edge as the transition bridged by Listing 5.3's helper. One specification, breaking-renamed before shipping. Status checked 30 December 2026: origin trials in Chrome and Edge, targeting Chrome 162. Evidence: `editorial/fidelity-ledger-specified-api.md`. Dated Chromium 156 observations keep their dates; listings changed in this pass are pending demos-repository sync and retest (see VALIDATION.md).

- 2026-12-30 (v3.3.1 listings reconciliation): listings in this chapter reconciled byte-identical with the demos repository (41 mismatches across the book; specified tool form through the Listing 5.3 helper where the book was ahead, demo's specified-first transition code where the demo was ahead, flat trial form kept only for trial-API framework packages). No new claims; sources unchanged (fidelity-ledger-specified-api.md, checked 2026-12-30).
