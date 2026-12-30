# Editorial log: Chapter 11, "Designing Tools Agents Can Actually Use" (second edition)

Manuscript: `manuscript/11-designing-tools.md`
Figures: `figures/src/figure-11-1.svg`, `figure-11-2.svg`, `figure-11-3.svg` (hand-written SVG, APM palette, rendered with `figures/render.py`)
Demos: `chapters/11-designing-tools/` (101/101 checks, mock and Chromium 156.0.8078.4 WebMCPTesting, 2 November 2026, 8/8 listings match)
Validation: VALIDATION.md (45 rows)
Length: 10435 words before, 12185 words after (`wc -w`, code included). Growth comes from new sourced material: Chrome's build-tools guide (user goal, role-play, variance, trust boundaries, graceful failure, duplication conflict), Chrome's 30 October best-practices additions (trust the agent, raw input, honorifics, shared service, stale state), the jjhub data point in #255, the #92 comments and the duplicate-ticket check.

Material read before writing: his voice profile, the Book 2 voice report, `.agents/skills/personal-author-voice/SKILL.md`, `.agents/skills/professional-writing-editor/SKILL.md` with `references/slop-patterns.md`, Book 2 `manuscript/00-introduction.md`, Book 2 `editorial/01-audit-the-agent-environment-editorial-log.md`, his recent article, the validation notes, the house style.

## Pass 1: voice draft

