# Appendix E: From RegisteredTool to Tool

> *“`Tool` objects can only be obtained from `getTools()`, and each one refers to the specific tool registration it was returned for.”*
>
> — WebMCP explainer, after pull request #348[^appe-1]

Pull request #348 merged on 19 November 2026. It replaced the `RegisteredTool` dictionary with a `Tool` interface. The published specification that includes it is the Draft Community Group Report dated 23 November 2026.[^appe-2] Chrome exposes the new object starting in version 160.0.8173.0.[^appe-3] Chrome 160 entered early stable on 9 December 2026 and reaches full stable on 5 January 2027.[^appe-4][^appe-dec] Until that date, code that also has to run on earlier Chrome needs the fallback in Listing E.1. December then gave the `Tool` object a second job in spec text. Since 18 December 2026 it carries execution itself, as `tool.execute(input, options)`, and `document.modelContext.executeTool()` is gone from spec text. Chrome’s trial shape keeps `executeTool()` and gives `Tool` no `execute()` method. This appendix covers both changes, because code that reads a `Tool` usually calls it next.

This book’s own browser tests were run on Chromium 156 in October and November 2026, and re-run on Chromium 156 on 23 December 2026, when this appendix's suite passed. They were not re-run on Chrome 159, Chrome 160 or any `window.toolManager` build. The spec-shape execution path was exercised against a `toolManager` mock, where `tool.execute()` resolved to a JSON string. Where this appendix describes what Chrome 160 returns, the source is the specification, Chrome’s Imperative API page and updates page, and the pull requests, not a new probe.[^appe-2][^appe-3][^appe-5][^appe-dec]

## E.1 What changed

`getTools()` still returns a promise for a list sorted by name, on `document.modelContext` in both shapes. Each entry is now a `Tool` interface object, not a dictionary. In Chrome’s trial shape `executeTool()` takes that object. In spec text the object takes the call itself, through `tool.execute()`. The internal identifier that ties the object to one registration is not a property you can read. Execution uses it so that the call runs the tool `getTools()` actually returned, and a stale object fails even if the name was re-registered.

**Table E.1 — `RegisteredTool` and `Tool`**

| | `RegisteredTool` (before Chrome 160.0.8173.0) | `Tool` (specification of 23 November 2026, Chrome 160.0.8173.0 and later) |
|---|---|---|
| Kind | Dictionary | Interface |
| Who creates it | Any script can build one | Only `getTools()` |
| Identity | `name` plus `window` | An internal id. A later tool with the same name is a different object |
| Window member | `window`, a `Window` | `source`, a `WindowProxy`, or `null` if the registering document is no longer fully active |
| Missing `inputSchema`, `outputSchema` or `annotations` | `undefined` (Chromium 156 omitted the member) | `null` |
| Missing `title` | `""` | `""`. The 23 November specification still has inline issue #224 on whether to drop that default. A generic tool also reads `""`, with `null` schemas and annotations |
| Execution | `document.modelContext.executeTool(tool, input, options)` | Same in Chrome 160 trial builds. `tool.execute(input, options)` in spec text since 18 December 2026, `Promise<DOMString>` in both |
| `JSON.stringify(tool)` | The dictionary’s own fields | `"{}"` |
| `{...tool}` | A copy of the fields | An empty object |
| `structuredClone(tool)` | Clones the dictionary | Throws a `DataCloneError`. `Tool` is not serializable |
| Stale tool after unregister and re-register under the same name | Could run the new tool | Execution rejects with `NotFoundError`, through `executeTool(oldTool)` in Chrome and `oldTool.execute()` in spec text |
| Two calls to `getTools()` | Distinct dictionaries | Distinct objects, never `===`, even while the tool stays registered |

The `null` defaults are in the `getTools()` steps: a missing schema or a missing annotations dictionary is stored as `null`, not left absent.[^appe-2] `JSON.stringify`, object spread and `structuredClone` are recorded as compatibility notes in the pull request, not as separate algorithms in the specification.[^appe-1] `JSON.stringify` and object spread copy enumerable own properties. The attributes live on the prototype, so stringify returns the string `"{}"` and a spread copies nothing. `structuredClone` throws a `DataCloneError` because the interface is not declared serializable.

Chrome’s documentation logs a tool and shows `source`, `title: ""` and `outputSchema: null`.[^appe-5] That is the inspector walking the getters. It is not the string `JSON.stringify` would produce.

Opaque-origin documents are not executable yet in the November text. If `tool.origin` is an opaque origin, execution rejects with `NotSupportedError`. Issue #349, which asks to allow that case, was still open on 23 November 2026 and was not re-checked in December. Pull request #348 makes the lookup by id, which is what a later change would need. It does not itself allow the call, and neither does moving execution onto the tool.[^appe-6]

## E.2 Reading a tool without breaking older Chrome

