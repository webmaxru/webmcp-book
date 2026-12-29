# Appendix F: Possible Upcoming Changes

> *“This proposal includes three concrete API changes to satisfy great feedback from Mozilla.”*
>
> — Dominic Farolino, pull request #375[^appf-1]

When this appendix was first written, pull request #375, “Introduce generic tool calling explainer”, was open and unmerged, and everything below was proposal. The explainer merged on 2 December, and the specification was then breaking-renamed around it, through pull request #445 of 29 December.[^appf-dec]

So this appendix now does a different job. It separates what landed in the specified API, which Chapters 4 to 7 and Appendix A teach first, from what is still explainer material. WebMCP is in origin trials in Google Chrome and Microsoft Edge, targeting Chrome 162; the trials run the trial API, and the helper bridges the gap.

Pull request #373 is not this proposal. It merged on 24 November 2026 and added `waitForToolsUntil(Promise<any> promise)`; the method now lives on `window.toolManager` in the specified API and on `document.modelContext` in the trial API (Chapter 5).

It is also not pull request #348. That merged on 19 November 2026 and is the `Tool` interface Appendix E describes. The specified API kept that object and gave it the execution method the explainer had sketched.

## F.1 What landed in the specified API

The explainer, by Dominic Farolino and Khushal Sagar, names two jobs. One is web-to-web function calls, the kind of call sites now build on `postMessage`. The other is web-to-model tools, which is the WebMCP this book is about.[^appf-1] The first job is now in the specified API, in a specific and limited form.