- Register: technical walkthrough. "We" for the work done together on Trailhead and the widget ("We'll work on two projects", "In Chapter 6 we followed it"), "let's" before listings and comparisons ("Let's have a look at the numbered comments.", "Let's compare Trailhead's two versions of `sku`"). First person singular only for authorial choices and facts: "The closest figure I found", "I use a four-part template", "The test I use", "the rules I apply to every message", "In Chapter 6 I promised", and "Chrome's guide on building tools, which André Cipriani Bandarra and I wrote" (byline verified on the page, the author facts / the validation notes).
- His markers, used where they fit and not as decoration: "Please note" (four times, each before a consequence the reader should not miss), "of course" (once), rhetorical questions answered at once ("How do you reconcile…? Ask where…"), short checkpoint sentences ("Say so.", "Written once, used twice."). No "Bottomline" here, because the summary list already closes the chapter.
- Contractions as in his articles (it's, doesn't, you'll). No exclamation marks, no emoji.

## Pass 2: substantive edit (professional-writing-editor)

- Structure kept: the chapter's six H2 sections still follow the order a tool is read (strategy, names, schemas, results, UI parity, the widget). Two additions found a natural home instead of new top-level sections: the build-tools framework inside "Start from tasks, not endpoints", and "The same request, twice" as the last H3 of the results section, right before Listing 11.8 uses it.
- Cut reflexive "X, not Y" contrasts from 18 to 12. The ones kept carry an argument (tasks vs endpoints, writing vs contract, results vs exceptions).
- No triads for rhythm: lists of three exist only where there are three things (three tests, three practices, three things that don't belong).
- Removed every prose semicolon, including in the notes ("opened …; open on …" became "opened …, open on …").
- Clean-manuscript conversions: listing labels to `**Listing 11.N** \`path\` — title`, the three Still-in-flux boxes to `> **Still in flux:** …` on one line.

## Pass 3: voice recheck and fidelity check

Every quote was re-read on its source page on 2 November 2026 except the OpenAI guide (script-rendered page, marked in the validation file and in note 6). Three Chrome quotes were tightened to the exact current wording. The "evaluation-driven development" phrase lost its quote marks because the page shows it as a key term, not a sentence.

Corrections: spec date 15 → 27 October 2026 (notes 2, 11, 12, 14, 16, 23 and two in-text mentions), issue status dates to 2 November, test totals 99 → 101, Listing 11.8 callouts renumbered, Figure 11.3 caption.

Additions (all sourced, see validation rows 4, 8, 10, 23, 25, 26, 28, 33, 35, 37, 38, 40): jjhub/ChatGPT limit data point and Kenneth Rohde Christiansen's harness feedback (#255), the #92 comments of 16 and 30 October, the build-tools framework, trust the agent, raw input, honorifics, trust boundaries, graceful-failure examples, variance, duplication conflict with a working demo, shared application service, stale workflow state.

Removals: none of the first edition's technical content.

## Pass: serious technical prose (22 November 2026)

Register override: professional developer book. Blog scaffolding and named fictional people reduced. Protected spans unchanged.

- Point: A tool definition is writing for a model that cannot ask questions. Design from the person’s task, keep schemas and results precise enough that the model knows who acts next, and use the same words the page shows.
- What changed (voice/register), with one before/after pair if you changed the opening:
  - Before: “Chapter 10 left us with a sharper question: Trailhead’s tools work, but are they the *right* tools? In this chapter we treat tool design as product design. We’ll decide how many tools to offer…”
  - After: “Chapter 10 left a sharper question: Trailhead’s tools work, but are they the *right* tools? This chapter treats tool design as product design. It decides how many tools to offer…”
  - Removed “Let’s compare”, “Let’s see”, “Let’s have a look”, filler “of course”, “Please note”, “by the way”, and “a nice counterweight”. Tutorial “we” (“we’ll work”, “we saw”, “we followed”, “we’ll come back”, “Here we do it”) became “this chapter”, “Chapter 8 shows”, or “this section”. “I use a four-part template” and “the rules I apply” became instructions. The rules and the four parts are unchanged. “The test I use” became “A practical test”, still under the sentence that calls the `error` / `refused` line a judgment call. “Say so.” became “Put that vocabulary in the description.”
- Generalized: Shared-exploration “we” only. No frequency claim was promoted to a fact. The four-part description template and the message rules are the same lists, now stated as the chapter’s instructions rather than as personal habit.
- Kept on purpose: “The closest figure I found” (the author’s search, with “Nobody has published a number for WebMCP” still in front of it). “André Cipriani Bandarra and I wrote” (build-tools byline). “In Chapter 8 we noticed” — restoring it was required after the fidelity checker treated that clause as part of a quotation span ending at “No preference”. Quoted examples “we’d like to know”, “I need to go to NYC next week”, and “I’ve set priority to urgent”. No Lars, Kari, or Jonas in this chapter. Code fences, tables, figures, footnotes, listing paths, and the H1 were not edited.
- Flags (gaps, unsupported claims, likely factual problems). Write "None" if none.
  - `outputSchema` is described two ways, and both were left as written. The subsection “Declare the result shape, then validate it in the harness” says PR #254 added `outputSchema` to `ModelContextTool` and `RegisteredTool` (note `[^ch11-output-schema]` says the pull request was merged 2 November 2026). The later *Still in flux* note says there is no way yet to tell the agent the shape of a result in advance, and that PR #254 was last updated 26 October 2026 and is still open (note `[^ch11-22]` says open on 2 November 2026). Those claims disagree. Not corrected.
  - “The most common way to end up with too many tools is to wrap your API” was already in the chapter and was left as written. The support next to it is Anthropic’s “the error they see most”, plus the jjhub case. That is narrower than “most common” across WebMCP sites.

## December 2026 actualization (23 December 2026)

`outputSchema` design: required inside `naturalLanguageProperties`, optional flat, cover every status/refusal path, do not synthesize a schema. This is the source of the helper throw policy. Enforcement issue #92 noted. Note `ch11-dec` added. No listing code changed.

Text edits only. Nothing was run, built or tested from the cloned repositories in this pass (execution-risk block, recorded in `VALIDATION.md`). December claims are dated and sourced in the chapter notes. Shared evidence: `editorial/fidelity-ledger-dec-2026.md`.

## Specified-API rewrite (30 December 2026)

Rewritten to teach the specified API first (`window.toolManager.registerTool(tool)`, `naturalLanguageProperties`, enum hints, `ToolSource`, `tool.execute()` JSON value), with the trial API in Chrome and Edge as the transition bridged by Listing 5.3's helper. One specification, breaking-renamed before shipping. Status checked 30 December 2026: origin trials in Chrome and Edge, targeting Chrome 162. Evidence: `editorial/fidelity-ledger-specified-api.md`. Dated Chromium 156 observations keep their dates; listings changed in this pass are pending demos-repository sync and retest (see VALIDATION.md).

- 2026-12-30 (v3.3.1 listings reconciliation): listings in this chapter reconciled byte-identical with the demos repository (41 mismatches across the book; specified tool form through the Listing 5.3 helper where the book was ahead, demo's specified-first transition code where the demo was ahead, flat trial form kept only for trial-API framework packages). No new claims; sources unchanged (fidelity-ledger-specified-api.md, checked 2026-12-30).
