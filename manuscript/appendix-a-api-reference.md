# Appendix A: API Quick Reference (IDL, Attributes, Events, Errors)

> *“Tool execution errors are not exposed to the web.”*
>
> — WebMCP specification, §3 Supporting concepts[^appa-1]

This appendix collects the whole WebMCP surface in one spot, in both of its December 2026 shapes: the WebIDL, every dictionary member, the three events and their homes, the Permissions Policy feature and the exceptions each method can reject with. It doesn’t teach (the chapters do that), so each section points back to the chapter that explains the idea.

Listing A.1 is current spec text, read on 23 December 2026 through pull request #429 (22 December 2026). It is not the shape Chrome’s origin trial runs. Chrome 159 stable (8 December 2026) and Chrome 160 early stable (9 December, full stable scheduled 5 January 2027) register flat dictionaries on `document.modelContext`, execute with `document.modelContext.executeTool()`, and, in 160, wait with `document.modelContext.waitForToolsUntil()`. Spec text registers on `window.toolManager` with nested `naturalLanguageProperties`, executes with `tool.execute()`, waits on `window.toolManager`, and leaves `document.modelContext` with `getTools()` and `ontoolchange`. I have not verified `window.toolManager` in a Chrome stable or origin-trial build. Chromium code for the new shape sits behind an experimental `WebMCPv2` flag. The bridge in Listing 5.3 was exercised against a `toolManager` mock on 23 December 2026 (Chapter 14). Write the flat form and bridge it with Listing 5.3.[^appa-dec]

The road here, briefly. The 27 October 2026 draft is the draft the Chromium 156 probes were written against, and the 24 November 2026 draft was the previous pin for this appendix.[^appa-2] Pull request #254, merged 2 November 2026, added `outputSchema`. Pull request #348, merged 19 November, replaced `RegisteredTool` with the `Tool` interface. Pull request #373, merged 24 November, added `waitForToolsUntil()`. Pull request #404, merged 4 December, made `exposedTo` default to `[]`. Pull request #410, merged 8 December, made non-object schema and input serialization reject with `TypeError`. Pull request #416, merged 14 December, introduced `ToolManager`. Pull request #417, merged 16 December, made `naturalLanguageProperties` optional as a whole. Pull request #420, merged 18 December, moved execution onto `Tool`. Pull request #429, merged 22 December, drops a result whose serialization makes the document inactive. Appendix E is how to read both generations of `getTools()`, and Appendix F separates the generic-calling proposal from the part that landed.

Every behaviour marked “tested” was observed in Chromium 156.0.8078.4 with the `WebMCPTesting` feature switched on, which is what `chrome://flags/#enable-webmcp-testing` turns on in Chrome.[^appa-3] The probes behind the tables live in the book’s demos repository, in `appendices/a-api-reference/`, and I re-ran all 25 of them on 2 November 2026: they all passed, on that build, in the flat shape. Chrome 156 had reached stable on 20 October 2026, after the probed build.[^appa-23] The suite was re-run on Chromium 156 on 23 December 2026 and passed, 26 checks, in the flat shape. It was not re-run on Chrome 159, Chrome 160 or any `toolManager` build. Where Chromium 156 and current spec text disagree, the tables show both, and the Chromium column is dated.

## A.1 The interface at a glance

Listing A.1 is the specification’s IDL, through pull request #429. It’s short, and that tells you something: the whole imperative API is four methods across two homes, three events across two homes, and the `Tool` interface with execution on it.

