# Editorial log: 17-the-road-ahead.md

the editor, v2 rewrite, 2 November 2026. Same voice target as Chapter 16.

## Pass 1: structure and facts
- Re-dated every status to 2 November 2026 and the 27 October draft. Removed the “opened and closed the day before this chapter was written” phrasing for #344 and gave dates instead.
- §6.3.4 is no longer a TODO: PR #326 merged on 27 October. Rewrote that paragraph around the spec’s own words (“only visible to and executable by” same-origin documents, three gates). Updated Table 17.1, the summary and the note.
- Added the #92 required-or-optional schema debate, kenchris’s notes on #254 and #41, Sagar’s `*` comment on #317, Beaufort’s follow-ups on #344 and #332, the new elicitation proposal (#165) and the #204 hand-over, harness feedback on #255, the 30 October #236 discussion, the TAG’s 26 October early comment, and the late-October charter discussion (strategy#576, charter-drafts#901).
- Named people where the source names them and the role matters (François Beaufort, Mark Foltz, Samuel Dallstream, Johann Hofmann, Khushal Sagar, Benjamin VanderSloot, Ilya Grigorik). The TAG comment is attributed to the TAG because the individual author was not confirmed.
- Added a “Asking the user mid-call” row to Table 17.1.
- Checklist: added item 3 (register all or nothing, Chrome’s best practice) and folded version recording from the build-tools guide into the probe item. Now 12 items.
- Listing 17.2 (`adapter.js`) now rolls back a failed batch with `AbortSignal.any`. The demo gained a rollback test, so the suite has 14 checks per mode (was 13), all passing in mock and Chromium 156 modes on 2 November.
- house formats: bold table caption, `**Listing N.M** \`path\` — title` labels, em-dash figure captions, `**Still in flux:**` callouts.

## Pass 2: voice
- First person for the author’s probes and opinions (“I tried it”, “My probe”, “I agree with him”), questions in “Closing the book”, short sentences. Removed every prose semicolon and kept em dashes to 8 in body text.
- Softened none of the facts. Where a status is an estimate (charter refinement end), it is phrased as the W3C team’s estimate.

## Pass 3: proof and checks
- Notes ch17-1 to ch17-38 all defined and cited, dated to 2 November readings. Fixed the v1 note that attributed Chrome’s shipping plan to “the author” of PR #338 (it was Beaufort’s comment). Removed semicolons from notes too.
- Listings embedded byte for byte from `demos-new/chapters/17-the-road-ahead/src/`, checked by the demo’s listing test (passed).
- Grep: no placeholders, no “coming soon”, zero prose semicolons.
- Length: about 8,400 words with listings and notes, against 7,308 in v1, mostly the October developments and one new checklist item.

## After the validation notes were final
- Added PR #348 (`Tool` interface), the §6.2 text from PR #334 that points to the Agentic Web WG, and the #361 serialisation ruling (checklist item 9). Notes ch17-39 to ch17-41.

## Pass: serious technical prose (22 November 2026)

Register override: professional developer book. Blog scaffolding and named fictional people reduced. Protected spans unchanged.

- Point: The chapter is still a map of open WebMCP questions as of 2 November 2026, plus a small adapter so Trailhead’s bets survive the answers. The first-release question stays. The named people do not.
- What changed (voice/register), with one before/after pair if you changed the opening:
  - Before: “Jonas has stopped getting paged about the adapter. Kari has wiped the whiteboard and written a new question: *What are we betting on, and what happens if we lose the bet?* I like that question as an ending for a book about a draft.”
  - After: “the front-end lead has stopped getting paged about the adapter. The product lead’s new question is: *What are we betting on, and what happens if we lose the bet?*” The “I like that question” sentence is gone. The next sentence still says the previous chapters were checked on a particular day and that both the spec and the browser will move.
  - Heading renamed to “The question after the first release”.
  - “I’ve sorted” / “what I would do about it now” is now “It groups the questions into five” and “a practical response now”.
  - “a rule I’d follow anyway” is now “keeping tools thin anyway”. “In production I would use a full validator” is now “In production, use a full validator.”
  - “and I agree with him” removed. Beaufort’s “_still_ confusing” quotation and footnote stay on that sentence.
  - Closing: “Lars” is “a customer”. “I’ve tried to be honest in this chapter about how open they are” is now “this chapter leaves them open.”
- Generalized: Kari and Jonas to “the product lead” and “the front-end lead”. Lars, in the closing only, to “a customer”. The tent, the price slider, and the screenshot after every nudge stay.
- Kept on purpose: origin-trial release, measurement wrapper, paging about the adapter, three weeks after the Monday meeting, the betting question, Figure 17.1’s five groups, the 2 November 2026 state of play, three futures, the checklist, and the three listings. “I” for checks: “the draft I read”, “I tried it”, “My expectation”, “My probe”, “In my tests”. Code fences, Table 17.1, both figures, and all footnotes untouched.
- Flags: The author’s agreement with Beaufort is no longer stated. The quotation remains Beaufort’s. The practical lesson (idempotent consequential tools, check the signal before each irreversible step) is unchanged. “This chapter leaves them open” replaces a personal honesty pledge. It does not close or newly settle any question in the chapter.

