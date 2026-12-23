# Appendix F: Possible Upcoming Changes

> *“This proposal includes three concrete API changes to satisfy great feedback from Mozilla.”*
>
> — Dominic Farolino, pull request #375[^appf-1]

When this appendix was first written, pull request #375, “Introduce generic tool calling explainer”, was open and unmerged, and everything below was proposal. That changed in December 2026. The explainer merged on 2 December. Registration then moved to `window.toolManager` in spec text on 14 December (pull request #416), `naturalLanguageProperties` became optional as a whole on 16 December (pull request #417), and execution moved to `tool.execute()` on 18 December (pull request #420). The spec text for this update was read on 23 December 2026, through pull request #429 (22 December).[^appf-dec]

So this appendix now does a different job. It separates the part of generic tool calling that landed in spec text, which Chapters 4 to 7 and Appendix A teach as the spec shape, from the part that is still explainer material. The distinction matters because Chrome has not followed the spec text into a stable or origin-trial build that I could verify. Chrome 159 stable and Chrome 160 early stable still run the flat `document.modelContext` shape. Chromium code for the new shape sits behind an experimental `WebMCPv2` flag. Landed in spec text is not the same as runnable in Chrome today, and neither is the same as still proposed. Keep all three apart.

Pull request #373 is not this proposal. It merged on 24 November 2026 and added `waitForToolsUntil(Promise<any> promise)`, first on `document.modelContext`. December moved that method to `window.toolManager` in spec text, with registration, while Chrome 160 documents it on `document.modelContext` (Chapter 5).

It is also not pull request #348. That merged on 19 November 2026 and is the `Tool` interface Appendix E describes: `getTools()` returns `Tool` objects and `window` became `source`. December kept that object and gave it the execution method the explainer had sketched. The merged `Tool` is therefore larger than either November design on its own.

## F.1 What landed in spec text

The explainer, by Dominic Farolino and Khushal Sagar, names two jobs. One is web-to-web function calls, the kind of call sites now build on `postMessage`. The other is web-to-model tools, which is the WebMCP this book is about.[^appf-1] The first job is now in spec text, in a specific and limited form.

**Registration moved off `document.modelContext`.** A document registers tools on `window.toolManager`, with `registerTool()` and `waitForToolsUntil()`, and `toolactivated` and `toolcancel` fire there. `exposedTo` stayed, with an explicit default of `[]` since 4 December 2026. The `tools` Permissions Policy stayed too, under its old name. The explainer’s other candidate names, `toolHost`, `toolProvider` and `toolRegistrar`, were not chosen. `toolManager` was.

**Model-facing fields nested, and became optional as a group.** The tool dictionary is `{ name, naturalLanguageProperties, execute }`. Inside `naturalLanguageProperties`, `description`, `inputSchema` and `outputSchema` are required, and `title` and `annotations` are optional. Omit the dictionary and the tool is generic. Other documents can discover and execute it through the origin gates in Chapter 7, and the browser agent does not see it. Supply it and the tool is exposed to the browser agent as well. That opt-in is the landed form of the explainer’s central idea. It is also the form Mozilla’s move to a positive position on 16 December 2026 is tied to, in December reporting. Positive is not a shipping decision, and the prompt-injection concern about natural-language descriptions remains.

**Execution moved onto the tool.** `tool.execute(input, options)` replaced `document.modelContext.executeTool(tool, input, options)`, and `ModelContextExecuteToolOptions` became `ToolExecuteOptions`. Pull request #420 calls it a pure move. The return type stayed `Promise<DOMString>`, the stringified result. Calling `execute()` on a tool that has been unregistered rejects with `NotFoundError`, and re-registering the same name does not revive the old object. Listing F.1 is the current `Tool` interface.

