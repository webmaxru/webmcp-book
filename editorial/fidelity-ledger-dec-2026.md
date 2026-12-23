# Fidelity ledger: December 2026 actualization (23 December 2026)

Shared evidence note for Chapters 1-17 and Appendices A-F. Each chapter and
appendix also has a dated entry in its own `editorial/*-editorial-log.md`.
Chapters 16 and 17 keep their `editorial/fidelity/16-*.md` and
`editorial/fidelity/17-*.md` entries from the same pass. This ledger is the
common record, so the per-chapter logs stay short.

## What changed

- Dual-shape teaching throughout. Chrome's trial shape (flat tools on
  `document.modelContext`, Chrome 159 stable 8 December 2026, Chrome 160
  early stable 9 December 2026, full stable 5 January 2027) is the runnable
  shape today. The spec shape (`window.toolManager`,
  `naturalLanguageProperties`, `tool.execute()` returning
  `Promise<DOMString>`) is current spec text through pull request #429
  (22 December 2026), accessed 23 December 2026, behind an experimental
  `WebMCPv2` flag in Chromium. No Chrome stable or trial build shipping
  `window.toolManager` was verified.
- One helper policy, reconciled 23 December 2026: `registerAgentTool()`,
  flat tool definition, feature-detect `window.toolManager` first, regroup
  `title`/`description`/`inputSchema`/`outputSchema`/`annotations` under
  `naturalLanguageProperties`, fall back to the flat shape, and throw if
  `description`, `inputSchema` or `outputSchema` is missing. No schema is
  synthesized (Chapter 11). Generic tools register directly without
  `naturalLanguageProperties`.
- Francesco Marinoni Moretto's December feedback, points 1-6, in Chapters
  16 and 17, plus the Shopify `navigate_checkout` and charter
  Site Capabilities for Agents updates found in the same readings.
- Version 3.2.0, Third edition, December 2026. `tools/book.json`
  `chrome_version` 156 and `spec_date` 27 October 2026 kept, because 156 is
  the only tested browser and the December draft date stamp was not
  primary-verified. Raising either pin would imply a run that did not happen.

## Sources

Read or re-read for this pass, with read dates in the chapter notes and in
`VALIDATION.md`: WebMCP spec text and pull requests #404, #410, #416, #417,
#420 and #429; Chrome WebMCP updates, imperative and declarative pages;
Shopify Checkout WebMCP; UCP AP2 page; EUR-Lex Directive 2011/83/EU
Article 8(2); W3C public-new-work message of 10 December 2026 and the
proposed Agentic Web charter; Francesco Marinoni Moretto's feedback of
22 December 2026. Secondary chronologies are labelled as such where used.

## Not verified, not run

- Text edits only. The cloned book and demos repositories failed the
  execution-risk check, so no code, build, lint, listing check or demo test
  was run from the clones in this pass, and no git operation was performed
  in them. December listings are unverified by execution.
- Origin-trial extension to Chrome 166 / 25 May 2027 and the ship-before-166
  plan are reported, not primary-verified, and are hedged in the text.
- The December spec draft date stamp was not in the extracted header. The
  text pins the spec by pull request #429 and access date instead.
- Chromium 156 observations and November 2026 checks are preserved as dated
  history. Figures were not redrawn; captions say where December is not drawn.
- Listing and demo byte identity is broken until the demos sync and a run
  land. Appendix C states the caveat. A `toolManager`-shape mock does not
  exist yet, so spec-shape paths are untested by construction.

## Verification update (23 December 2026)

The author approved sandbox execution on 23 December 2026, after the
text-only actualization recorded above. The "Not verified, not run" section
above is the record of that pass. What changed after it:

- Book: manuscript lint clean (0 findings), 95 of 95 repository tests pass,
  full build exit 0 with zero warnings. Site 33 pages, EPUB 9,802,840 bytes,
  PDF 642 pages, version 3.2.0, "Third edition, December 2026". Word count
  204,289. EPUBCheck was not run (no Java in the sandbox). CI will run it.
- Demos: all 20 projects green on Chromium 156.0.8078.4 (npm test, plus
  test:chrome and typecheck where present). Not Chrome 159, 160 or 161.
- Listing byte identity restored and checked: 106 of 106 path-labelled
  listings identical to their demo files. Listing 6.1's label is the IDL
  name `ToolAnnotations`, not a path. Sync direction was book to demo.
- Spec shape: a new `toolManager` mock (`fjord-table/dev/tool-manager-mock.js`)
  and test prove `registerAgentTool()` regroups under
  `naturalLanguageProperties`, throws `TypeError` on a missing `description`,
  `inputSchema` or `outputSchema`, registers generic tools, and that
  `tool.execute()` and `executeDiscoveredTool()` resolve to JSON strings.
  Mock coverage only. No Chrome build shipping `window.toolManager` was
  verified, and the spec shape in a real browser is still unproven.
- Prose hedges updated to match, chapter by chapter, in the same pass.
  Hedges kept where the evidence did not move: origin-trial extension to
  Chrome 166 and 25 May 2027 with ship-before-166 (second-hand), the
  December draft date stamp, Chrome 159 and 160 behaviour, declarative
  `tooltitle`, framework and `webmcp-types` December state beyond the
  typechecks, and figures not redrawn.
- Flags for the author, not fixed in prose: Chapter 5 credits Listing 5.3
  with a `waitForToolsUntil` helper the printed file does not export.
  Listings 11.4 and 16.4 stay flat without `outputSchema`. Listing 17.2's
  code comments still say the December text was not run in that pass.
  Updating them is a listing edit and needs the demos file changed with it.

- 3.2.2: Francesco Marinoni Moretto credited as technical reviewer (Chapters 16 and 17) with supplied biography; UCP `webmcp` transport enum merge and draft binding recorded evidence-graded (merged name observed, binding/mid-January plan documented, Article 8(2) proposal not adopted).
