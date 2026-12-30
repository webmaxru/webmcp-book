# Appendix E: From RegisteredTool to Tool

> *“`Tool` objects can only be obtained from `getTools()`, and each one refers to the specific tool registration it was returned for.”*
>
> — WebMCP explainer, after pull request #348[^appe-1]

Pull request #348 merged on 19 November 2026. It replaced the `RegisteredTool` dictionary with a `Tool` interface. The published specification that includes it is the Draft Community Group Report dated 23 November 2026.[^appe-2] Chrome exposes the new object starting in version 160.0.8173.0.[^appe-3] Chrome 160 entered early stable on 9 December 2026 and reaches full stable on 5 January 2027.[^appe-4][^appe-dec] Until that date, code that also has to run on earlier Chrome needs the fallback in Listing E.1. December then gave the `Tool` object a second job in spec text. Since 18 December 2026 it carries execution itself, as `tool.execute(input, options)`, and `document.modelContext.executeTool()` is gone from spec text. Chrome’s trial shape keeps `executeTool()` and gives `Tool` no `execute()` method. This appendix covers both changes, because code that reads a `Tool` usually calls it next.

This book’s browser observations are dated Chromium 156 results from the trial API, October and November 2026.

## E.1 What changed

Discovery returns tools sorted by name: `new ToolSource(window).tools` in the specified API, `document.modelContext.getTools()` in the trial API. Each entry is a `Tool` interface object, not a dictionary.

**Table E.1 — `RegisteredTool` and `Tool`**

| | `RegisteredTool` (before Chrome 160.0.8173.0) | `Tool` (specification of 23 November 2026, Chrome 160.0.8173.0 and later) |
|---|---|---|
| Kind | Dictionary | Interface |
| Who creates it | Any script can build one | Only `getTools()` |
| Identity | `name` plus `window` | An internal id. A later tool with the same name is a different object |
| Window member | `window`, a `Window` | `source`, a `WindowProxy`, or `null` if the registering document is no longer fully active |
| Missing `inputSchema`, `outputSchema` or `annotations` | `undefined` (Chromium 156 omitted the member) | `null` |
| Missing `title` | `""` | `""`. The 23 November specification still has inline issue #224 on whether to drop that default. A generic tool also reads `""`, with `null` schemas and annotations |
| Execution | `tool.execute(input, options)` → `Promise<any>`, the JSON value | `document.modelContext.executeTool(tool, input, options)` → JSON string |
| `JSON.stringify(tool)` | The dictionary’s own fields | `"{}"` |
| `{...tool}` | A copy of the fields | An empty object |
| `structuredClone(tool)` | Clones the dictionary | Throws a `DataCloneError`. `Tool` is not serializable |
| Stale tool after unregister and re-register under the same name | Could run the new tool | Execution rejects with `NotFoundError`, through `executeTool(oldTool)` in Chrome and `oldTool.execute()` in spec text |
| Two calls to `getTools()` | Distinct dictionaries | Distinct objects, never `===`, even while the tool stays registered |

The `null` defaults are in the `getTools()` steps: a missing schema or a missing annotations dictionary is stored as `null`, not left absent.[^appe-2] `JSON.stringify`, object spread and `structuredClone` are recorded as compatibility notes in the pull request, not as separate algorithms in the specification.[^appe-1] `JSON.stringify` and object spread copy enumerable own properties. The attributes live on the prototype, so stringify returns the string `"{}"` and a spread copies nothing. `structuredClone` throws a `DataCloneError` because the interface is not declared serializable.

Chrome’s documentation logs a tool and shows `source`, `title: ""` and `outputSchema: null`.[^appe-5] That is the inspector walking the getters. It is not the string `JSON.stringify` would produce.

Opaque-origin documents are not executable yet in the specified text. If `tool.origin` is an opaque origin, execution rejects with `NotSupportedError`. Issue #349, which asks to allow that case, was still open on 23 November 2026 and was not re-checked in December. Pull request #348 makes the lookup by id, which is what a later change would need. It does not itself allow the call, and neither does moving execution onto the tool.[^appe-6]

## E.2 Reading a tool without breaking older Chrome

Read the attributes you need. Do not stringify the tool, do not spread it, and do not pass it to `postMessage` or `chrome.runtime.sendMessage`. Copy the fields into a plain object first. For the window, use `source` and fall back to `window` until Chrome 160 is stable.

**Listing E.1** `appendices/e-tool-interface/read-tool.js` — read a `Tool` on Chrome 160 and on earlier Chrome

```js
// Read the page's own tools, specified API first: ToolSource.tools on
// the specified API, document.modelContext.getTools() on the outgoing
// trial API. Tool fields are the same either way; annotations are
// enums on the specified API and booleans on the trial API.
export async function readTools() {
  let tools;
  if (typeof ToolSource === 'function') {
    const source = new ToolSource(window);
    if (!source.tools.length) {
      await new Promise((resolve) =>
        source.addEventListener('change', resolve, { once: true }));
    }
    tools = source.tools;
  } else {
    tools = await document.modelContext.getTools();
  }
  const readable = [];
  for (const tool of tools) {
    // `null` means the registering document is gone. `??` would replace
    // that null with `window`.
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

In the specified API `tool.execute()` resolves to the JSON value. In the trial API `executeTool()` resolves to a JSON string; parse it, or use Listing 5.3’s `executeAgentTool()`.

Destructuring (`const { name } = tool`) does call the getters, so it still works. Spreading does not. The same split is why Listing 7.9 copies fields by name before it sends them to the extension’s service worker.

Keep the object from `getTools()` and execute through it, or pass it to `executeTool()` unchanged. A hand-built dictionary, and a shallow copy, worked in Chromium 156 because `RegisteredTool` was a dictionary and the browser looked the tool up by name (*observed*, October and November 2026). They are not `Tool` objects, a copy has no `execute()` method, and `executeTool()` will not accept them once Chrome is on the new interface. Holding an old `Tool` across an unregister-and-reregister is also wrong: the id refers to the registration that has gone, and the call rejects with `NotFoundError` instead of running the new tool.[^appe-2]

## E.3 What to change in existing code

1. Replace every read of `tool.window` with `tool.source !== undefined ? tool.source : tool.window`. Delete the fallback after 5 January 2027. Skip a `null` result.
2. Treat a missing schema or missing annotations as `null`, not as a missing property. `value ?? null` covers both Chrome generations.
3. Copy fields into a plain object before `JSON.stringify`, object spread, `postMessage` or `structuredClone`.
4. Keep the object `getTools()` returned. Execute with `tool.execute()` when that method exists and with `document.modelContext.executeTool(tool, …)` when it does not. Do not rebuild the object, and do not sniff a version to choose.
5. After a `toolchange`, call `getTools()` again. Do not reuse a `Tool` from before the change if the tool may have been replaced. A generic tool in the list has an empty description and `null` schemas. Filter it out of a model-facing catalog.
6. Keep testing the way Chapter 14 describes, and record the browser version and shape. Chromium 156, Chrome 160 and a `toolManager` build do not return the same surface.

Chapter 7 is the chapter that uses `getTools()` and execution. Appendix A is the IDL. Generic tool calling is no longer only a proposal. Its registration and execution parts are the specified API above, and Appendix F separates them from the rest.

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
[^appe-dec]: Checked 30 December 2026. WebMCP Draft Community Group Report dated 24 December 2026 and repository text through pull request #445 (29 December): `ToolSource` discovery, `tool.execute()` resolving to a JSON value <https://webmachinelearning.github.io/webmcp/>.