## Reconciliation (22 November 2026)

The claim that the demo validates every `run()` result against the printed `outputSchema` now states what the listing shows: the printed schema requires `products`, and Listing 17.2’s `{ status: 'error', code: 'INVALID_ARGUMENT', message }` would not validate against it. The code was not changed. The companion demo’s broader schema is a flag for the author, not a new description of the listing.

## Pass: waitForToolsUntil (27 November 2026)

Chapter 17 adds a table row, checklist item, and passes the batch promise from Listing 17.2 to `waitForToolsUntil?.()`, including the rollback abort. Listing 17.3 records the method. The printed 2 November JSON does not include that field. Figure 17.1 was not redrawn. Sources and the listing ledger: `editorial/fidelity-ledger-wait-for-tools-until.md`.

## Follow-up: synchronous throw (27 November 2026)

Listing 17.2’s `registerCatalog` wraps `waitForToolsUntil?.()` in `try` and catches `InvalidStateError` and `NotAllowedError`. `return done` stays outside that `try`. `registerBatch`, including its rollback `catch`, is unchanged. Listing 17.1’s schema was not edited. The fourteen checks were not re-run. The exact `registerCatalog` text is in `editorial/fidelity-ledger-wait-for-tools-until.md`.

## December 2026 actualization (23 December 2026)

Text edits only. No code, build or test was run from the cloned repositories in this pass (execution-risk block, recorded in VALIDATION.md). Listings and figures are unchanged. Table 17.1's output-schema and generic-call rows were updated.

- Francesco Marinoni Moretto's December feedback, points 5 and 6, applied after checking each against its primary source on 23 December 2026. Point 5: the Article 8(2) quotation gains its antecedent and his name, with the EUR-Lex reference in note ch17-35. Point 6: the charter refinement estimate is replaced by Advisory Committee review from 10 December 2026 with public comments until 15 January 2027, in the text, the summary and note ch17-34. The normative deliverable is now named as Site Capabilities for Agents with WebMCP as its initial input, and Agent Identity and Agent Delegation as tentative deliverables.
- Road-ahead update from the December readings: the generic direction is specification text after pull requests #416, #417 and #420 (`window.toolManager`, `naturalLanguageProperties`, `tool.execute()`), while Chrome's trial documentation still teaches the flat shape. The chapter teaches both behind one adapter and says the December shape was read, not run. New note ch17-43 pins the text by pull request #429 and read date because the draft date stamp was not verified. Mozilla's move to positive on 16 December 2026 replaces the neutral status, with the limit that a position is not a shipping decision. Chrome 159 stable and Chrome 160 early stable are dated. The reported origin-trial extension is not asserted, because the registration page could not be read in this pass.
- Checklist items 2 and 5 now cover the dual shape and the `outputSchema` an agent-visible tool needs inside `naturalLanguageProperties`. Listing 17.2 itself was not edited in this cluster, so its registration code still shows the Chrome shape. Reconciling the listing and its demo with the dual-shape adapter is flagged for the coordinator.
- Voice: serious technical prose register kept. No semicolons added to prose. The 2 November 2026 state of play and the Chromium 156 probe results keep their original dates.

## Verification hedge update (23 December 2026)

Hedges updated after the 23 December 2026 verification runs. Adapter (Listing 17.2) and probe (Listing 17.3) re-ran on Chromium 156 and the suite passed. The probe reported `waitForToolsUntil: false` in that build. Spec shape exercised against a `toolManager` mock only, not in a browser. Listing 17.2's code comments still say the December text was not run in that pass. Changing them needs the demos file changed with the listing, so they were left and flagged. Draft date stamp and origin-trial extension hedges unchanged. Shared evidence: `editorial/fidelity-ledger-dec-2026.md` and `VALIDATION.md`.

## Specified-API rewrite (30 December 2026)

Rewritten to teach the specified API first (`window.toolManager.registerTool(tool)`, `naturalLanguageProperties`, enum hints, `ToolSource`, `tool.execute()` JSON value), with the trial API in Chrome and Edge as the transition bridged by Listing 5.3's helper. One specification, breaking-renamed before shipping. Status checked 30 December 2026: origin trials in Chrome and Edge, targeting Chrome 162. Evidence: `editorial/fidelity-ledger-specified-api.md`. Dated Chromium 156 observations keep their dates; listings changed in this pass are pending demos-repository sync and retest (see VALIDATION.md).

- 2026-12-30 (v3.3.1 listings reconciliation): listings in this chapter reconciled byte-identical with the demos repository (41 mismatches across the book; specified tool form through the Listing 5.3 helper where the book was ahead, demo's specified-first transition code where the demo was ahead, flat trial form kept only for trial-API framework packages). No new claims; sources unchanged (fidelity-ledger-specified-api.md, checked 2026-12-30).
