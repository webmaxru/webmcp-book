# Changelog

All notable changes to *Tools, Not Clicks: Building Agent-Ready Websites with WebMCP* are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/) as read for a book (see [RELEASING.md](RELEASING.md)).

Each version is a Git tag `vX.Y.Z`. Its GitHub Release carries the PDF, the EPUB and the HTML edition built from that tag. The web edition shows this file as its release history.

## [Unreleased]

## [3.3.1] - 2026-12-30

Listings reconciliation. The 41 listings that had diverged between the
book and the demos repository in the parallel v3.3.0 and transition-helper
rewrites are byte-identical again: every path-labelled listing matches its
demo file. Where the book listing was ahead, the demo now carries the
specified tool form registered through the Listing 5.3 helper, with the
required `outputSchema`; where the demo was ahead, the book now carries
the demo's specified-first discovery, execution and transition notes.
Framework listings that call trial-API packages (`usewebmcp`, Angular's
experimental provider) stay in the flat trial form those packages accept,
as Chapter 10 already states. Three residual "both shapes" phrasings are
gone: one specification, still evolving, with the trial API in Chrome and
Edge as the transition.

## [3.3.0] - 2026-12-30

One specification, taught specified-first. WebMCP was breaking-renamed before shipping, and this edition now reads the way the platform stands: the specified API first, the trial API in Chrome and Edge as the transition your code bridges today.

### Changed

- Every chapter and appendix now teaches the specified API first: `window.toolManager.registerTool(tool)` with one argument, agent-facing fields under `naturalLanguageProperties`, enum annotation hints (`effectHint`, `outputTrustHint`, `audienceHint`), discovery through `ToolSource`, and `tool.execute()` resolving to the JSON value. Generic tools, registered without `naturalLanguageProperties`, are callable by other documents and invisible to the browser agent.
- One transition helper (Listing 5.3) carries specified tools into the trial API that Chrome and Edge run in origin trials today: flat fields on `document.modelContext`, boolean hints, `getTools()` and `executeTool()` resolving to a JSON string. WebMCP is in origin trials in Google Chrome and Microsoft Edge, targeting Chrome 162.
- Browser status checked on 30 December 2026: Chrome's Intent to Ship the specified API targeting Chrome 162 (filed 23 December, approval pending when checked; Chrome 162 stable scheduled 2 February 2027), Edge testing in Edge 159 and later with its trial expiring 25 May 2027, Opera's built-in AI using WebMCP page tools on the trial API (announced 10 December 2026), Mozilla positive, WebKit opposed, and the Agentic Web Working Group charter in Advisory Committee review.
- The declarative form API is presented as what it is: a Chrome-documented trial surface, absent from the specified API. Lifecycle events `toolactivated` and `toolcancel` are trial-surface events; the specified API observes calls by wrapping `execute`.
- Edition line is now simply "Third edition". The third edition's ISBNs are unchanged.

## [3.2.2] - 2026-12-23

### Added

- Francesco Marinoni Moretto is now credited as technical reviewer for Chapters 16 and 17, with his biography in About the Author. Maxim Salnikov remains the sole author.
- Chapter 16: UCP is adding WebMCP as a transport. The `webmcp` transport name merged into the UCP repository on 17 December 2026; the binding is still a draft, with a mid-January 2027 release as the stated plan. Marinoni Moretto's Article 8(2) proposal in that discussion is recorded as a proposal, not adopted text.

## [3.2.1] - 2026-12-23

Catch-up release: the December 2026 actualization (dual-shape WebMCP stage, Francesco Marinoni Moretto Chapter 16/17 fixes) reached `main` through a manual merge of PR #25, which burned version 3.2.0 without publishing. This edition carries the same content as that merge; only the version, this entry and the validation note changed. See the 3.2.0 section below for the content changes.

## [3.2.0] - 2026-12-23

