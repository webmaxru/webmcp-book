# Editorial log: Chapter 7, "Frames, Origins and Page-Embedded Agents"

Manuscript: `manuscript/07-frames-origins-agents.md`
Figures: `figures/src/figure-7-1.svg`, `figure-7-2.svg` rendered to `manuscript/resources/images/figure-7-1.png`, `figure-7-2.png`
Demo: `chapters/07-frames-origins-agents/` (no code change. Suite re-run 2 Nov 2026 on Chromium 156.0.8078.4: 30 passed, 0 failed)
Validation: VALIDATION.md (45 rows)
Length: 7,953 words (Oct 15) → 9,128 words. Growth is new material: the merged §6.3.4 “Interaction with the Same-Origin Policy” section, the #227 `ModelContextClient` proposal, PR #348 (`Tool` interface) and #349, the post-TPAC second-permissions-policy discussion (#236), the `*` in `exposedTo` comment (#317), Chrome’s content-script note and Kenneth Christiansen’s #74 comment. About 1,200 words.

Materials read before writing: his voice profile, professional-writing-editor/references/slop-patterns.md, the RAAE editorial log and introduction (Book 2), his recent article. the validation notes and the spec draft of 27 October 2026 for every technical claim.

## How the passes ran (honest note)

Same as Chapter 6: one combined rewrite, section by section, with the voice profile and slop list open, then the mechanical checks below on the final file. Not three separate drafts.

## Voice

- Register: technical walkthrough, exploratory in the design note (“is this really a general communication primitive?”) and the API-direction section.
- “I” for the tests and opinions (“My view, for what it’s worth”, “I bet you have seen that happen”), “let’s” for the walkthrough, one “:)” where Archibald’s idea and the #227 worker proposal meet.
- No biographical claims in this chapter.

## Substantive edit

- Fixed an internal inconsistency: the intro said 29 tests, the demo section said 30. The suite has 30 (11 syntax, 1 mock, 17 Chromium, 1 extension). Both now say 30.
- The old “Still in flux: the security section is a TODO” box became a real subsection, “What the specification now says about it”, quoting the merged §6.3.4 (rationale, two-sided opt-in, residual risks). The old anchor `#violation-same-origin-boundaries` no longer exists, the footnote now points to `#interaction-with-same-origin-policy`. The PR #326 quote was replaced by the merged spec wording.
- New subsection “Where the consumer API may be heading” presents #227’s proposal as a proposal, with what would and wouldn’t change for the listings.
- Extensions: added Chrome’s own statement that extensions can use WebMCP through content scripts, and Kenneth Christiansen’s 20 Oct comment that his extension injects into the main world. I report the mismatch with my isolated-world test without inventing an explanation, and say what I didn’t test (origin-trial pages).
- Summary updated: PR #326 removed from the open list, a bullet on §6.3.4 added, #348 added.
- Table 7.3 header re-dated to the 27 October draft, semicolons in its cells replaced by commas.

## Line edit and mechanical checks