**Registration moved off `document.modelContext`.** A document registers tools on `window.toolManager` with single-argument `registerTool(tool)` (pull request #445) and `waitForToolsUntil()`. `exposedToOrigins` and `composedUnderAncestorOrigins` live in the tool dictionary, defaulting to `[]`. The Permissions Policy feature is `tool-composition`. There are no lifecycle events.

**Model-facing fields nested, and became optional as a group.** The tool dictionary is `{ name, naturalLanguageProperties, execute }`. Inside `naturalLanguageProperties`, `description`, `inputSchema` and `outputSchema` are required, and `title` and `annotations` are optional. Omit the dictionary and the tool is generic. Other documents can discover and execute it through the origin gates in Chapter 7, and the browser agent does not see it. Supply it and the tool is exposed to the browser agent as well. That opt-in is the landed form of the explainer’s central idea. It is also the form Mozilla’s move to a positive position on 16 December 2026 is tied to, in December reporting. Positive is not a shipping decision, and the prompt-injection concern about natural-language descriptions remains.

**Execution moved onto the tool, and discovery became `ToolSource`.** `tool.execute(input, options)` replaced `executeTool()` and resolves to the JSON value, not a JSON string (pull requests #420, #426). Discovery is `new ToolSource(window, { fromOrigins })` with a `change` event; `document.modelContext`, `getTools()` and `toolchange` left the specification (pull request #435). Annotations became enum hints (pull request #407).

**Listing F.1** WebMCP specification, IDL excerpt — the `Tool` interface (draft dated 24 December 2026, repository text through pull request #445)

```webidl
[Exposed=Window, SecureContext]
interface Tool {
  readonly attribute DOMString name;
  readonly attribute DOMString title;
  readonly attribute DOMString description;
  readonly attribute object? inputSchema;
  readonly attribute object? outputSchema;
  readonly attribute WindowProxy? source;
  readonly attribute USVString origin;
  readonly attribute object? annotations;
  Promise<any> execute(optional object inputObject,
                             optional ToolExecuteOptions options = {});
};
```

Compare that with the explainer sketch this appendix first printed. The sketch had only `name`, `source`, `origin` and `Promise<any> execute()`. The landed interface keeps the model-facing attributes from pull request #348, so a generic tool reads as an empty description with `null` schemas and annotations, and it keeps the string result. A Chromium follow-up behind the `WebMCPv2` flag would resolve `tool.execute()` with the JavaScript value instead of a string. That is announced intent in Chromium change text quoted in pull request #420, not current spec text, and I have not verified it in a build. Code against the string.

Two smaller changes belong in the same list, because generic tools depend on them. A schema or execution input that serializes to a non-object now rejects with `TypeError`, arrays accepted (pull request #410, 8 December). And a result whose serialization makes the registering document inactive is dropped (pull request #429, 22 December). Neither adds API surface. Both change what a caller can rely on.

## F.2 What did not land

**Discovery did not move beyond the frame tree.** The explainer proposed discovery as a cross-origin method on any target window (`iframe.contentWindow`, `parent`, `opener`), with an observer reporting the current list and later changes. The specified `ToolSource` covers a window’s frame tree; other tabs and workers remain proposal.

**The policy was renamed, but not to the explainer’s name.** The explainer suggested `user-agent-tools` for model-facing exposure. The specified feature is `tool-composition` (pull request #433); the trial API still calls it `tools`, which is the spelling headers and `allow` attributes need during the transition.

**Generic calls did not become structured clone.** The explainer wanted ordinary web-to-web calls to accept any structured-cloneable value, with model-facing tools staying on JSON, and it raised platform objects such as `ImageData`, a schema subset for them, and errors returned as themselves or wrapped in a non-constructible `ToolError`. None of that is in the spec text read for this update. A generic tool still takes a JSON object input, still returns a stringified result, and still reports platform failures by exception name. If you need `postMessage` semantics today, you still need `postMessage`.

**Workers, composed tool sets and hand-off are still future work.** The explainer’s later sections propose `ToolManager` on `WorkerGlobalScope`, a `ToolSource` that is either a `WindowProxy` or a `Worker`, one query collecting tools from descendant frames with the query root deciding which frames count, and passing a `Tool` through `postMessage` with three undecided options for what `source` would mean afterwards. None of it is in current spec text. A `Tool` is still not serializable, and `structuredClone(tool)` still throws (Appendix E).

**The declarative API did not come back.** It was removed from the spec on 8 October 2026 and is absent from the specified API, while Chrome’s documentation still describes the form attributes as a trial surface with events on `document.modelContext`. Where declarative events would fire in a `toolManager` world is not defined. Chapter 8 treats the declarative API as a Chrome trial surface, not as part of either shape in Table A.0.

## F.3 What to write against

Write the specified tool, register it through the helper in Listing 5.3, discover through `ToolSource`, and execute through `tool.execute()`, with the trial API as the helper’s fallback. That code runs in Chrome and Edge today and follows the specified API as it ships toward Chrome 162. Declare `description`, `inputSchema` and `outputSchema` inside `naturalLanguageProperties`, and keep generic tools free of agent-facing text.

Issue #236 is the thread this appendix comes from, and Chapter 17 records where it may go next. The rename that looked large is mostly mechanical, because the gates, the identity rules and the error names carried over. What remains genuinely open is reach: workers, other tabs, and whether generic calls ever grow past JSON. Until those land in spec text and in a build you can test, treat them as design direction, not as API.

## Notes

[^appf-1]: Dominic Farolino, “Introduce generic tool calling explainer”, webmachinelearning/webmcp pull request #375 (opened 6 November 2026). It added `generalized-tool-calling.md` only and cited issues #236 and #237. Authors named in the file: Dominic Farolino and Khushal Sagar. As first read for this appendix it was open and unmerged on 23 and 27 November 2026. It merged on 2 December 2026. <https://github.com/webmachinelearning/webmcp/pull/375>
[^appf-dec]: Checked 30 December 2026. WebMCP Draft Community Group Report dated 24 December 2026 and repository text through pull request #445 (29 December), including #375 (generic explainer, 2 December), #416/#417 (`toolManager`, `naturalLanguageProperties`), #420/#426 (`tool.execute()`, JSON value), #433 (`tool-composition`), #435 (`ToolSource`), #438 (lifecycle events removed), #407 (enum hints), #439 (`exposedToOrigins`), #445 (single-argument `registerTool`) <https://webmachinelearning.github.io/webmcp/>.