**Listing F.1** WebMCP specification, IDL excerpt — the `Tool` interface in spec text through pull request #429 (22 December 2026)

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
  Promise<DOMString> execute(optional object inputObject,
                             optional ToolExecuteOptions options = {});
};
```

Compare that with the explainer sketch this appendix first printed. The sketch had only `name`, `source`, `origin` and `Promise<any> execute()`. The landed interface keeps the model-facing attributes from pull request #348, so a generic tool reads as an empty description with `null` schemas and annotations, and it keeps the string result. A Chromium follow-up behind the `WebMCPv2` flag would resolve `tool.execute()` with the JavaScript value instead of a string. That is announced intent in Chromium change text quoted in pull request #420, not current spec text, and I have not verified it in a build. Code against the string.

Two smaller December changes belong in the same list, because generic tools depend on them. A schema or execution input that serializes to a non-object now rejects with `TypeError`, arrays accepted (pull request #410, 8 December). And a result whose serialization makes the registering document inactive is dropped (pull request #429, 22 December). Neither adds API surface. Both change what a caller can rely on.

## F.2 What did not land

**Discovery did not move onto `Window`.** The explainer proposed `getTools()` as a cross-origin method on the target window (`iframe.contentWindow`, `parent`, `opener`, or the window `open()` returned), with a `ToolObserver` reporting the current list and later changes. Current spec text keeps discovery where it was: `document.modelContext.getTools({ fromOrigins })`, walking the top-level frame tree, with `toolchange` on `document.modelContext`. There is no `ToolObserver` and no `window.getTools()` in the text read on 23 December 2026. Discovery beyond one tab, issue #227, is still open.

**The policy was not renamed.** The explainer suggested renaming the `tools` Permissions Policy to `user-agent-tools` for model-facing exposure. Current spec text still says `tools`, default `'self'`. Put `tools` in headers and `allow` attributes. A header naming `user-agent-tools` does nothing that this book can point to.

**Generic calls did not become structured clone.** The explainer wanted ordinary web-to-web calls to accept any structured-cloneable value, with model-facing tools staying on JSON, and it raised platform objects such as `ImageData`, a schema subset for them, and errors returned as themselves or wrapped in a non-constructible `ToolError`. None of that is in the spec text read for this update. A generic tool still takes a JSON object input, still returns a stringified result, and still reports platform failures by exception name. If you need `postMessage` semantics today, you still need `postMessage`.

**Workers, composed tool sets and hand-off are still future work.** The explainer’s later sections propose `ToolManager` on `WorkerGlobalScope`, a `ToolSource` that is either a `WindowProxy` or a `Worker`, one query collecting tools from descendant frames with the query root deciding which frames count, and passing a `Tool` through `postMessage` with three undecided options for what `source` would mean afterwards. None of it is in current spec text. A `Tool` is still not serializable, and `structuredClone(tool)` still throws (Appendix E).

**The declarative API did not come back.** It was removed from the spec on 8 October 2026 and is absent from current spec text, while Chrome’s trial still documents and ships the form attributes with events on `document.modelContext`. Where declarative events would fire in a `toolManager` world is not defined. Chapter 8 treats the declarative API as a Chrome trial surface, not as part of either shape in Table A.0.

## F.3 What to write against

Write the flat tool, register it through the helper in Listing 5.3, discover through `document.modelContext.getTools()`, and execute through the feature-detect in Listing 7.6. That code runs in Chrome 159 and 160 today and follows the spec shape where a build exposes it. Declare `description`, `inputSchema` and `outputSchema` for every model-facing tool, because the spec shape requires all three and the helper’s synthesized defaults are only a floor. Register a tool without a description only when you mean it to be generic, and filter empty-description tools out of any catalog you hand to a model.

Issue #236 is the thread this appendix comes from, and Chapter 17 records where it may go next. The migration that looked large in November is now mostly mechanical, because the gates, the identity rules and the error names carried over. What remains genuinely open is reach: workers, other tabs, and whether generic calls ever grow past JSON. Until those land in spec text and in a build you can test, treat them as design direction, not as API.

## Notes

[^appf-1]: Dominic Farolino, “Introduce generic tool calling explainer”, webmachinelearning/webmcp pull request #375 (opened 6 November 2026). It added `generalized-tool-calling.md` only and cited issues #236 and #237. Authors named in the file: Dominic Farolino and Khushal Sagar. As first read for this appendix it was open and unmerged on 23 and 27 November 2026. It merged on 2 December 2026. <https://github.com/webmachinelearning/webmcp/pull/375>
[^appf-dec]: December 2026 actualization, checked 23 December 2026. WebMCP specification text through pull request #429 (22 December 2026), including pull request #404 (4 December 2026, `exposedTo = []`), pull request #410 (8 December 2026, non-object serialization rejects with `TypeError`, arrays accepted), pull request #416 (14 December 2026, `window.toolManager` takes over `registerTool()`, `waitForToolsUntil()`, `toolactivated` and `toolcancel`, with `naturalLanguageProperties`), pull request #417 (16 December 2026, `naturalLanguageProperties` optional as a whole, required members inside it, generic tools not exposed to the browser agent) and pull request #420 (18 December 2026, `tool.execute(input, options)`, `Promise<DOMString>`, `ModelContext` left with `getTools()` and `ontoolchange`) <https://webmachinelearning.github.io/webmcp/> <https://github.com/webmachinelearning/webmcp/pull/416> <https://github.com/webmachinelearning/webmcp/pull/420> <https://github.com/webmachinelearning/webmcp/pull/429>. Chrome for Developers, “Imperative API” (updated 26 November 2026) and “WebMCP API updates” (updated 14 December 2026) for the flat Chrome 159 and 160 shape <https://developer.chrome.com/docs/ai/webmcp/imperative-api> <https://developer.chrome.com/docs/ai/webmcp/updates>. Chromium `WebMCPv2` flag code and the planned JavaScript-value return are from Chromium change text quoted in pull request #420. Mozilla’s move to positive on 16 December 2026 is December reporting tied to generic tool calling. The demo suites were run on Chromium 156 on 23 December 2026 and passed, and the generic-tool path was exercised against a `toolManager` mock. No Chrome 159, Chrome 160 or `toolManager` build was run.