Read the attributes you need. Do not stringify the tool, do not spread it, and do not pass it to `postMessage` or `chrome.runtime.sendMessage`. Copy the fields into a plain object first. For the window, use `source` and fall back to `window` until Chrome 160 is stable.

**Listing E.1** `appendices/e-tool-interface/read-tool.js` — read a `Tool` on Chrome 160 and on earlier Chrome

```js
export async function readTools() {
  const tools = await document.modelContext.getTools();
  const readable = [];
  for (const tool of tools) {
    // `null` means the registering document is gone. `??` would replace
    // that null with `window`. Remove the `window` fallback when Chrome
    // 160 reaches Stable (5 January 2027).
    const source = tool.source !== undefined ? tool.source : tool.window;
    if (source == null) continue;
    readable.push({
      name: tool.name,
      title: tool.title,
      description: tool.description,
      origin: tool.origin,
      inputSchema: tool.inputSchema ?? null,
      outputSchema: tool.outputSchema ?? null,
      annotations: tool.annotations ?? null,
      source,
    });
  }
  return readable;
}
```

`tool.source !== undefined ? tool.source : tool.window` is the compatible read. On Chrome 160, `source` is a `WindowProxy` or `null`, and it is never `undefined`, so the expression does not read `window`. On earlier Chrome, `source` is `undefined`, so the expression is the old `window` member. `??` is the wrong operator here: it replaces `null` as well as `undefined`, and a `null` `source` means the registering document is no longer fully active. Listing E.1 drops that tool. Executing it rejects with `InvalidStateError`, which is the specification’s check for a document that is not fully active, before the internal id is consulted.[^appe-2] Listing E.1 itself did not change in December. It reads fields, and the fields did not move. What changed is the call you make afterwards:

```js
const text = typeof tool.execute === 'function'
  ? await tool.execute(input, { signal })          // spec text
  : await document.modelContext.executeTool(tool, input, { signal });  // Chrome trial
```

Both resolve to a JSON string in current spec text and in Chrome’s documented shape. A Chromium follow-up behind the `WebMCPv2` flag would resolve `tool.execute()` with the JavaScript value. I have not verified that in a build, so keep parsing, and keep tolerating a plain-string result from older Chrome.[^appe-dec]

Destructuring (`const { name } = tool`) does call the getters, so it still works. Spreading does not. The same split is why Listing 7.9 copies fields by name before it sends them to the extension’s service worker.

Keep the object from `getTools()` and execute through it, or pass it to `executeTool()` unchanged. A hand-built dictionary, and a shallow copy, worked in Chromium 156 because `RegisteredTool` was a dictionary and the browser looked the tool up by name (*observed*, October and November 2026). They are not `Tool` objects, a copy has no `execute()` method, and `executeTool()` will not accept them once Chrome is on the new interface. Holding an old `Tool` across an unregister-and-reregister is also wrong: the id refers to the registration that has gone, and the call rejects with `NotFoundError` instead of running the new tool.[^appe-2]

## E.3 What to change in existing code

1. Replace every read of `tool.window` with `tool.source !== undefined ? tool.source : tool.window`. Delete the fallback after 5 January 2027. Skip a `null` result.
2. Treat a missing schema or missing annotations as `null`, not as a missing property. `value ?? null` covers both Chrome generations.
3. Copy fields into a plain object before `JSON.stringify`, object spread, `postMessage` or `structuredClone`.
4. Keep the object `getTools()` returned. Execute with `tool.execute()` when that method exists and with `document.modelContext.executeTool(tool, …)` when it does not. Do not rebuild the object, and do not sniff a version to choose.
5. After a `toolchange`, call `getTools()` again. Do not reuse a `Tool` from before the change if the tool may have been replaced. A generic tool in the list has an empty description and `null` schemas. Filter it out of a model-facing catalog.
6. Keep testing the way Chapter 14 describes, and record the browser version and shape. Chromium 156, Chrome 160 and a `toolManager` build do not return the same surface.

Chapter 7 is the chapter that uses `getTools()` and execution. Appendix A is the IDL. Generic tool calling is no longer only a proposal. Its registration and execution parts are the spec shape above, and Appendix F separates them from the rest.

## E.4 A later Chrome 160 change

`waitForToolsUntil()` is not part of the `Tool` migration. Pull request #373 merged on 24 November 2026, five days after #348. Chrome exposes `Tool` starting in 160.0.8173.0. It exposes `waitForToolsUntil()` with `ModelContext` starting in 160.0.8185.0, canary of commit `dc7d570dff77eca05dae42b1fa6e3b816205a94f` on 25 November 2026.[^appe-7] Spec text then moved the method to `window.toolManager` on 14 December, with registration. A page that has learned to read `source` can still be missing the method, or find it on the other home. Call it through the helper in Listing 5.3, which feature-detects both.[^appe-dec]