The December 2026 actualization. The specification text and Chrome's trial documentation no longer describe the same registration shape, so this edition teaches both. Chrome's documented shape stays the runnable one: flat fields on `document.modelContext.registerTool()`, `document.modelContext.executeTool()` and `document.modelContext.waitForToolsUntil()`. The specification text read on 23 December 2026, after pull request #429 of 22 December, registers through `window.toolManager`, nests the agent-facing fields in `naturalLanguageProperties`, and executes with `tool.execute()`. Listings and guidance put the difference behind feature detection in one adapter. Nothing in this edition was run in a new browser build. On 23 December 2026 the demo suites were re-run on Chromium 156, all 20 projects green, the listings were checked byte-identical to the demos (106 of 106 path-labelled listings), and the book linted, tested (95 tests) and built clean at version 3.2.0. The spec shape was exercised against a `toolManager` mock only. No Chrome build shipping `window.toolManager` was verified. The Chromium 156 observations keep their original dates, and `tools/book.json` keeps its Chrome 156 and 27 October 2026 pins for that reason. The December claims and runs are recorded in VALIDATION.md.

Thanks to Francesco Marinoni Moretto for the close reading behind the Chapter 16 and 17 corrections below.

### Added

- The December specification shape across the API chapters and appendices: `window.toolManager.registerTool()`, `naturalLanguageProperties` (optional as a whole, with `description`, `inputSchema` and `outputSchema` required inside it), tools without that part that other documents can call but the browser agent does not see, `tool.execute()`, and the new homes of `waitForToolsUntil()` and the `toolactivated` and `toolcancel` events. `document.modelContext` keeps `getTools()` and `ontoolchange` in that text.
- Chapter 17: the generic cross-environment direction is now specification text (pull requests #416, #417 and #420), not only an explainer. Mozilla's move to a positive standards position on 16 December 2026 is recorded with its limit. It is a position, not a shipping decision.
- Chapter 16: Shopify's `navigate_checkout` tool and three-page checkout, next to the one-page checkout the November reading described.
- Glossary, resources and migration material for the dual shape, including the flat-to-`naturalLanguageProperties` conversion and the `outputSchema` a catalog now needs before it converts.

### Changed

- Browser and standards status to 23 December 2026: Chrome 159 stable on 8 December with optional flat `outputSchema`, Chrome 160 in early stable from 9 December with the `Tool` interface and `waitForToolsUntil()` and full stable scheduled for 5 January 2027, the declarative API still in Chrome's trial documentation and still out of the specification, and Opera's support listing. The origin-trial extension reported in December and the specification draft's date stamp were not verified against their primary pages for this edition, and the text says so where it mentions them.
- The proposed Agentic Web Working Group charter went to W3C Advisory Committee review on 10 December 2026, with public comments open until 15 January 2027. Its one normative deliverable is Site Capabilities for Agents, with the WebMCP specification as its initial input. Agent Identity and Agent Delegation are tentative deliverables.
- Chapter 16: `navigate_to_storefront` is registered only when the store has an online storefront. The AP2 mandates paragraph now separates the two signing options. In the trusted platform option the platform signs with its own server-side key after obtaining consent elsewhere. In the credential option the user's wallet signs with the private key of the user's payment credential.
- Article 8(2) is cited in full as Directive 2011/83/EU in Chapters 16 and 17, with the trader's duty and the consequence that a consumer who was not asked to acknowledge the obligation to pay "shall not be bound by the contract or order".
- `tools/book.json` moves to version 3.2.0 and "Third edition, December 2026". The `chrome_version` and `spec_date` pins stay at 156 and 27 October 2026 because those are the tested and originally pinned baselines. Raising them would imply a browser run and a verified draft stamp that this edition does not have. That decision is flagged for the author in VALIDATION.md.

### Fixed

- Chapter 16 no longer says the first `complete_checkout` call always opens a review step. The review step exists only where the store has configured one. Without it the call places the order, and the buyer's yes rests on the agent asking first, as Shopify's documentation requires. The chapter summary says the same.
- Chapter 17 gives the Article 8(2) quotation its antecedent and names Francesco Marinoni Moretto there, as Chapter 16 already did. The stale charter-refinement estimate (about 10 November 2026) is replaced by the review dates above.

## [3.1.1] - 2026-11-27

### Added

- `document.modelContext.waitForToolsUntil(promise)`, from WebMCP pull request #373 (merged 24 November 2026) and Chrome 160.0.8185.0. The specification’s timeout stays implementation-defined. Chrome’s 10 seconds, at the shipping commit, are a console warning and the agent observation timeout.

### Fixed

- Listings 5.7, 10.12 and 17.2 catch the synchronous `InvalidStateError` or `NotAllowedError` from `waitForToolsUntil()` and still return the registration promise. The Chapter 10 summary now describes Listing 10.12 as `Promise.allSettled()` with successful registrations left in place. The rollback inside the promise is Listing 5.7.

## [3.0.0] - 2026-11-25

### Changed

- The discovery and execution listings now use the draft's `Tool` interface instead of the `RegisteredTool` dictionary. Where older browsers expose `window`, the examples use it only if `source` is absent: a `null` source means the registering document is no longer available. Figure 5.2 and the API reference show the new shape.
- Chapter 9 uses the W3C WebMCP polyfill (`@w3c/webmcp-polyfill@0.1.1`) in Listing 9.2 and distinguishes its page-level API from the desktop MCP bridge.
- Revised the prose across all 17 chapters. Browser observations retain their original test versions; the Chrome 160 guidance is based on published sources, not a new browser run.

### Added

- Appendix E explains how to migrate code that reads or copies discovered tools. Appendix F covers the separate generic tool-calling proposal, not an API readers can rely on.

## [2.2.0] - 2026-11-18

### Added

- Appendix C: the W3C WebMCP polyfill, including installation, intended audiences, TypeScript definitions and the limits of polyfill and browser-agent support.

### Changed

- Update Chapters 5, 9, 11, 14, 15 and 17 and Appendix A for WebMCP `outputSchema` (PR #254, merged 2 November 2026). Clarify that the member is optional, the native mismatch behavior remains unresolved in issue #92, and agent harnesses should validate before model delivery. Synchronize Chapter 9 and Chapter 17 listings with the companion demo repository.
- Preserve Chromium 156 test observations and state that the supplied Chrome build 159.0.8140.0 was not tested by this repository.

## [2.1.0] - 2026-11-04

New material from reader feedback. Thanks to Francesco Marinoni Moretto (Agentic Standards Map) for reading the book closely and for the question behind the new section.

### Added

- Chapter 16: a new section, “WebMCP and protocol checkout (UCP)”. The same Shopify storefronts that deploy WebMCP also publish a Universal Commerce Protocol profile at `/.well-known/ucp` (fetched on three stores on 4 November 2026). The section covers how the two channels relate (on Shopify, Checkout WebMCP implements the UCP checkout capability in the page), which one an agent should use (Shopify’s guidance, and the silence of both specifications), whether Chapter 13’s human-in-the-loop guarantees carry over (UCP requires a trusted UI or signed AP2 mandates, and Shopify’s in-page tools require the buyer’s confirmation) and which record a dispute relies on (open, with the Article 8(2) question linked to the existing citation). New notes ch16-29 to ch16-32 and a new summary bullet.
- Chapter 13: one sentence pointing from “What a trusted click proves” to the new section.
- VALIDATION.md: Chapter 16 rows 21–29 and Chapter 13 row 38, each with its source and the date it was read.

### Changed

- Chapters 16 and 17: the commenter cited on the Consumer Rights Directive (Article 8(2)) is named as Francesco Marinoni Moretto (GitHub: frmoretto), at his request, in the text and in notes ch16-26 and ch17-35. VALIDATION.md Chapter 16 row 13 and the Chapter 16 editorial log record the change.

## [2.0.2] - 2026-11-02

### Fixed

- The copyright and licence lines across the book's repositories name the author, Maxim Salnikov, and every repository link points to github.com/webmaxru.
- The demos repository's licence reads "Copyright (c) 2026 Maxim Salnikov".

## [2.0.1] - 2026-11-02

### Fixed

- Links to the book's repositories now point to their new home under github.com/webmaxru (the old addresses redirect). The demos repository is public.
- Appendix C's note on link checks says which repository is private.
- The Leanpub page is https://leanpub.com/webmcp.
- The release history no longer links to the private repository's release pages.

## [2.0.0] - 2026-11-02

The second edition. Every chapter, listing and figure was checked against the Chrome WebMCP documentation, the WebMCP specification (Draft Community Group Report of 27 October 2026) and the webmachinelearning/webmcp repository as of 2 November 2026, then rewritten. The code was tested in Chromium 156.0.8078.4. The API the first edition teaches (`document.modelContext.registerTool()`, input schemas, `execute`, `AbortSignal` unregistration, annotations, the declarative form attributes) is unchanged. What changed is the guidance around it, the standards status and the ecosystem. See VALIDATION.md for every finding and its source.

### Changed

- The full text rewritten in the author's voice. Each chapter has an editorial log in `editorial/` and a validation table in `VALIDATION.md`.
- Chapter 1–3: Chrome's comparison page is now "When to use WebMCP and MCP" (27 October) and the quotes follow it. Chapter 3's demo runs on the current MCP SDK 2.4.0 and Inspector 2.13.0, and `requestUserInteraction` is shown next to the open `requestUserInput()` proposal (#204).
- Chapter 4: the spec has four editors and is dated 27 October. Table 4.1 follows the rewritten comparison page. New section on the standards status in November 2026: the W3C TAG's early comment of 26 October and the proposed charter deliverable "Site Capabilities for Agents".
- Chapter 5: checked against the 27 October draft (the API definitions are identical). The open result-serialization question (#361) is covered, and the advice to always return an object stays.
- Chapter 6: Chrome's 30 October best practices (commit points, register tools all at once, wait for the UI, bind approval to the exact plan, idempotency) and the new §6.2 text on untrusted annotations.
- Chapter 7 and 12: the same-origin section of the spec (§6.3.4, "Interaction with the Same-Origin Policy", merged 27 October) replaces the old "still a TODO" note, with the two-sided opt-in it defines.
- Chapter 8: the explainer's `toolcanceled` event is now `toolcancel`, and the TAG comment on the declarative API is covered.
- Chapter 9: the first app keeps one `AbortController` and unregisters every tool if one registration fails, as Chrome's "register tools all at once" rule recommends.
- Chapter 10: Chrome's imperative-API page moved to `use-webmcp-tool` for React and added Vue (16 October). New "React: two hooks" section with Table 10.2, and a short Vue section.
- Chapter 11 and 13: Chrome's new guidance on trust boundaries, stale workflow state and recomputing a plan on confirmation.
- Chapter 14: Chrome's evals page, the Example Agentic Chrome Extension, chrome-devtools-mcp 1.12.0 and the time-travel and version-pinning tests from the build-tools page.
- Chapter 15: browser and standards status as of 2 November 2026 (Chrome 156 Stable, Chrome 157 on 3 November, the origin trial, TPAC 2026, the permissions-policy discussion in #236).
- Chapter 16 and 17: rebuilt on the rewritten comparison page and Chrome's 30 October guidance, with the late-October standards signals.
- Appendices A–D: the API reference cites the 27 October draft and lists the open pull requests, the glossary adds `use-webmcp-tool` and "two-sided opt-in", the resources point to the new web edition, and the migration log runs to 2 November.
- About the Author: co-author of two Chrome WebMCP documentation pages, member of the W3C Web Machine Learning Community Group, maintainer of the `webmcp` agent skill and of agentprose.
- All 38 figures redrawn as SVG diagrams in the new palette.

### Added

- A new visual theme derived from the author's APM book (apm.isainative.dev) for the web edition, the PDF and the EPUB.
- PDF (7 × 9.25 in, for Leanpub and KDP) and EPUB 3 editions built from the same manuscript as the web edition.
- A release flow: tagged versions, GitHub Releases with the PDF, EPUB and HTML edition, and this release history.
- Hosting on Azure Static Web Apps with Bicep templates and a one-command deploy (`infra/deploy.sh`), and a guide for the custom domain webmcp.salnikov.no.
- The Leanpub sample is marked in the manuscript with `{sample: true}` (Part I, Chapter 1, Chapter 5 and About the Author).

### Removed

- The GitHub Pages site and its generator. The manuscript is now kept apart from the styling: `manuscript/` is a clean, Leanpub-ready Markdown manuscript, `theme/` holds the look and `tools/` the build.

## [1.0.0] - 2026-10-15

The first edition, as published on the web edition on GitHub Pages: 17 chapters in six parts and Appendices A–D, written against Chromium 156 with the `WebMCPTesting` feature and the WebMCP draft of 15 October 2026. This version was never tagged in Git; it is recorded here as the baseline for 2.0.0.