**Listing A.1** `appendices/a-api-reference/webmcp.idl` — the WebMCP IDL in current spec text (through pull request #429, 22 December 2026). Chrome’s trial shape differs, see Table A.0

```webidl
partial interface Window {
  [SecureContext] readonly attribute ToolManager toolManager;
};

partial interface Document {
  [SecureContext, SameObject] readonly attribute ModelContext modelContext;
};

[Exposed=Window, SecureContext]
interface ToolManager : EventTarget {
  Promise<undefined> registerTool(ToolManagerTool tool,
      optional ToolManagerRegisterToolOptions options = {});
  undefined waitForToolsUntil(Promise<any> promise);
  attribute EventHandler ontoolactivated;
  attribute EventHandler ontoolcancel;
};

[Exposed=Window, SecureContext]
interface ModelContext : EventTarget {
  Promise<sequence<Tool>> getTools(optional ModelContextGetToolOptions options = {});
  attribute EventHandler ontoolchange;
};

dictionary ToolManagerTool {
  required DOMString name;
  NaturalLanguageProperties naturalLanguageProperties;
  required ToolExecuteCallback execute;
};

dictionary NaturalLanguageProperties {
  USVString title;
  required DOMString description;
  required object inputSchema;
  required object outputSchema;
  ToolAnnotations annotations;
};

dictionary ToolAnnotations {
  boolean readOnlyHint = false;
  boolean untrustedContentHint = false;
  boolean consequentialHint = false;
  boolean debugging = false;
};

dictionary ToolExecuteCallbackOptions {
  required AbortSignal signal;
};

callback ToolExecuteCallback = Promise<any> (object inputObject,
                                             ToolExecuteCallbackOptions options);

dictionary ToolManagerRegisterToolOptions {
  sequence<USVString> exposedTo = [];
  AbortSignal signal;
};

dictionary ModelContextGetToolOptions {
  sequence<USVString> fromOrigins;
};

dictionary ToolExecuteOptions {
  AbortSignal signal;
};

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

[Exposed=Window, SecureContext]
interface ToolActivatedEvent : Event {
  constructor(DOMString type, optional ToolActivatedEventInit eventInitDict = {});
  readonly attribute DOMString toolName;
};

dictionary ToolActivatedEventInit : EventInit {
  DOMString toolName = "";
};

[Exposed=Window, SecureContext]
interface ToolCancelEvent : Event {
  constructor(DOMString type, optional ToolCancelEventInit eventInitDict = {});
  readonly attribute DOMString toolName;
};

dictionary ToolCancelEventInit : EventInit {
  DOMString toolName = "";
};
```

**Table A.0 — The two shapes, December 2026**

| Surface | Chrome trial shape, runnable today (159 stable, 160 early stable) | Current spec text (through pull request #429, 22 December 2026) |
|---|---|---|
| Register | `document.modelContext.registerTool({ name, title?, description, inputSchema?, outputSchema? (159+), annotations?, execute }, { signal?, exposedTo? })` | `window.toolManager.registerTool({ name, naturalLanguageProperties?: { title?, description, inputSchema, outputSchema, annotations? }, execute }, { signal?, exposedTo = [] })` |
| Generic tool | No equivalent. Every tool is model-facing | Omit `naturalLanguageProperties`. Other documents can discover and execute it. The browser agent does not see it |
| Wait | `document.modelContext.waitForToolsUntil(promise)` (160+) | `window.toolManager.waitForToolsUntil(promise)` |
| Discover | `document.modelContext.getTools({ fromOrigins? })` | Same |
| Execute | `document.modelContext.executeTool(tool, input?, { signal })` | `tool.execute(input?, { signal })`. No `executeTool` in spec text |
| Events | `toolchange`, `toolactivated`, `toolcancel` on `document.modelContext` | `toolchange` on `document.modelContext`. `toolactivated` and `toolcancel` on `window.toolManager` |
| Policy | `tools`, default `'self'` | Same. `user-agent-tools` is not in spec text |

Five things in Listing A.1 matter more than the rest:

- **There are two entry points, and only one is in Chrome today.** `document.modelContext` hangs off `Document`, not `Navigator`, and only exists in secure contexts.[^appa-4] `window.toolManager` hangs off `Window` in spec text. There is one registry per document either way, so every iframe has its own. (Tested in Chromium 156: `'modelContext' in document` is `true` and `'modelContext' in navigator` is `false`.) Appendix D covers the move from `navigator`, and Chapter 5 covers bridging the two homes.
- **`naturalLanguageProperties` is optional, its members are not.** Omit the dictionary and the tool is generic. Supply it and `description`, `inputSchema` and `outputSchema` are all required inside it. `title` and `annotations` stay optional.
- **There is no `unregisterTool()`.** You unregister by aborting the `AbortSignal` you passed to `registerTool()`, on either home.[^appa-5]
- **`waitForToolsUntil()` returns `undefined`.** It records a promise. It does not wait, and `getTools()` does not wait for it either (Section A.3).
- **Results are strings.** `tool.execute()` and `executeTool()` both resolve with a `DOMString`, whatever the tool returned.[^appa-6][^appa-dec] A Chromium follow-up behind the `WebMCPv2` flag would resolve `tool.execute()` with the JavaScript value. That is not current spec text and was not verified in a build for this edition. How the string is produced is still a place where Chromium 156 and the draft disagree (Section A.5).

## A.2 `registerTool(tool, options)`

```js
// Chrome trial shape, and the form you write. Listing 5.3 bridges it.
await registerAgentTool(tool, { signal, exposedTo });

// Spec shape, for reference. Do not hand it a flat dictionary.
await window.toolManager.registerTool({
  name, execute,
  naturalLanguageProperties: { title, description, inputSchema, outputSchema, annotations },
}, { signal, exposedTo });
```

Registers one tool on the current document and returns a `Promise<undefined>` on either home. Tested, it resolves with `undefined` in Chromium 156 too.[^appa-5] Chapter 5 introduces it, and Chapter 6 covers annotations and the execute callback’s signal.

**Table A.1 — Tool members in both shapes**

| Member | Type | Chrome flat shape | Spec shape | Rule |
|---|---|---|---|---|
| `name` | `DOMString` | required | required | 1–128 characters, only ASCII letters and digits, `_`, `-` and `.`, and unique per document. Otherwise `InvalidStateError`. Checked even for a generic tool. |
| `title` | `USVString` | optional | optional in `naturalLanguageProperties` | A display name for the browser’s UI. `""` from `getTools()` when absent, including for a generic tool. |
| `description` | `DOMString` | required | required in `naturalLanguageProperties`, which is optional as a whole | Must not be empty when present, or `InvalidStateError`. Absent only on a generic tool, which the browser agent does not see. |
| `inputSchema` | `object` | optional | required in `naturalLanguageProperties` | Serialized with `JSON.stringify` at registration. A `toJSON()` that returns `undefined`, or a value that serializes to a non-object, rejects with `TypeError` (arrays accepted, pull request #410). An error `JSON.stringify` throws (a circular object, for example) is rethrown. Serializing can run script, so the name and fully-active checks run again afterwards. |
| `outputSchema` | `object` | optional from Chrome 159 | required in `naturalLanguageProperties` | JSON Schema describing expected tool output. Serialized at registration and exposed by `getTools()`. This does not settle whether execution rejects a mismatch (issue #92). |
| `execute` | `ToolExecuteCallback` | required | required | `(inputObject, { signal }) => any`, may return a promise. |
| `annotations` | `ToolAnnotations` | optional | optional in `naturalLanguageProperties` | See Table A.2. Absent on a generic tool. |

The rules in Table A.1 are the registration steps in current spec text and Chrome’s documented flat shape.[^appa-5][^appa-dec] I tested the flat rules in Chromium 156 in October and November 2026, and the browser agreed with the draft of the time. A name with a space, a 129-character name, an empty description and a duplicate name each rejected with `InvalidStateError`. A missing `execute`, a circular `inputSchema` and a `toJSON()` that returns `undefined` each rejected with `TypeError`. When `toJSON()` registered another tool with the same name, Chromium 156 killed the page’s renderer (see Table A.7). None of that was re-tested on Chrome 159, Chrome 160 or a `toolManager` build.

**Table A.2 — `ToolAnnotations` members (all `boolean`, default `false`)**

| Member | Meaning in the draft |
|---|---|
| `readOnlyHint` | The tool doesn’t modify any state and only reads data. |
| `untrustedContentHint` | The tool’s output contains data that is untrusted from the registering author’s point of view. |
| `consequentialHint` | Running the tool has significant, real-world or non-reversible consequences, such as booking a flight or transferring money. |
| `debugging` | The tool is meant for debugging and developer tooling rather than end-user interactions. Chrome’s documentation says it is available from Chrome 156.[^appa-24] |

The wording in Table A.2 paraphrases the draft’s dictionary descriptions.[^appa-7] The draft carries annotations through to `getTools()`, but it doesn’t say what an agent must do with them. That is the agent’s policy (Chapter 6). Since 20 October 2026 the security section also says it plainly: a malicious site can omit or misrepresent the hints, and keeping an agent safe from that is the agent’s job, not something the specification can enforce.[^appa-25] Two open pull requests would add to this table, see Section A.10.

**Table A.3 — Registration options members (`ToolManagerRegisterToolOptions` in spec text, `ModelContextRegisterToolOptions` in the flat shape)**

| Member | Type | Meaning |
|---|---|---|
| `signal` | `AbortSignal` | Aborting it unregisters the tool. If it’s already aborted, `registerTool()` rejects with the signal’s abort reason. |
| `exposedTo` | `sequence<USVString>`, default `[]` in spec text since pull request #404 (4 December 2026) | Origins of other documents in the same tree that may see and call this tool. An empty list means same-origin documents only. Each entry must parse as a URL with a potentially trustworthy origin, or the call rejects with `SecurityError`. |

Both members come from the registration steps.[^appa-5][^appa-8] Tested in Chromium 156 in October and November 2026: an already-aborted signal rejects with `AbortError` (the default abort reason), and `exposedTo: ['http://example.com']` rejects with `SecurityError: Only secure origins are allowed in the exposedTo list.` Unregistering a tool doesn’t cancel calls already in flight. Chrome’s documentation dates that behaviour to Chrome 153,[^appa-24] and Chapter 6 shows how to live with it.

## A.3 `waitForToolsUntil(promise)`

```js
waitForToolsUntil(toolsUpdated);   // Listing 5.3 helper, either home
// Chrome 160: document.modelContext.waitForToolsUntil?.(toolsUpdated)
// Spec text:  window.toolManager.waitForToolsUntil(toolsUpdated)
```

The method was added on 24 November 2026 on `ModelContext` and moved to `ToolManager` in spec text on 14 December, with registration. Chrome 160 documents it on `document.modelContext`.[^appa-dec] Its non-normative description is: the method “signals that the document is asynchronously registering or updating its tools, and that tool consumers should wait until `promise` settles (or a timeout elapses) before reading the document’s tools. Multiple promises can be registered; the document’s tools are considered ready once all registered promises have settled.”[^appa-30]

The normative steps, in order:[^appa-30]

1. If the document is not fully active, throw an `InvalidStateError` `DOMException`.
2. If the document is not allowed to use the `tools` feature, throw a `NotAllowedError` `DOMException`.
3. Append `promise` to the model context’s pending tool-readiness promises.
4. Set the document’s `tools ready` flag to true when that set is empty, and to false otherwise.
5. When the promise fulfills or rejects, remove it and update the flag.
6. In parallel, wait an implementation-defined time, then queue a task that removes the promise and updates the flag, even if the promise has not settled.

The return type is `undefined`. Awaiting the call returns immediately. The wait is for the user agent’s observation, not for the caller. `getTools()`’s steps do not read `tools ready`. Pull request #373 says wiring that wait into `getTools()`, and changing `toolchange` dispatch, is deferred.[^appa-30]

Each observation’s tool collection includes the boolean. The draft says a browser agent can use it, with its own heuristics and timeouts, to decide whether to act or to wait for a later observation. Toggling the flag does not by itself cause an observation. The flag’s initial value is `true`. An inline issue, #328, says it should start false unless the document is not allowed to use `tools`. That issue was still open on 27 November 2026. The lifecycle point is not chosen.[^appa-30]

Chrome at commit `dc7d570dff77eca05dae42b1fa6e3b816205a94f` (25 November 2026, canary 160.0.8185.0) does not implement step 6 as a return to ready. The renderer ignores a promise that has already settled. The first unsettled promise sets script tools not ready and starts a 10-second timer that logs a console warning. The warning says agents may stop waiting. The actor observation timeout `kActorObservationDelayTimeout` defaults to 10 seconds and ends the agent’s wait. It does not clear the document’s not-ready state. The commit ships the method by deleting the `WebMCPWaitForToolsUntil` runtime flag, so the method is exposed wherever `ModelContext` is. The same revision reports a frame as loading until `DOMContentLoaded`. That loading state is Chromium’s `GetScriptToolsReadyState`, not the specification’s initial `true`. None of this was run in a browser for this book.[^appa-31]

`Promise.all()` rejects, and therefore settles, at the first failed `registerTool()`. If that is the only promise you passed, step 5 marks the document ready while other registrations are still pending. `Promise.allSettled()` waits for all of them. A retry or a rollback `abort()` has to be inside the promise. Listing 5.7 puts that abort inside the promise. Listing 10.12 waits with `Promise.allSettled()` on a route change and leaves a successful registration in place. Listings 5.7, 10.12 and 17.2 catch the synchronous `InvalidStateError` or `NotAllowedError` from steps 1 and 2. On those two errors the batch promise still returns to the caller. Before 160.0.8185.0, optional chaining skips a missing method.

## A.4 `getTools(options)` and `Tool`

```js
const tools = await document.modelContext.getTools({ fromOrigins });
```

Returns the tools an in-page agent may see. To be precise: the tools of every document in the tab’s frame tree that is allowed the `tools` feature, is same-origin with the caller or listed in `fromOrigins`, and has exposed the tool to the caller’s origin. The list is sorted by `name`.[^appa-9] The browser’s own agent doesn’t use this method (it has an internal mechanism).[^appa-6] Chapter 7 builds an in-page agent on it.

**Table A.4 — `Tool` members, as `getTools()` returns them (23 November 2026)**

| Member | Type | Notes |
|---|---|---|
| `name` | `DOMString` | As registered. |
| `title` | `DOMString` | The empty string when no title was given (tested: `""` in Chromium 156). |
| `description` | `DOMString` | As registered. `""` for a generic tool registered without `naturalLanguageProperties`. |
| `inputSchema` | `object` or `null` | Parsed back from the stored JSON string. `null` when none was given, and always `null` for a generic tool. Chromium 156 omitted the member instead. |
| `outputSchema` | `object` or `null` | Parsed back from the stored JSON string. `null` when none was given, and always `null` for a generic tool. Chromium 156 dropped it. |
| `execute` | method, spec shape only | `tool.execute(input?, { signal })`, `Promise<DOMString>`. Absent on a Chrome trial `Tool`, where execution is `document.modelContext.executeTool(tool, …)`. Feature-detect it. Do not assume it from the presence of `source`. |
| `source` | `WindowProxy` or `null` | The registering document’s window, or `null` if that document is no longer fully active. The member was `window` before Chrome 160.0.8173.0. |
| `origin` | `USVString` | That document’s serialized origin. |
| `annotations` | `object` or `null` | `null` when the tool was registered without annotations. |

`fromOrigins` follows the same rule as `exposedTo`: every entry must be a URL with a potentially trustworthy origin, or `getTools()` rejects with `SecurityError`.[^appa-10] Tested: an insecure origin and a string that isn’t a URL both reject that way in Chromium 156.

> **Still in flux: what an empty title looks like**
>
> The draft fills a missing `title` with the empty string, and an inline issue in the `getTools()` steps asks whether to leave the member out instead.[^appa-9] Issue #224, “Tool `title` and `inputSchema`: what to expose when not provided?”, opened on 21 July 2026, was still open on 2 November 2026.[^appa-11] Test for a falsy title rather than for `undefined` or `""` specifically.

### Output schemas and validation

`outputSchema` is a JSON Schema for the result, optional and flat in Chrome 159 and required inside `naturalLanguageProperties` in spec text. The specification expects a conforming value, but does not currently require `executeTool()` or `tool.execute()` to reject a mismatch. Issue #92 remains open. An agent harness should validate before passing results to a model; on mismatch, return a clear error and do not include the malformed payload. A flat tool without an output schema remains valid in Chrome and may return unstructured text. A generic tool has no output schema and no model to protect.[^appa-output-schema][^appa-dec]

## A.5 Execution: `tool.execute(inputObject, options)` and `executeTool(tool, inputObject, options)`

```js
const text = typeof tool.execute === 'function'
  ? await tool.execute({ query: 'tent' }, { signal })          // spec text
  : await document.modelContext.executeTool(tool, { query: 'tent' }, { signal });  // Chrome trial
```

Runs a tool on the document that registered it and resolves with the result as a string in both shapes. `tool` is a `Tool` from `getTools()`. The algorithm uses an internal id that script cannot read, and the tool’s internal window reference. If that document is no longer fully active, the call rejects with `InvalidStateError` before the id is consulted. The public `source` getter is `null` in that same case. If the id is gone, or the tool is not exposed to the caller, the call rejects with `NotFoundError`. A hand-made dictionary is not a `Tool`, has no `execute()` method, and cannot reach a tool. A `Tool` from a registration that has since been replaced rejects with `NotFoundError`, and re-registering the same name does not revive it. Before Chrome 160 the argument was a `RegisteredTool` dictionary and the lookup used `name` and `window` (Appendix E). A missing `inputObject` becomes `{}`. An input that serializes to a non-object rejects with `TypeError` since pull request #410, arrays accepted. The options take one member, `signal` (`ToolExecuteOptions` in spec text, `ModelContextExecuteToolOptions` in the flat shape): aborting it rejects the promise with the signal’s reason and cancels the execution in the target document.[^appa-6][^appa-dec] Chrome’s documentation adds one case the draft doesn’t spell out: when the tool triggers a navigation, the call returns `null` instead of a result.[^appa-24] Spec text adds the mirror case in pull request #429: a result whose serialization makes the document inactive is dropped. Pass an object as `inputObject`, too. Chrome deprecated JSON-string input arguments in Chrome 155.[^appa-24]

**Table A.5 — What execution resolves with (Chromium column tested, Chromium 156, October and November 2026)**

| The tool’s `execute` returns | Draft | Chromium 156 |
|---|---|---|
| An object, `{ got: { a: 1 } }` | Its JSON string | `'{"got":{"a":1}}'` |
| A string, `'plain'` | Its JSON string, `'"plain"'` | `'plain'` (not JSON-quoted) |
| `undefined` | Rejects: “unserializable result”, `OperationError` | Resolves with `'undefined'` |
| A `BigInt`, `10n` | Rejects: “unserializable result”, `OperationError` | Resolves with `'10'` |

The draft’s column follows its execution steps. They serialize whatever the tool’s promise fulfils with to a JSON string and treat a failure to do so (`JSON.stringify` throws or yields `undefined`) as the “unserializable result” error.[^appa-6][^appa-1] Chapter 5 recommends returning a small, flat object, which behaves the same everywhere.

> **Still in flux: which column is right**
>
> Issue #361, opened on 23 October 2026, reports the same mismatch in stable Chrome 156.0.8078.48 and in Chrome 158.0.8119.0, and notes that the web-platform-tests follow Chrome. On 26 October François Beaufort, one of the people who wrote these steps, answered: “The WPT assertions are wrong, and so is Chrome. A tool that returns "hi" should resolve to '"hi"'.” In the same thread he suggests that `undefined` should map to `null`, so the result becomes the string `"null"`, instead of rejecting. Nothing was merged as of 2 November 2026.[^appa-26] So the plain-string row will most likely move to the draft’s column, and the `undefined` row may change in both. Return objects and you won’t notice either change.

## A.6 Events

There are three events, split across two homes in spec text and on one home in Chrome’s trial shape. Each has an `on…` handler attribute on its home object as well.[^appa-12][^appa-dec]

**Table A.6 — Events and their homes**

| Event | Interface | Fired at | When | Tested, Chromium 156 |
|---|---|---|---|---|
| `toolchange` | `Event` | `document.modelContext` of each document in the tree that can see the changed tool, both shapes | A tool is registered or unregistered | Fires once per registration and once per unregistration |
| `toolactivated` | `ToolActivatedEvent` (`toolName`) | `document.modelContext` in Chrome 156 and later documentation, `window.toolManager` in spec text, in the tool’s document | After invoking `execute` (spec text since pull request #371, 9 November 2026) | Fires once per `executeTool()` call, after `execute` starts |
| `toolcancel` | `ToolCancelEvent` (`toolName`) | Same two homes as `toolactivated` | A pending execution is cancelled (the tool’s `signal` is aborted first) | Fires when the caller aborts, and the tool’s `signal` aborts too |

The firing rules in Table A.6 are from the draft’s `toolchange` notification steps, its execution steps and its cancellation steps.[^appa-12][^appa-13] The draft warns that `toolchange` is queued from parallel steps, so you can’t rely on its timing relative to other tasks.[^appa-13] It still fires once per registration and once per unregistration. Issue #374, open on 27 November 2026, asks whether a batch should fire once. Pull request #373 records that question and does not change the firing.[^appa-32] `ToolActivatedEvent` and `ToolCancelEvent` were added to the draft on 17 September 2026.[^appa-14] Listen for `toolchange` on `document.modelContext` in both shapes. For the other two, listen where registration lives, as Listing 6.5 does. Chrome’s documentation says that `window.ontoolactivated` and `window.ontoolcancel` are not supported from Chrome 156, and that both events are non-cancelable. In spec text the handler attributes are `window.toolManager.ontoolactivated` and `window.toolManager.ontoolcancel`, which is a different `window` property from the unsupported one.[^appa-21][^appa-dec]

## A.7 Permissions Policy

`registerTool()` on either home, `getTools()`, execution on either shape and `waitForToolsUntil()` on either home are gated on the policy-controlled feature `tools`, whose default allowlist is `'self'`. The proposed `user-agent-tools` rename is not in current spec text.[^appa-15][^appa-dec] The promise-returning methods reject a promise. `waitForToolsUntil()` throws (Section A.3). In practice:

- A same-origin iframe can use the API. A cross-origin iframe can’t, unless the embedder delegates the feature with `<iframe allow="tools">`.
- `Permissions-Policy: tools=()` on a response turns the API off for that document and every frame inside it. The draft lists this header as a mitigation for pages where WebMCP isn’t an intended capability.[^appa-16]
- A document without the feature gets `NotAllowedError` from `registerTool()`, `getTools()` and execution, and from `waitForToolsUntil()` as a throw. `getTools()` in other documents skips it.[^appa-9][^appa-10][^appa-30]

Tested in Chromium 156 in October and November 2026: with `Permissions-Policy: tools=()`, `document.featurePolicy.allowsFeature('tools')` is `false` and `registerTool()`, `getTools()` and `executeTool()` reject with `NotAllowedError`. `waitForToolsUntil()` was not in those probes. A cross-origin iframe without `allow="tools"` gets `NotAllowedError` from `registerTool()`. With `allow="tools"` and `exposedTo` naming the parent, the parent sees the frame’s tool through `getTools({ fromOrigins })`, and without `fromOrigins` it doesn’t.

Those three switches (the embedder’s `allow="tools"`, the provider’s `exposedTo` and the consumer’s `fromOrigins`) now have a name in the specification. Since 27 October 2026 §6.3.4, “Interaction with the Same-Origin Policy”, describes them as “Enforcing Same-Origin Isolation via Two-Sided Opt-In”, three independent gates that all have to say yes. That section replaced the to-do note the first edition pointed at.[^appa-27] Chapter 7 covers the three opt-ins in detail.

## A.8 Errors

The draft names five platform failures for a tool execution and maps each one to an exception name. Callers only ever see the exception name.[^appa-1] Other exceptions come from the method steps themselves, including the December `TypeError` for non-object serialization.[^appa-5][^appa-6][^appa-9][^appa-dec] Table A.7 puts all of them next to what Chromium 156 did in October and November 2026. If you read only one table in this appendix, make it this one.

**Table A.7 — Exception names: current spec text vs Chromium 156 with WebMCPTesting (tested October and November 2026)**

| Situation | Method | Draft | Chromium 156 |
|---|---|---|---|
| Document not fully active | `registerTool()`, `getTools()`, execution | `InvalidStateError` (a rejected promise) | not tested |
| Document not fully active | `waitForToolsUntil()` | throws `InvalidStateError` | not in the Chromium 156 probes |
| `tools` feature not allowed (header or missing `allow`) | `registerTool()`, `getTools()`, execution | `NotAllowedError` (a rejected promise) | `NotAllowedError` ✓ |
| `tools` feature not allowed | `waitForToolsUntil()` | throws `NotAllowedError` | not in the Chromium 156 probes |
| Bad name, duplicate name, or empty description when `naturalLanguageProperties` is present | `registerTool()` | `InvalidStateError` | `InvalidStateError` ✓ for the flat shape |
| `naturalLanguageProperties` present but missing `description`, `inputSchema` or `outputSchema` | `registerTool()` (spec shape) | `TypeError` (Web IDL conversion) | not applicable to the flat shape, not tested in a browser. The book's helper throws `TypeError` before registration, exercised against a `toolManager` mock on 23 December 2026 |
| Schema or execution input serializes to a non-object, for example `toJSON()` returns `1` | `registerTool()`, execution | `TypeError` since pull request #410 (8 December 2026). Arrays are accepted | not tested. Chromium 156 rejected non-object input with `TypeError` |
| `inputSchema` can’t be serialized, or `execute` is missing | `registerTool()` | `TypeError` (rethrown) | `TypeError` ✓ |
| Another tool with the same name registered while `inputSchema` is serialized | `registerTool()` | `InvalidStateError` (added 15 October 2026) | **The browser kills the page’s renderer** (a known bug)[^appa-22] |
| Already-aborted `signal` | `registerTool()`, execution | The signal’s abort reason | The abort reason ✓ (`AbortError`, or your own reason) |
| Insecure or unparsable origin in `exposedTo` / `fromOrigins` | `registerTool()`, `getTools()` | `SecurityError` | `SecurityError` ✓ |
| `tool.origin` is opaque (`"null"`) or unparsable | execution | `NotSupportedError` | `NotSupportedError` ✓ |
| `inputObject` can’t be serialized to JSON (a circular object) | execution | The `JSON.stringify` error (rethrown) | `TypeError` ✓ |
| Target document has no navigable (detached), or is in another tab | execution | `InvalidStateError` | not tested |
| Tool not registered (unregistered, stale `Tool`, or a forged `name`) | execution | `NotFoundError` | **`UnknownError`** |
| `tool.origin` doesn’t match the target document | execution | `NotFoundError` | **`UnknownError`** |
| Tool not exposed to the caller’s origin | execution | `NotFoundError` | not tested directly (the tool isn’t in `getTools()`) |
| Input can’t be parsed into an object | execution | `DataError` in the October draft, `TypeError` up front for non-object serialization since pull request #410 | not tested |
| The tool’s `execute` throws or rejects | execution | `OperationError` | **`UnknownError`** |
| The result can’t be serialized, or serializing it makes the document inactive (pull request #429) | execution | `OperationError` | **Resolves** (Table A.5) |
| Target document unloaded mid-call (iframe removed) | execution | `AbortError` | **`UnknownError`** |
| Caller aborts the `signal` mid-call | execution | The signal’s abort reason | `AbortError` ✓, and `toolcancel` fires |

A ✓ means Chromium agrees with the draft, and bold marks a difference. Chromium’s `UnknownError` comes with two different messages. For a tool that threw, it says “Tool was executed but the invocation failed. For example, the script function threw an error”. For a missing or forged tool and for a removed frame, it says “The operation failed for an unknown transient reason (e.g. out of memory).” The messages aren’t part of any contract, so don’t parse them.

Chapter 7 observed the same `UnknownError` for forged names and origins and for a frame that went away mid-call, and the same `NotAllowedError` under a blocking policy. Until Chromium and the draft line up, I treat the two names as one family, and Listing A.2 does exactly that.

**Listing A.2** `appendices/a-api-reference/classify-tool-error.js` — classifying an execution rejection under both current spec text and Chromium 156

```js
// Listing A.2: classify an execution rejection (tool.execute() in spec text,
// executeTool() in Chrome's trial shape) in a way that works with both
// the draft's exception names (since 8 October 2026) and Chromium 156's.
export function classifyToolError(err) {
  const name = err && err.name;
  switch (name) {
    case 'AbortError':
      return { kind: 'cancelled', retry: false };   // caller's signal, or (draft) target unloaded
    case 'NotAllowedError':
      return { kind: 'blocked', retry: false };     // "tools" Permissions Policy says no
    case 'SecurityError':
      return { kind: 'bad-origin', retry: false };  // exposedTo / fromOrigins not secure
    case 'NotFoundError':                           // draft: tool gone or not exposed
    case 'InvalidStateError':                       // document inactive or other tab
      return { kind: 'gone', retry: true };         // re-read getTools(), then retry
    case 'OperationError':                          // draft: the tool threw or rejected
    case 'UnknownError':                            // Chromium 156: all of the above
      return { kind: 'failed', retry: true };
    case 'TypeError':                               // non-object schema or input
      return { kind: 'bad-input', retry: false };  // fix the call, do not retry it
    default:
      return { kind: 'error', retry: false };
  }
}
```

> **Still in flux: exception names**
>
> Chromium’s `UnknownError` isn’t a bug against some old idea. It is what the draft itself said until recently. Until 8 October 2026 the execution steps rejected with `UnknownError` in each of these cases, next to an inline issue asking for “more granular errors than UnknownError”. A pull request merged that day replaced it with the specific names in Table A.7 and added the tool execution error table.[^appa-17] Chromium 156 still behaves the way the draft read before that change. Expect the right-hand column of Table A.7 to move toward the draft, and key error handling on families (Listing A.2), not on single names.

> **Still in flux: what `registerTool()` resolves with**
>
> Issue #234, “registerTool should return registered tool instead of undefined”, opened on 29 July 2026, was still open on 2 November 2026.[^appa-18] Code that ignores the resolved value, as every listing in this book does, won’t break either way. The `Tool` interface is already in the draft (Appendix E), and December gave it an `execute()` method without changing what registration resolves to. This appendix has not re-checked #234 since 2 November.

## A.9 The declarative attributes (removed from the specification)

Chapter 8 covers the declarative API: HTML attributes that turn a `<form>` into a tool. It was removed from the specification on 8 October 2026 and is absent from current spec text.[^appa-19][^appa-dec] The project README calls it a “future exploration” that “is not part of the specification at this time”, and its explainer stays in the repository.[^appa-20] Chrome’s documentation still describes it, with `toolactivated` and `toolcancel` on `document.modelContext`, and Chromium 156 shipped it behind the same flag (*tested*).[^appa-21] The explainer’s own open question already asked whether declarative events should fire at `ModelContext` or at the `<form>`.[^appa-28] Where they would fire in a `toolManager` world is not defined in current spec text. That is an open question, not a detail to guess at.

**Table A.8 — Declarative API surface: removed from the spec on 8 October 2026, still in Chrome’s trial**

| Surface | Where | What it does (Chrome documentation) |
|---|---|---|
| `toolname` | `<form>` | Names the tool and registers the form as a tool. |
| `tooldescription` | `<form>` | Describes the tool. |
| `toolparamdescription` | form controls | Becomes the property’s `description` in the generated JSON Schema. |
| `toolautosubmit` | `<form>` | Submits the form when the agent calls the tool. Without it, the user clicks Submit. |
| `SubmitEvent.agentInvoked` | event | `true` when an agent triggered the submission. |
| `SubmitEvent.respondWith(promise)` | event | Hands the browser a promise for the form’s result. |
| `:tool-form-active`, `:tool-submit-active` | CSS | Match the form and its submit button while an agent is using them. |

The rows in Table A.8 are from Chrome’s declarative API page (published 18 May 2026, last updated 25 September 2026, unchanged on 2 November 2026).[^appa-21] Tested in Chromium 156: a `<form toolname="search_availability" tooldescription="Find free tables">` with a required `date` input and a required `number` input (`min="1" max="12"`) shows up in `getTools()` as a tool with a generated schema: `date` becomes `{ type: 'string', format: 'date' }`, `partySize` becomes `{ type: 'number', minimum: 1, maximum: 12, multipleOf: 1 }`, and both are listed in `required`.

> **Still in flux: the declarative API**
>
> Removed from the specification doesn’t mean removed from Chrome. Use the attributes only behind feature detection, keep an imperative tool for the same action, and check Chapter 8 and the Chrome page before you rely on them.

## A.10 What landed, and proposals that would still change this page

The generic-calling explainer is no longer only a proposal. It merged on 2 December 2026 (pull request #375), and its first part entered spec text on 14 and 18 December: `window.toolManager`, nested `naturalLanguageProperties`, generic tools, and `tool.execute()`. Appendix F separates that from the rest. Discovery on `Window`, a `ToolObserver`, the `user-agent-tools` policy rename, workers and passing a `Tool` through `postMessage` are not in current spec text.[^appa-dec]

**Table A.9 — Open proposals against the API, as last checked for this appendix**[^appa-29]

| Proposal | State in the sources checked | What it would change | What it means for your code |
|---|---|---|---|
| Generic calling, remainder (#375 explainer, merged 2 December 2026) | Explainer merged. Registration and execution parts in spec text. Discovery, workers and policy rename not in spec text on 23 December 2026 | `getTools()` on `Window`, `ToolObserver`, `user-agent-tools`, worker tools | Write to Table A.0. Feature-detect homes. Appendix F. |
| #204, “Replace requestUserInteraction with requestUserInput” | Open on 2 November 2026, not re-checked in December | A way for a tool to ask the user for input through the agent, with `interactive`, `form` and `url` modes, aligned with MCP elicitation | Additive. Until it lands, confirmation stays in your own page (Chapter 13). |
| #355, “Clarify annotation defaults and add openWorldHint” (draft) and #358, “Say that a hint a tool leaves out is not an assurance” | Open on 2 November 2026, not re-checked in December. No fifth annotation in spec text read on 23 December | A fifth annotation and clearer wording on what a missing hint means | Additive. The second one is prose only. |
| `tool.execute()` resolving with a JavaScript value | Chromium follow-up intent behind the `WebMCPv2` flag, quoted in pull request #420. Spec text still says `Promise<DOMString>` | The return type of execution in the spec shape | Keep parsing a string, and tolerate a plain-string result, until a build and the spec agree. |

> **Tip:** Watching these is cheap. Subscribe to the open pull requests on GitHub, and re-run the probes in `appendices/a-api-reference/` whenever one of them merges or a new Chrome version reaches stable. The checks named “Chromium differs” are written to fail on purpose when Chromium catches up with the draft. Chrome 160 changes the shape of `getTools()` even though those probes were written for Chromium 156 (Appendix E), and a `toolManager` probe still needs a build that exposes it outside a flag.

## A.11 Summary

- The API has two shapes in December 2026. Chrome 159 and 160 run the flat shape: `document.modelContext.registerTool()`, `document.modelContext.waitForToolsUntil()` in 160, `document.modelContext.getTools()` and `document.modelContext.executeTool()`, with all three events on `document.modelContext`. Current spec text, through pull request #429 (22 December 2026), registers and waits on `window.toolManager`, discovers on `document.modelContext`, executes with `tool.execute()`, and splits the events between the two homes. `getTools()` returns `Tool` objects in both. It does not wait for `waitForToolsUntil()`.
- Write the flat tool and bridge it with Listing 5.3. In spec text `naturalLanguageProperties` is optional as a whole and required in its members: `description`, `inputSchema` and `outputSchema`. Omitting it registers a generic tool that other documents can call and the browser agent cannot see. In Chrome both schemas are optional, `outputSchema` from 159.
- Unregister by aborting the signal. There’s no `unregisterTool()`, `provideContext()` or `clearContext()` any more (Appendix D).
- The `tools` Permissions Policy feature, default `'self'` and not renamed, gates every method on either home. The promise-returning methods reject with `NotAllowedError`. `waitForToolsUntil()` throws it. Cross-origin access needs all three opt-ins, which the draft calls two-sided opt-in.
- `exposedTo` defaults to `[]`, same-origin only. `exposedTo` and `fromOrigins` accept only potentially trustworthy origins. Anything else is a `SecurityError`.
- A schema or execution input that serializes to a non-object rejects with `TypeError` in current spec text, arrays accepted. Chromium 156 reported most execution failures as `UnknownError` where the draft says `NotFoundError`, `OperationError` or `AbortError`, and resolved results the draft would reject or quote (*tested*, October and November 2026). Handle errors by family and return objects.
- The declarative form attributes left the specification on 8 October 2026, are absent from current spec text, and still work in Chrome’s trial. Their event home under `toolManager` is undefined.
- `outputSchema` is `null` on a `Tool` when the tool was registered without one, including every generic tool. What could still change this page: the rest of generic calling (Appendix F), `requestUserInput` (#204), `openWorldHint` (#355), and a JavaScript-value return from `tool.execute()`. None of those is in spec text read on 23 December 2026, and `window.toolManager` was not verified in a Chrome stable or trial build.

[^appa-1]: WebMCP specification, Draft Community Group Report, 27 October 2026, §3 Supporting concepts: the tool execution error table (“tool not found” → `NotFoundError`, “invalid input” → `DataError`, “tool rejected” and “unserializable result” → `OperationError`, “target document unloaded” → `AbortError`) and the note that tool execution errors are not exposed to the web (retrieved November 2026). <https://webmachinelearning.github.io/webmcp/#tool-execution-error>
[^appa-2]: WebMCP specification, Draft Community Group Report dated 24 November 2026, editors Brandon Walderman (Microsoft), Khushal Sagar (Google), Dominic Farolino (Google) and Samuel Dallstream (Microsoft), published by the W3C Web Machine Learning Community Group (retrieved 27 November 2026). The 27 October 2026 IDL index matched the 15 October 2026 draft. Pull request #348 (merged 19 November 2026) replaced `RegisteredTool` with `Tool`. Pull request #373 (merged 24 November 2026) added `waitForToolsUntil()`. <https://webmachinelearning.github.io/webmcp/>
[^appa-3]: Chrome for Developers, “WebMCP” overview (published 18 May 2026, last updated 7 October 2026), section “Local WebMCP”: the `chrome://flags/#enable-webmcp-testing` flag (retrieved November 2026). <https://developer.chrome.com/docs/ai/webmcp>
[^appa-4]: WebMCP specification, §4.1 Extensions to Document and the IDL index: `partial interface Document { [SecureContext, SameObject] readonly attribute ModelContext modelContext; }`. <https://webmachinelearning.github.io/webmcp/#idl-index>
[^appa-5]: WebMCP specification, §4.2, the `registerTool(tool, options)` method steps: the “tools” check, the name, description and duplicate checks, `inputSchema` serialization and the checks repeated after it, the already-aborted signal, `exposedTo` parsing, and the abort steps that unregister the tool. <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-registertool>
[^appa-6]: WebMCP specification, §4.2, the non-normative description of `executeTool()` (it resolves to the stringified result, and an omitted argument becomes an empty object) and the `executeTool(tool, inputObject, options)` method steps (including the rethrown error when `inputObject` can’t be serialized, and `InvalidStateError` when the target document has no navigable). <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-executetool>
[^appa-7]: WebMCP specification, §4.2.1, the `ToolAnnotations` dictionary descriptions. <https://webmachinelearning.github.io/webmcp/#dictdef-toolannotations>
[^appa-8]: WebMCP specification, §4.2.3 ModelContextRegisterToolOptions Dictionary: `exposedTo` is “an array of origins that control which documents this tool is exposed to, in the current document’s tree”, and `signal` “unregisters the tool when aborted”. <https://webmachinelearning.github.io/webmcp/#dictdef-modelcontextregistertooloptions>
[^appa-9]: WebMCP specification, §4.2, the `getTools(options)` method steps: traversal of the inclusive descendant navigables, the “tools” check per document, the same-origin-or-`fromOrigins` check, the exposure check, the empty-string `title` with its inline reference to issue #224, and sorting by name. <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-gettools>
[^appa-10]: WebMCP specification, §4.2.4 ModelContextGetToolOptions Dictionary and the `getTools()` steps (`SecurityError` for an origin that fails to parse or is not potentially trustworthy). <https://webmachinelearning.github.io/webmcp/#dom-modelcontextgettooloptions-fromorigins>
[^appa-11]: “Tool `title` and `inputSchema`: what to expose when not provided?”, webmachinelearning/webmcp issue #224, opened 21 July 2026, still open on 2 November 2026. <https://github.com/webmachinelearning/webmcp/issues/224>
[^appa-12]: WebMCP specification, §4.3 Events, §4.3.1 ToolActivatedEvent Interface and §4.3.2 ToolCancelEvent Interface. <https://webmachinelearning.github.io/webmcp/#events>
[^appa-13]: WebMCP specification: the steps that notify documents of a tool change (including the note on `toolchange` timing), the execute-callback steps that fire `toolactivated`, and the steps that cancel a pending tool execution and fire `toolcancel`. <https://webmachinelearning.github.io/webmcp/#eventdef-modelcontext-toolcancel>
[^appa-14]: webmachinelearning/webmcp commit f5645e9, “Add `ToolActivatedEvent` and `ToolCancelEvent` event interfaces (#245)”, committed 17 September 2026 (repository history read 15 October 2026). <https://github.com/webmachinelearning/webmcp/commit/f5645e9aea51eb589599f181d104a2f49430608e>
[^appa-15]: WebMCP specification, §4.4 Permissions policy integration: the policy-controlled feature “tools” with a default allowlist of `'self'`. <https://webmachinelearning.github.io/webmcp/#permissions-policy>
[^appa-16]: WebMCP specification, §6.4.1 Disabling WebMCP with Permissions Policy. <https://webmachinelearning.github.io/webmcp/#mitigation-disable-permissions-policy>
[^appa-17]: webmachinelearning/webmcp commit b206dae, “Replace UnknownError with specific DOMException types. (#339)”, by Mark Foltz, committed 8 October 2026: it removes the `UnknownError` rejections and their “Support more granular errors” issue notes from `index.bs` and adds the `NotFoundError` / `DataError` / `OperationError` / `AbortError` table. Repository history and diff read 14 October 2026. <https://github.com/webmachinelearning/webmcp/commit/b206dae8bad34ea8e6ff7213b417b50b14a37e9a>
[^appa-18]: “registerTool should return registered tool instead of undefined”, webmachinelearning/webmcp issue #234, opened 29 July 2026, last updated 3 October 2026, still open on 2 November 2026. <https://github.com/webmachinelearning/webmcp/issues/234>
[^appa-19]: webmachinelearning/webmcp commit 14ae813, “Remove declarative API from the spec for now (#338)”, by François Beaufort, merged 8 October 2026 (pull request #338). It changed `index.bs` and `README.md`. Merge date re-checked against the GitHub API in November 2026. <https://github.com/webmachinelearning/webmcp/commit/14ae813cc4e9fe0d39313f4b1ee5b231746731ad>
[^appa-20]: webmachinelearning/webmcp README, section “Future Exploration: Declarative API”, and the Declarative API Explainer (retrieved November 2026). <https://github.com/webmachinelearning/webmcp/blob/main/declarative-api-explainer.md>
[^appa-21]: Chrome for Developers, “Declarative API” (published 18 May 2026, last updated 25 September 2026): `toolname`, `tooldescription`, `toolparamdescription`, `toolautosubmit`, `SubmitEvent.agentInvoked`, `SubmitEvent.respondWith()`, `:tool-form-active` and `:tool-submit-active`, plus the note that `window.ontoolactivated` and `window.ontoolcancel` are not supported from Chrome 156 (retrieved November 2026). <https://developer.chrome.com/docs/ai/webmcp/declarative-api>
[^appa-22]: Chromium issue 573722078, “WebMCP: Renderer killed when `registerTool()`’s `inputSchema` serialization registers a tool with the same name”, filed 14 October 2026 (Blink > Agentic Platform > WebMCP). The browser terminates the renderer for a bad IPC message, reason 345 (`RFHI_WEBMCP_REGISTER_DUPLICATE_TOOL_NAME`). The issue is marked Fixed, but the fix (crrev.com/c/8583183) was reverted on main (crrev.com/c/8575491) and had not relanded as of 15 October 2026, 09:26 UTC. The crash still reproduces in Chromium 156.0.8078.4 on 2 November 2026. I couldn’t check whether a later Chrome build carries a fix. <https://issues.chromium.org/issues/573722078>
[^appa-23]: Chromium Dash, release schedule and current releases: Chrome 156 stable since 20 October 2026 (156.0.8078.80 on 2 November 2026), Chrome 157 stable date 3 November 2026 (retrieved November 2026). <https://chromiumdash.appspot.com/schedule>
[^appa-24]: Chrome for Developers, “Imperative API” (published 18 May 2026, last updated 16 October 2026): `executeTool()` “returns the result of the tool execution, or null when a navigation is triggered”, the `debugging` annotation is available from Chrome 156, a tool can be unregistered without cancelling in-flight executions as of Chrome 153, and JSON stringified input arguments are deprecated from Chrome 155 (retrieved November 2026). <https://developer.chrome.com/docs/ai/webmcp/imperative-api>
[^appa-25]: WebMCP specification, §6 Security and privacy considerations, the agent-ecosystem text and §6.4.6 Agent-Level Guardrails and Best Practices, added by pull request #334 (merged 20 October 2026) (retrieved November 2026). <https://github.com/webmachinelearning/webmcp/pull/334>
[^appa-26]: webmachinelearning/webmcp issue #361, about how `executeTool()` serializes strings and `undefined` in the spec and in Chrome, opened 23 October 2026, with François Beaufort’s reply of 26 October 2026. Open on 2 November 2026. <https://github.com/webmachinelearning/webmcp/issues/361>
[^appa-27]: WebMCP specification, §6.3.4 Interaction with the Same-Origin Policy and §6.3.4.1 Enforcing Same-Origin Isolation via Two-Sided Opt-In, added by pull request #326, “Document cross-origin tool exposure and two-sided opt-in in Section 6.”, merged 27 October 2026 (retrieved November 2026). <https://github.com/webmachinelearning/webmcp/pull/326>
[^appa-28]: webmachinelearning/webmcp pull request #350, “Editorial: sync explainers with spec”, merged 16 October 2026. <https://github.com/webmachinelearning/webmcp/pull/350>
[^appa-29]: webmachinelearning/webmcp pull request #348, merged 19 November 2026, and pull request #254, merged 2 November 2026. Pull requests #204 and #355 were open on 2 November 2026. Pull request #375 was open on 23 November 2026 (Appendix F). <https://github.com/webmachinelearning/webmcp/pulls>

[^appa-32]: webmachinelearning/webmcp issue #374, “Batch toolChange notifications for tool registry changes”, opened 4 November 2026, still open on 27 November 2026. The 24 November draft has the same question as an inline issue on the notify-documents steps. <https://github.com/webmachinelearning/webmcp/issues/374>
[^appa-30]: WebMCP specification, Draft Community Group Report, 24 November 2026 (retrieved 27 November 2026): the `waitForToolsUntil(promise)` IDL line, the non-normative description quoted in Section A.3, the method steps, the initial value of `tools ready`, the inline issue #328, and the observation notes in §5.2. Pull request #373, merged 24 November 2026 at 03:10 UTC. Issue #328 was still open on 27 November 2026. <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-waitfortoolsuntil> <https://github.com/webmachinelearning/webmcp/pull/373> <https://github.com/webmachinelearning/webmcp/issues/328>
[^appa-31]: Chromium commit `dc7d570dff77eca05dae42b1fa6e3b816205a94f`, “WebMCP: Ship waitForToolsUntil() with the WebMCP origin trial”, 25 November 2026, `refs/heads/main@{#1754836}`. Chromium Dash records canary 160.0.8185.0 (retrieved 27 November 2026). At that revision `model_context.cc` ignores an already-settled promise and warns after `kWaitForToolsWarningDelay` of 10 seconds without setting script tools ready. `kActorObservationDelayTimeout` defaults to `base::Seconds(10)`. `GetScriptToolsReadyState` returns loading until `DOMContentLoaded`. The commit diff does not edit `model_context.cc`. It removes the `WebMCPWaitForToolsUntil` runtime feature. No Chrome 160 probe was run. <https://chromiumdash.appspot.com/commit/dc7d570dff77eca05dae42b1fa6e3b816205a94f> <https://chromium-review.googlesource.com/c/chromium/src/+/8839808>
[^appa-output-schema]: webmachinelearning/webmcp pull request #254, merged 2 November 2026, and issue #92, open on 15 November 2026. <https://github.com/webmachinelearning/webmcp/pull/254> <https://github.com/webmachinelearning/webmcp/issues/92>
[^appa-dec]: December 2026 actualization, checked 23 December 2026. WebMCP specification text through pull request #429 (22 December 2026, drop a result whose serialization makes the document inactive), including pull request #375 (generic tool calling explainer, merged 2 December 2026), pull request #404 (4 December 2026, `exposedTo = []`), pull request #410 (8 December 2026, non-object schema and input serialization rejects with `TypeError`, arrays accepted), pull request #416 (14 December 2026, `window.toolManager` takes over `registerTool()`, `waitForToolsUntil()`, `toolactivated` and `toolcancel`, with `naturalLanguageProperties`), pull request #417 (16 December 2026, `naturalLanguageProperties` optional as a whole, `description`, `inputSchema` and `outputSchema` required inside it, generic tools not exposed to the browser agent) and pull request #420 (18 December 2026, `tool.execute(input, options)`, `Promise<DOMString>`, `ModelContext` left with `getTools()` and `ontoolchange`) <https://webmachinelearning.github.io/webmcp/> <https://github.com/webmachinelearning/webmcp/pull/416> <https://github.com/webmachinelearning/webmcp/pull/420> <https://github.com/webmachinelearning/webmcp/pull/429>. Chrome for Developers, “WebMCP API updates” (updated 14 December 2026, `outputSchema` in Chrome 159, `Tool` and `waitForToolsUntil()` in Chrome 160, stable 5 January 2027) and “Imperative API” (updated 26 November 2026, flat `document.modelContext` shape) <https://developer.chrome.com/docs/ai/webmcp/updates> <https://developer.chrome.com/docs/ai/webmcp/imperative-api>. Chromium `WebMCPv2` flag code and the planned JavaScript-value return from `tool.execute()` are from Chromium change text quoted in pull request #420. This appendix's suite was re-run on Chromium 156 on 23 December 2026 and passed, and the helper's spec-shape path was exercised against a `toolManager` mock. No Chrome 159, Chrome 160 or `toolManager` build was run, and no draft date stamp is asserted.
