# Editorial log: Appendix E, From RegisteredTool to Tool

## Pass: waitForToolsUntil (27 November 2026)

Appendix E section E.4 separates Chrome 160.0.8173.0 (`Tool`) from 160.0.8185.0 (`waitForToolsUntil`). No Chrome 160 probe. Sources and the listing ledger: `editorial/fidelity-ledger-wait-for-tools-until.md`.

## December 2026 actualization (23 December 2026)

Tool identity plus `tool.execute()`, stale-tool failure in both shapes, generic reads, wait home, Chrome 160 early stable. Listing E.1 fence unchanged, execution snippet added. Note `appe-dec` added.

Text edits only. Nothing was run, built or tested from the cloned repositories in this pass (execution-risk block, recorded in `VALIDATION.md`). December claims are dated and sourced in the chapter notes. Shared evidence: `editorial/fidelity-ledger-dec-2026.md`.

## Verification hedge update (23 December 2026)

Hedges updated after the 23 December 2026 verification runs. Suite re-ran on Chromium 156 and passed. `tool.execute()` exercised against a `toolManager` mock, resolving to a JSON string. Not re-run on Chrome 159, Chrome 160 or any `toolManager` build. JavaScript-value return hedge unchanged. Shared evidence: `editorial/fidelity-ledger-dec-2026.md` and `VALIDATION.md`.