- Semicolons in prose: 0. Placeholders: 0 (the old “TODO” wording about the earlier draft rephrased so the file contains no placeholder token). Raw HTML: none.
- Listings: 10 labels in the required format. 7.1–7.3 and 7.5–7.10 byte-identical to the demo files, 7.4 is an IDL excerpt.
- Footnotes: `[^ch07-1]` … `[^ch07-31]`, all defined and referenced (new: ch07-31 for #348/#349. ch07-17 now cites the merged PR #326, ch07-19 the new spec section).
- Quotes re-checked against sources fetched on 2 Nov. One paraphrase of Benjamin VanderSloot’s #236 comment taken out of quotation marks because the original has a typo I did not want to reproduce or silently fix.

## Figures

- 7.1: Ledgerly’s frame tree with the browser agent above it, the widget iframe inside, and the three gates as labelled boxes (embedder, provider, consumer), plus a key line pointing to §6.3.4.
- 7.2: a numbered sequence across User, Ledgerly agent, Browser and Supportly frame, from the user’s request to `SUP-1043`, with the cancel path as a footnote line.

## Demo

- No code change (the IDL and the algorithms the demo exercises are unchanged since 15 Oct).
- README status lines updated to 2 Nov 2026, 30 checks.
- `npm install --no-save playwright@1.64.1`, `node tests/run-tests.mjs`: 30/30. `node_modules` deleted afterwards.

## Pass: serious technical prose (22 November 2026)

Register override: professional developer book. Blog scaffolding and named fictional people reduced. Protected spans unchanged.

- Point: Cross-origin tools reach an agent only when the embedder, the provider and the consumer each opt in, and the kind of agent changes which gates apply.
- What changed (voice/register), with one before/after pair if you changed the opening:
  - Before: “Before the gates, let’s be precise about who is looking.”
  - After: “The gates depend on which kind of agent is looking.”
  - Dropped “In simple words”, the “I bet you have seen that happen” aside, “I will quote it where it belongs”, tutorial “As we saw”, “my own answer”, and the smiley on the worker comparison. “Listing 7.9 is a practical response in code” keeps the limit (it works, and every extension still reinvents the bookkeeping).
- Generalized: The tag-manager aside. The sentence still says a marketing team’s tag manager can add iframes. It no longer suggests the reader has seen that.
- Kept on purpose: “my build” / “I haven’t tested 157 or later”; “Where Chromium and the draft disagree, I say so”; “I recommend reading it in full”; “so I tested it”; “I can’t tell from the comment” and the origin-trial limit; “My answer here is the tool’s owner”; “My view, for what it’s worth”. “by the way” and “Please note one data point that doesn’t match” stay because each sits inside a baseline quote span the fidelity checker requires unchanged.
- Flags (gaps, unsupported claims, likely factual problems). Write "None" if none.
  - `check_fidelity.py` reports the same three missing quote strings as unmodified HEAD. Each string runs across a fenced listing (7.1, 7.2, and 7.6/Table 7.3), so it is not a contiguous substring while the fences stay. Fences (10), tables (3), figures (2) and footnotes (31) match the baseline. No fence was edited.

## Pass: waitForToolsUntil (27 November 2026)

Chapter 7 notes that `waitForToolsUntil()` throws `NotAllowedError` and that `getTools()` does not wait. Listing 7.4 is unchanged. Sources and the listing ledger: `editorial/fidelity-ledger-wait-for-tools-until.md`.

## December 2026 actualization (23 December 2026)

`exposedTo = []`, `tools` policy name unchanged, generic discovery/filtering, execution move to `tool.execute()`. Reconciliation 23 Dec: Listing 7.3 local helper renamed `registerAgentTool()`, throws on missing fields, and its three Supportly tools now declare real `outputSchema` values instead of a synthesized default. Note `ch07-dec` added.

Text edits only. Nothing was run, built or tested from the cloned repositories in this pass (execution-risk block, recorded in `VALIDATION.md`). December claims are dated and sourced in the chapter notes. Shared evidence: `editorial/fidelity-ledger-dec-2026.md`.

## Verification hedge update (23 December 2026)

Hedges updated after the 23 December 2026 verification runs. Suite re-ran on Chromium 156, 31 checks passed, dual-shape edits included in the flat shape. Chrome 159, Chrome 160, `source` equality on Chrome 160, isolated-world `window.toolManager` and the JavaScript-value return remain not tested or not verified. Shared evidence: `editorial/fidelity-ledger-dec-2026.md` and `VALIDATION.md`.

## Specified-API rewrite (30 December 2026)

Rewritten to teach the specified API first (`window.toolManager.registerTool(tool)`, `naturalLanguageProperties`, enum hints, `ToolSource`, `tool.execute()` JSON value), with the trial API in Chrome and Edge as the transition bridged by Listing 5.3's helper. One specification, breaking-renamed before shipping. Status checked 30 December 2026: origin trials in Chrome and Edge, targeting Chrome 162. Evidence: `editorial/fidelity-ledger-specified-api.md`. Dated Chromium 156 observations keep their dates; listings changed in this pass are pending demos-repository sync and retest (see VALIDATION.md).

- 2026-12-30 (v3.3.1 listings reconciliation): listings in this chapter reconciled byte-identical with the demos repository (41 mismatches across the book; specified tool form through the Listing 5.3 helper where the book was ahead, demo's specified-first transition code where the demo was ahead, flat trial form kept only for trial-API framework packages). No new claims; sources unchanged (fidelity-ledger-specified-api.md, checked 2026-12-30).
