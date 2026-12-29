# Editorial log: Appendix F, Possible Upcoming Changes

## Pass: waitForToolsUntil (27 November 2026)

Appendix F is not superseded. On 27 November 2026 pull request #375 was still open. `ToolManager` still declares `waitForToolsUntil(Promise<any> promise)`. Listing F.1 still matches the explainer’s first `Tool` block. The rest of the explainer was not re-audited. Sources and the listing ledger: `editorial/fidelity-ledger-wait-for-tools-until.md`.

## December 2026 actualization (23 December 2026)

Rewritten as landed vs not landed: `toolManager`, `naturalLanguageProperties`, generic opt-in, `tool.execute()` string return, `exposedTo` default, `TypeError`, PR #429 landed; Window discovery, rename, workers, composed sets, declarative return not landed. Note `appf-dec` added.

Text edits only. Nothing was run, built or tested from the cloned repositories in this pass (execution-risk block, recorded in `VALIDATION.md`). December claims are dated and sourced in the chapter notes. Shared evidence: `editorial/fidelity-ledger-dec-2026.md`.

## Verification hedge update (23 December 2026)

Hedges updated after the 23 December 2026 verification runs. Generic-tool path exercised against a `toolManager` mock. No Chrome 159, Chrome 160 or `toolManager` build was run. JavaScript-value return remains announced intent, not verified in a build. Shared evidence: `editorial/fidelity-ledger-dec-2026.md` and `VALIDATION.md`.

## Specified-API rewrite (30 December 2026)

Rewritten to teach the specified API first (`window.toolManager.registerTool(tool)`, `naturalLanguageProperties`, enum hints, `ToolSource`, `tool.execute()` JSON value), with the trial API in Chrome and Edge as the transition bridged by Listing 5.3's helper. One specification, breaking-renamed before shipping. Status checked 30 December 2026: origin trials in Chrome and Edge, targeting Chrome 162. Evidence: `editorial/fidelity-ledger-specified-api.md`. Dated Chromium 156 observations keep their dates; listings changed in this pass are pending demos-repository sync and retest (see VALIDATION.md).