The specification’s timeout is implementation-defined, and it removes the promise so the document’s tools are ready again. At that Chromium revision the renderer’s 10-second timer only logs a warning. The agent observation timeout also defaults to 10 seconds, and that timeout ends the agent’s wait. It does not mark the document ready. Chapter 5 has the steps. This appendix’s Chromium 156 limitation applies here too: no Chrome 160 probe was run.

## Notes

[^appe-1]: Dominic Farolino, “Introduce the `Tool` interface”, webmachinelearning/webmcp pull request #348 (opened 15 October 2026, merged 19 November 2026). The pull request description records the compatibility changes: missing `inputSchema` and `annotations` are `null` rather than `undefined`, `JSON.stringify(tool)` returns `"{}"`, object spread copies nothing, and `structuredClone(tool)` throws because `Tool` is not serializable. <https://github.com/webmachinelearning/webmcp/pull/348>
[^appe-2]: WebMCP specification, Draft Community Group Report, 23 November 2026, §4.2 ModelContext (`getTools()` returns `sequence<Tool>`, `executeTool()` takes a `Tool`) and §4.2.6 Tool Interface, including the `getTools()` steps that set a missing schema or annotations to `null`, the `source` getter, the `executeTool()` step that rejects with `InvalidStateError` when the registering document is not fully active, and the note that a stale `Tool` rejects with `NotFoundError` after an unregister-and-reregister (retrieved 23 November 2026). <https://webmachinelearning.github.io/webmcp/#tool-interface>
[^appe-3]: François Beaufort, “Support the WebMCP Tool interface”, GoogleChromeLabs/webmcp-extension pull request #105 (opened 18 November 2026, merged 23 November 2026). It states that `getTools()` returns `Tool` objects starting in Chrome 160.0.8173.0, and that a `tool.window` fallback can be removed when Chrome 160 reaches Stable. Chromium Dash records the linked commit in canary 160.0.8173.0 (retrieved 23 November 2026). The pull request’s helper is `tool.source ?? tool.window ?? null`; this appendix tests `!== undefined` so that a `null` `source` stays `null`. <https://github.com/GoogleChromeLabs/webmcp-extension/pull/105> <https://chromiumdash.appspot.com/commit/8d7371ff0e6e38bea93b9ff2bb594fb2b788fdbe>
[^appe-4]: Chromium release schedule, milestone 160: stable date 5 January 2027 (retrieved 23 November 2026). <https://chromiumdash.appspot.com/schedule>
[^appe-5]: Chrome for Developers, “WebMCP Imperative API”, “Discover tools” (page last updated 20 November 2026, retrieved 23 November 2026). The logged tool shows `source`, `title: ""` and `outputSchema: null`. <https://developer.chrome.com/docs/ai/webmcp/imperative-api>
[^appe-6]: webmachinelearning/webmcp issue #349, “Allow `executeTool()` to execute tools registered by opaque-origin documents”. The 23 November 2026 specification still rejects an opaque `Tool` origin with `NotSupportedError`, and its `executeTool()` steps still point at #349 as unresolved (retrieved 23 November 2026). <https://github.com/webmachinelearning/webmcp/issues/349>
[^appe-7]: webmachinelearning/webmcp pull request #373, merged 24 November 2026. Chromium Dash, commit `dc7d570dff77eca05dae42b1fa6e3b816205a94f`, canary 160.0.8185.0 (retrieved 27 November 2026). The commit removes the `WebMCPWaitForToolsUntil` runtime feature. <https://github.com/webmachinelearning/webmcp/pull/373> <https://chromiumdash.appspot.com/commit/dc7d570dff77eca05dae42b1fa6e3b816205a94f>
[^appe-dec]: December 2026 actualization, checked 23 December 2026. WebMCP specification text through pull request #429 (22 December 2026), including pull request #416 (14 December 2026, `window.toolManager`) and pull request #420 (18 December 2026, `Tool.execute(input, options)`, `Promise<DOMString>`, `ModelContext` left with `getTools()` and `ontoolchange`) <https://webmachinelearning.github.io/webmcp/> <https://github.com/webmachinelearning/webmcp/pull/420>. Chrome for Developers, “WebMCP API updates” (updated 14 December 2026) for the `Tool` interface and `waitForToolsUntil()` in Chrome 160 and stable on 5 January 2027, and “Imperative API” (updated 26 November 2026) for the flat trial shape <https://developer.chrome.com/docs/ai/webmcp/updates> <https://developer.chrome.com/docs/ai/webmcp/imperative-api>. Chromium `WebMCPv2` flag code and the planned JavaScript-value return from `tool.execute()` are from Chromium change text quoted in pull request #420. This appendix's suite was re-run on Chromium 156 on 23 December 2026 and passed, and `tool.execute()` was exercised against a `toolManager` mock. No Chrome 159, Chrome 160 or `toolManager` build was run. The Chromium 156 observations keep their October and November 2026 dates, with the December re-run recorded here.
