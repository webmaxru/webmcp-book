# Fidelity: Chapter 16, Product and Business Implications

Pass: serious technical prose, 22 November 2026.

## Protected spans

Verified against `/tmp/fidelity-baseline.json`. All match the baseline and match `HEAD`.

- Fences: 5 (Listings 16.1–16.5)
- Tables: 5 (the caption lines are not part of the pipe-row hashes; the pipe rows match)
- Figures: 3 (`![Figure 16.1` through `![Figure 16.3`)
- Footnotes: 32 (`[^ch16-1]` through `[^ch16-32]`), byte-identical blocks
- Checker quote strings: 130, all still present (`OK`)

The H1, epigraph, callout labels, and listing paths were not edited.

## Numbers, dates, and quotes confirmed still present

Checked by search in the edited file:

- Four tool calls instead of forty clicks. A two-person tent under 4,000 NOK.
- The whiteboard question, unchanged: *What do we ship for agents, and how will we know it worked?*
- 30 October 2026 (all-or-nothing registration), 8 October 2026 (declarative API left the spec), 2 November 2026, Chromium 156, Article 8(2), UCP version 2026-08-25, fetches on 4 November 2026.
- Chrome budgets still in the listing and the prose around it (500 / 150 / 30 / 1,500 were not in the edited sentences; the listing fence is unchanged and the prose paragraph that cites 500, 150, 30 and 1,500 was not edited).
- Quotes: “Shopify deploys WebMCP across millions of storefronts.”, “unspecified and incomplete”, “MCP is a call center. It’s available from anywhere, at any time.”, “WebMCP is an in-store expert. It’s available only while the user is on your page.”, “Manage core logic with MCP”, “Build a contextual UI with WebMCP.”

`Lillestrøm` is intentionally absent. It was the warehouse set dressing, not a product fact.

## Generalized

Kari is “the product lead”. Jonas is “the front-end lead”. “Kari is impressed” and the room above the warehouse are gone. “almost every planning conversation” is now “Planning discussions about agents often start from an SEO analogy.” “the clearest way I know” no longer claims “clearest”. “the cheapest seat at the table you will ever get” is now “a low-cost way to influence the standard.”

## Flags

The frequency claim is generalized. “Often” is the contract’s replacement, not a count of planning meetings. “Low-cost” keeps a cost judgment and drops the personal superlative. It is not a measured price.

## December 2026 actualization (23 December 2026)

Prose and footnote edits only, for Francesco Marinoni Moretto's points 1 to 4 and the Shopify `navigate_checkout` finding. Fences, tables and figures unchanged. Footnotes ch16-26, ch16-30, ch16-31 and ch16-32 gained December read dates and the EUR-Lex reference. Quotes kept verbatim: "use the same state as the checkout UI", "don't grant it", "are stored as evidence of user consent", "an open question". New quote from Directive 2011/83/EU Article 8(2): "the consumer shall not be bound by the contract or order". The November storefront fetches stay dated 4 November 2026. Nothing was run.

## 3.2.2 UCP transport (23 December 2026)

Prose and footnote edits only. New note ch16-33. Quotes verbatim: "is not the trader's control". Merged enum = observed; binding and mid-January release = documented plan, not outcome. Nothing run.
