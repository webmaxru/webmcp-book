# Fidelity ledger — specified-API rewrite (checked 30 December 2026)

Claims the v3.3.0 rewrite rests on, with sources. Dated browser observations
in the chapters (Chromium 156, trial API) keep their original dates and are
not re-asserted here.

| Claim | Source |
|---|---|
| Specified API: `window.toolManager.registerTool(tool)`, one argument | Draft CG Report dated 24 Dec 2026; repository PR #445 (29 Dec, "matching Chromium's implementation") <https://webmachinelearning.github.io/webmcp/> |
| `naturalLanguageProperties` optional as a whole; `description`/`inputSchema`/`outputSchema` required inside; only tools with it are exposed to the browser agent; generic tools are web-to-web | PR #416 (14 Dec), #417 (16 Dec), #375 generic explainer (2 Dec) |
| Discovery: `new ToolSource(window, { fromOrigins, signal })`, frozen `tools`, `change` event; no `getTools()` in the specification | PR #435 (23 Dec) |
| `tool.execute(input?, options?)` resolves to the JSON value | PR #420 (18 Dec), #426 (23 Dec) |
| Enum annotations `effectHint`/`outputTrustHint`/`audienceHint` | PR #407 (23 Dec) |
| Permissions policy feature `tool-composition` (trial spelling `tools`) | PR #433 (23 Dec) |
| `exposedToOrigins`, `composedUnderAncestorOrigins`, `signal` in the tool dictionary | PR #439 (24 Dec), #445 |
| `toolactivated`/`toolcancel` removed from the specification | PR #438 (23 Dec) |
| Declarative forms absent from the specification; Chrome-documented trial surface | PR #338 (8 Oct); Chrome "Declarative API" page (updated 25 Sep 2026) <https://developer.chrome.com/docs/ai/webmcp/declarative-api> |
| Chrome docs teach the trial API, not the specified API | Chrome "Imperative API" (updated 26 Nov 2026), "WebMCP API updates" (14 Dec), overview (29 Dec) <https://developer.chrome.com/docs/ai/webmcp> |
| Chrome Intent to Ship specified API targeting Chrome 162, filed 23 Dec, approval pending when checked; Platform Status Proposed; Chrome 162 stable scheduled 2 Feb 2027; trial API removal planned M166 | blink-dev Intent to Ship <https://groups.google.com/a/chromium.org/g/blink-dev/c/2EcldxQtHjE> |
| Edge: testing in Edge 159+, "WebMCP for testing" flag, origin trial expiry 25 May 2027; not shipped by default | Microsoft Learn <https://learn.microsoft.com/en-us/microsoft-edge/web-ai/webmcp> |
| Opera built-in AI uses WebMCP page tools (trial API), Opera One/GX/Air/Neon | Opera press release, 10 Dec 2026 <https://press.opera.com/2026/12/10/opera-webmcp-browser-ai/> |
| Approved summary wording | "WebMCP is in origin trials in Google Chrome and Microsoft Edge, targeting Chrome 162." |

Not claimed: any browser shipping the specified API by default; blanket
Chromium-based-browser support; Chrome 162 as a promise rather than a target.

## v3.3.1 listings reconciliation (30 December 2026)

No new claims. The 41 diverged listings were reconciled against the same sources above; framework listings calling trial-API packages keep the flat trial form Chapter 10 already describes. Byte identity and test runs are recorded in VALIDATION.md.
