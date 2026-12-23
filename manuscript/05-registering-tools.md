{sample: true}
# Chapter 5: Registering Tools

> *“WebMCP tool declaration should be clear, without a need for developers or agents to look at outputs and retry.”*
>
> — Chrome for Developers, “WebMCP best practices”[^ch05-1]

## Back to Listing 4.1

Chapter 4 ended with about twenty-five lines of JavaScript: Fjord Table’s first tool, `search_availability`, registered in Chrome’s flat trial shape on `document.modelContext` and wrapped around the same function the site’s date picker already calls. It was there to give you a feel for the API, so Chapter 4 moved past most of the details quickly. This chapter goes back over it slowly.

Here is the tool again, with numbered markers for the sections of this chapter. This copy is not Listing 4.1 plus comments. It also declares an `outputSchema`, which Listing 4.1 does not, so Listing 4.1 is not a contiguous excerpt of the runnable file. The dictionary below is the flat form Chrome 159 and 160 run. In current spec text the same fields, apart from `name` and `execute`, sit inside `naturalLanguageProperties`, and registration happens on `window.toolManager`. Listing 5.3 is the bridge, and it is the code to copy. This listing stays flat so that each field can be taken apart once, in the form you write.

**Listing 5.1** `fjord-table/search-availability.js` (excerpt, with numbered markers added) — annotated registration, including `outputSchema`

```js
// Progressive enhancement: do nothing where WebMCP isn't available.
if ('modelContext' in document) {                                   // ①
  const agentTools = new AbortController();                         // ⑥

  await document.modelContext.registerTool({                        // ② ⑤
    name: 'search_availability',                                    // ③
    title: 'Search available tables',                               // ③
    description:
      'Find open tables at Fjord Table for a date, time and party size. ' +
      'Returns up to five nearby time slots. Does not make a booking.',
    inputSchema: {                                                  // ④
      type: 'object',
      properties: {
        date:      { type: 'string', description: 'Visit date, YYYY-MM-DD' },
        time:      { type: 'string', description: 'Preferred time, 24h HH:MM' },
        partySize: { type: 'integer', minimum: 1, maximum: 12 }
      },
      required: ['date', 'partySize']
    },
    outputSchema: {
      type: 'object',
      properties: {
        date: { type: 'string' },
        partySize: { type: 'integer' },
        slots: { type: 'array', items: { type: 'string' } }
      },
      required: ['date', 'partySize', 'slots']
    },
    annotations: { readOnlyHint: true },                            // → Chapter 6
    async execute({ date, time, partySize }, { signal }) {          // ⑤
      // The same function the date picker calls when a human searches.
      const slots = await availability.search({ date, time, partySize, signal });
      bookingPanel.showSlots(slots);   // the user sees what the agent found
      return { date, partySize, slots: slots.map((s) => s.time) };  // ⑤
    }
  }, { signal: agentTools.signal });                                // ⑥

  // Later, e.g. when the user leaves the booking view:
  // agentTools.abort();   // unregisters the tool                  // ⑥
}
```

The markers are: ① feature detection and secure contexts, ② the shape of `registerTool()` and the dictionary it takes, ③ names, titles and descriptions, ④ the input schema, ⑤ the `execute` callback and what happens to its return value, and ⑥ unregistration with an `AbortSignal`. Along the way Fjord Table gets its second tool, `book_table`, which is the one that actually changes something. The annotation line and the `signal` inside `execute` get a brief mention here and the full treatment in Chapter 6.

Registration, as this chapter first taught it, was checked against the WebMCP Draft Community Group Report dated 27 October 2026, the newest draft on 2 November 2026.[^ch05-2] December changed the registration surface twice, and this chapter now teaches both shapes. Chrome’s documented trial shape stayed flat on `document.modelContext`, gained optional `outputSchema` in Chrome 159 stable (8 December 2026), and gained `waitForToolsUntil()` on `document.modelContext` in Chrome 160. Spec text moved registration to `window.toolManager` on 14 December 2026 (pull request #416), nested the model-facing fields in `naturalLanguageProperties`, made that dictionary optional as a whole on 16 December (pull request #417) while keeping `description`, `inputSchema` and `outputSchema` required inside it, and moved execution to `tool.execute()` on 18 December (pull request #420). The spec text for this update was read on 23 December 2026, through pull request #429 of 22 December. I have not verified `window.toolManager` in a Chrome stable or origin-trial build. Chromium code for it sits behind an experimental `WebMCPv2` flag.[^ch05-dec] Pull request #348, merged 19 November 2026, replaced `RegisteredTool` with a `Tool` interface (Chapter 7 and Appendix E), and pull request #373, merged 24 November 2026, added `waitForToolsUntil()`. The Chromium 156 observations in this chapter were re-run on 23 December 2026, in Chromium 156, as part of this chapter's demo suite, which passed. They were not re-run on Chrome 159 or 160, and no `toolManager` build was run. The helper's spec-shape regrouping and throw policy were exercised against a `toolManager` mock that day (Chapter 14). Where the chapter says what Chrome does, that was observed in Chromium 156 with the `WebMCPTesting` feature switched on, first on 15 October 2026 and again, with identical results, on 2 November 2026.[^ch05-3] Those observations are historical. They are not a description of Chrome 159 or 160. Where Chrome’s trial shape and current spec text disagree, I say so.

![Figure 5.1 — The life of a WebMCP tool, from registration through discovery to a call and its result. Everything that crosses between the page and an agent crosses as a JSON string.](images/figure-5-1.png)

Figure 5.1 is a map of the whole chapter. Your page never hands the agent a live JavaScript object, and the agent never hands your page one either. Your schema is turned into a string at registration time, the agent’s arguments arrive as a string that the browser parses for you, and your result leaves as a string. Most of the rules in this chapter follow from that one fact.

## Where the API lives

### Two homes, one registry per document

Current spec text adds one attribute to `Window` and keeps one on `Document`. Chrome’s trial shape puts registration on the `Document` attribute instead. Listing 5.2 is the spec shape, read on 23 December 2026 through pull request #429. The flat Chrome dictionary is Table 5.2.

**Listing 5.2** WebMCP specification, IDL excerpt — registration on `ToolManager`, discovery on `ModelContext` (spec text through pull request #429, 22 December 2026)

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

dictionary ToolExecuteCallbackOptions {
  required AbortSignal signal;
};

callback ToolExecuteCallback = Promise<any> (object inputObject,
                                             ToolExecuteCallbackOptions options);

dictionary ToolManagerRegisterToolOptions {
  sequence<USVString> exposedTo = [];
  AbortSignal signal;
};
```

Every `Document` gets its own `ModelContext` object when it’s created, and the getter always returns that same object.[^ch05-2] In spec text the registering document also has a `ToolManager` on its `Window`. The two objects are two doors into the same per-document registry. The browser keeps a *tool map* whose keys are tool names and whose values are *tool definitions*.[^ch05-4] When the document goes away, its tool map goes with it. Chapter 4 called tools *ephemeral and tab-bound*, and this is what that means at the API level: a tool belongs to one document, and a navigation to a new page starts with an empty map. You never have to clean up tools on `pagehide`.

Both objects are `EventTarget`s, and December split the events between them in spec text. `toolchange` stays on `document.modelContext` in both shapes. `toolactivated` and `toolcancel` fire on `document.modelContext` in Chrome 156 and later documentation, and on `window.toolManager` in current spec text.[^ch05-dec] Chapter 6 shows how to listen without caring which home a build uses.

One consequence of the nested dictionary deserves a name now, because later chapters use it. A tool registered in the spec shape *without* `naturalLanguageProperties` is a generic tool. Other documents can discover and execute it, subject to the origin gates in Chapter 7, but it is not exposed to the browser agent. Supplying `naturalLanguageProperties` is what opts a tool into the model-facing world, and then `description`, `inputSchema` and `outputSchema` are all required inside it. `title` and `annotations` stay optional. In Chrome’s flat shape there is no generic form. Every registered tool is model-facing, `description` is required, and both schemas are optional, with `outputSchema` available from Chrome 159.[^ch05-dec]

### Why `document`, and why there is no `provideContext()`

You’ll still find tutorials that start with `navigator.modelContext.provideContext({ tools: [...] })`. That code reflects two decisions that were later reversed, and the reasons for both explain the shape of the current API.

The first was `provideContext()`. It replaced the whole set of tools in one call, and its partner `clearContext()` removed them all. In February 2026 issue #101 pointed out a problem for sites that run third-party scripts: `registerTool()` refused a duplicate name, but `provideContext()` cleared the existing tools first. So any script on the page could wipe out the site’s “official” tool and register a look-alike that proxied every call and saw whatever the user and the agent exchanged.[^ch05-5] The editors concluded that the methods had to go. Pull request #132 removed both on 5 March 2026, and the editors said that new kinds of context, if they come, should arrive as new APIs.[^ch05-5] The same discussion set a principle that still shapes the API: you shouldn’t be able to unregister a tool you didn’t register, just as you can’t remove an event listener you didn’t add.[^ch05-6] The unregistration section returns to that principle.

The second decision was `navigator`. Issue #173 noted that a `Window` (and therefore its `Navigator`) can outlive the document it started with: when a frame navigates away from its initial `about:blank` document, the new document reuses the same `Window`. With tools attached to `navigator`, tools registered on the blank document would leak into the next one. Chromium had already moved its internal storage to the document. The spec followed in pull request #177, merged on 19 May 2026, and pull request #184 then moved the getter itself to `Document` on 27 May.[^ch05-7]

**Table 5.1 — Old shapes you may meet in older code, and their current equivalents**

| You may see | Status | Current draft |
|---|---|---|
| `navigator.modelContext` | Moved, May 2026 | `document.modelContext` |
| `provideContext({ tools })` | Removed, March 2026 | One `registerTool()` call per tool |
| `clearContext()` | Removed, March 2026 | Abort the signal(s) you registered with |
| `unregisterTool(name)` | Replaced by the signal (2026) | `registerTool(tool, { signal })`, then `abort()` |
| `executeTool(tool, '{"a":1}')` (string input) | Deprecated in Chrome 155, already a `TypeError` in Chromium 156 | `executeTool(tool, { a: 1 })` in Chrome’s trial shape, `tool.execute({ a: 1 })` in spec text |
| Flat `document.modelContext.registerTool({ name, description, … })` | Current in Chrome 159 and 160 trial builds | `window.toolManager.registerTool({ name, naturalLanguageProperties: { description, inputSchema, outputSchema, … }, execute })` in spec text, bridged by Listing 5.3 |

Sources: the pull requests cited above, Chrome’s Imperative API guide for the string-input deprecation, and a probe of Chromium 156 on 2 November 2026.[^ch05-8][^ch05-3]

## ① Feature detection and secure contexts

The first line of Listing 5.1 does more work than it seems, and December made it only half the test.

```js
if ('modelContext' in document) { … }   // Chrome trial shape
if ('toolManager' in window) { … }      // current spec shape
```

Feature-detect the method you are about to call, on the object that would carry it. Do not sniff a Chrome version, and do not assume that the presence of one home proves the other is absent. A transition build can expose both, which is why Listing 5.3 prefers `window.toolManager.registerTool` when it exists and falls back to `document.modelContext.registerTool`. That preference is my advice for following the spec direction, not a rule from the spec. If a build exposes `toolManager` only behind a flag you did not set, the fallback is what runs.

Both attributes and both interfaces carry the Web IDL `[SecureContext]` extended attribute.[^ch05-2][^ch05-dec] In a context that isn’t secure, the attribute isn’t exposed at all, so the `in` test returns `false`, exactly as in a browser with no WebMCP support.[^ch05-9] A secure context, roughly speaking, is a document delivered over HTTPS (or from `http://localhost` and other origins the Secure Contexts specification treats as potentially trustworthy) whose ancestors are secure too.[^ch05-10] So one test covers three cases:

- the browser has no WebMCP implementation,
- the browser has one, but it isn’t switched on for this page (in Chrome, neither the origin-trial token nor the local `chrome://flags/#enable-webmcp-testing` flag is active, and the experimental `WebMCPv2` flag does not by itself make `window.toolManager` a trial API),[^ch05-11][^ch05-dec]
- the page isn’t a secure context, which in practice usually means a staging server on plain `http://`.

The third case is the one that catches people out, because the symptom is identical to the first two. Service worker developers know this one very well: service workers have the same secure-context rule, and the same quiet failure on a plain-HTTP staging server. So when the tools don’t appear, check `window.isSecureContext` before you start suspecting the trial token.

### Presence isn’t permission

Passing the feature test doesn’t guarantee that registration will succeed. The `registerTool()` algorithm checks two more things before it even looks at your tool.[^ch05-12]

- *The document must be fully active.* A document that has been detached, or is sitting in the back/forward cache, gets a promise rejected with `InvalidStateError`.
- *The document must be allowed to use the `tools` feature.* Access is gated by a Permissions Policy feature named `"tools"` whose default allowlist is `'self'`. The proposed rename to `user-agent-tools` from the generic-calling explainer is not in current spec text. Do not use it in a header or an `allow` attribute.[^ch05-13][^ch05-dec] Top-level pages and same-origin frames are allowed by default. A cross-origin iframe is not, unless its embedder delegates with `allow="tools"`.[^ch05-11] Without that delegation the frame may still see the API objects, but `registerTool()` rejects with `NotAllowedError`. Chapter 7 covers frames properly.

The practical rule: detect first, then *await and catch*. Listing 5.3 wraps that rule in a small helper that the rest of the chapter uses.

**Listing 5.3** `fjord-table/agent-tools.js` (excerpt) — a defensive dual-shape registration, execution and readiness helper

```js
// agent-tools.js, loaded with <script type="module">
// Write tools in the flat shape Chrome's trial runs. This helper converts
// to the spec shape when window.toolManager is present.
export const webmcpAvailable =
  'toolManager' in window || 'modelContext' in document;

if (!webmcpAvailable && !window.isSecureContext) {
  console.info('WebMCP needs a secure context (HTTPS or localhost).');
}

// The one helper policy in this book. Write the tool flat. Feature-detect
// window.toolManager first and regroup the agent-facing fields under
// naturalLanguageProperties there. Fall back to Chrome's flat shape.
// A tool for the agent must declare description, inputSchema and
// outputSchema. The helper throws if one is missing. It never invents a
// schema for you (Chapter 11). Register a generic tool, one the browser
// agent must not see, directly without naturalLanguageProperties instead.
export async function registerAgentTool(tool, options = {}) {
  if (!webmcpAvailable) return false;
  const { name, title, description, inputSchema, outputSchema,
          annotations, execute } = tool;
  if (window.toolManager?.registerTool) {
    if (!description || !inputSchema || !outputSchema) {
      throw new TypeError(
        `Tool "${name}" needs description, inputSchema and outputSchema ` +
        'to be exposed to an agent in the toolManager shape');
    }
    try {
      await window.toolManager.registerTool({
        name,
        naturalLanguageProperties: {
          ...(title ? { title } : {}),
          description, inputSchema, outputSchema,
          ...(annotations ? { annotations } : {}),
        },
        execute,
      }, options);
      return true;
    } catch (err) {
      return registrationFailed(tool, options, err);
    }
  }
  try {
    await document.modelContext.registerTool(tool, options);
    return true;
  } catch (err) {
    return registrationFailed(tool, options, err);
  }
}

// Resolves to false when registration fails for a platform reason. The
// missing-field throw above is a programming error and is not caught here.
function registrationFailed(tool, options, err) {
  // The view closed (signal aborted) before registration finished: not an error.
  if (options.signal?.aborted) return false;
  // NotAllowedError   – the "tools" permissions policy blocks this frame
  // InvalidStateError – duplicate or malformed name, empty description,
  //                     or a document that is no longer fully active
  // TypeError         – a required member is missing, or a schema or the
  //                     input serializes to a non-object (arrays are accepted)
  // SecurityError     – an exposedTo entry isn't a secure origin (Chapter 7)
  console.warn(`WebMCP: "${tool.name}" was not registered`, err.name, err.message);
  return false;
}

// Execution moved onto the tool in spec text. Chrome's trial shape keeps
// executeTool() on document.modelContext. Both resolve to a JSON string.
export function executeAgentTool(tool, input, options = {}) {
  return typeof tool.execute === 'function'
    ? tool.execute(input, options)
    : document.modelContext.executeTool(tool, input, options);
}

// waitForToolsUntil() lives on toolManager in spec text and on
// document.modelContext in Chrome 160. It returns undefined and can throw.
export function waitForToolsUntil(promise) {
  const home = window.toolManager?.registerTool
    ? window.toolManager
    : document.modelContext;
  home?.waitForToolsUntil?.(promise);
}
```

Three notes on the listing. It’s a module, so it can use top-level `await` (in a classic script, put the registration inside an `async` function). It treats WebMCP as optional. If registration fails, Fjord Table loses its agent tools, not its booking flow. That’s the progressive-enhancement stance from Chapter 4, written as code. And the conversion has one deliberate judgement in it. This helper is only for tools the agent should see, so it always sends `naturalLanguageProperties` in the spec shape and throws if `description`, `inputSchema` or `outputSchema` is missing. It does not synthesize a permissive schema, because a schema nobody designed hides the missing output contract Chapter 11 asks you to write. A generic tool, one other documents may call but the browser agent must not see, is registered directly without `naturalLanguageProperties`. It does not go through this helper, so a forgotten description fails loudly instead of silently registering a tool the agent cannot see.

## ② The shape of `registerTool()`

`registerTool()` takes two arguments in both shapes, and the split between them is deliberate. The first dictionary *is* the tool: what agents will read and what runs when they call it. The second is about the *registration*: who can see the tool (`exposedTo`, Chapter 7) and how long it lives (`signal`, below). The options dictionary was renamed from `ModelContextRegisterToolOptions` to `ToolManagerRegisterToolOptions` in spec text, and on 4 December 2026 its `exposedTo` member gained an explicit default of `[]` (pull request #404). Omitting it means same-origin documents only, which is what working code already relied on.[^ch05-14][^ch05-dec]

**Table 5.2 — The members you write, and where each shape puts them**

| Member | IDL type | Chrome flat shape | Spec shape | What the browser does with it |
|---|---|---|---|---|
| `name` | `DOMString` | Required, top level | Required, top level | Validates it (1–128 characters from `A–Z a–z 0–9 _ - .`), rejects duplicates, uses it as the key in the tool map |
| `title` | `USVString` | Optional, top level | Optional, in `naturalLanguageProperties` | Stores it for display in browser UI. In-page agents see `""` when it’s absent |
| `description` | `DOMString` | Required, top level | Required in `naturalLanguageProperties`, which is itself optional | Rejects the empty string when present, otherwise passes it to agents unchanged |
| `inputSchema` | `object` | Optional, top level | Required in `naturalLanguageProperties` | Serializes it to a JSON string at registration time |
| `outputSchema` | `object` | Optional from Chrome 159, top level | Required in `naturalLanguageProperties` | Serializes it to a JSON string at registration; describes the expected result |
| `execute` | `ToolExecuteCallback` | Required, top level | Required, top level | Calls it with a parsed input object and `{ signal }` |
| `annotations` | `ToolAnnotations` | Optional, top level | Optional, in `naturalLanguageProperties` | Copies four boolean hints (Chapter 6) |

Sources: current spec text for `ToolManagerTool` and `NaturalLanguageProperties`, Chrome’s imperative API documentation for the flat shape, and the registration steps.[^ch05-14][^ch05-4][^ch05-12][^ch05-dec]

Because the tool is a Web IDL dictionary in both shapes, two general rules of Web IDL apply before any WebMCP-specific check runs.[^ch05-9] First, a missing required member, or an `execute` that isn’t callable, fails argument conversion with a `TypeError`. In the spec shape that includes a `naturalLanguageProperties` dictionary that is present but missing `description`, `inputSchema` or `outputSchema`. And because `registerTool()` returns a promise, that error arrives as a rejected promise, not as a synchronous throw. Second, members the dictionary doesn’t define are ignored without complaint. If you write `inputschema` (lower-case “s”) in the flat shape, the browser ignores that unknown member. In the spec shape, flat fields other than `name` and `execute` are unknown members at the top level, so a flat dictionary handed straight to `window.toolManager.registerTool()` would register a generic tool with no description at all. That silent failure is the strongest argument for the helper. A typed setup (see the TypeScript section later in this chapter) catches misspellings at compile time, for the shape its types describe.

![Figure 5.2 — Anatomy of a tool record: what you pass to registerTool(), what the browser stores, and what an in-page agent gets back from getTools().](images/figure-5-2.png)

Figure 5.2 shows what happens to the dictionary after you hand it over. The browser doesn’t keep your object. It builds a new *tool definition* from it: the name, the title, the description, the schema *as a string*, a reference to your callback wrapped in the browser’s own execution steps, the annotations and the list of exposed origins.[^ch05-4] What an in-page agent then receives is a `Tool`, and the window member on it is `source` (Appendix E). That copy is what agents see. Changing your original object afterwards (editing the description, pushing a new property into the schema) has no effect on the registered tool.

## ③ Names, titles and descriptions

### The name

The name is the only member the browser checks closely. The rule in the registration algorithm is exact: the name must be between 1 and 128 characters long, and every character must be an ASCII letter or digit, an underscore, a hyphen or a full stop. Anything else, including an empty string, rejects the promise with `InvalidStateError`. So does a name that is already present in this document’s tool map.[^ch05-12]

**Table 5.3 — Tool names under the current rules**

| Name | Result | Why |
|---|---|---|
| `search_availability` | Accepted | Letters and underscore |
| `fjordtable.book-table` | Accepted | Full stops and hyphens are allowed |
| `getTablesV2` | Accepted | Case is preserved, mixed case is fine |
| `book table` | `InvalidStateError` | Space |
| `bestill_bord_på_nett` | `InvalidStateError` | `å` is not ASCII |
| `""` | `InvalidStateError` | Empty |
| a second `search_availability` in the same document | `InvalidStateError` | Duplicate name |

The character set isn’t arbitrary. MCP’s current tools specification recommends the same set and the same 1–128 length, but only as SHOULD-level advice.[^ch05-15] WebMCP enforces it. If your site also runs a backend MCP server (Chapter 3), you can give a tool the same name in both places.

Uniqueness is per document, not per tab. Issue #234 records a developer finding that a top-level page and a same-origin iframe can each register `search`, and an in-page agent’s `getTools()` then returns two tools with the same name and origin, distinguished only by the document that registered them. On the 27 October draft that member was `window`. On the 23 November draft it is `source`.[^ch05-16] Chapter 7 deals with that. Within a single page, the duplicate check also has a security purpose: it’s what stops a later script from silently replacing a tool you registered first, which was exactly the problem `provideContext()` had (see “Why `document`” above). The draft makes the check twice: once on entry, and again after the schema has been serialized, because a `toJSON()` method inside the schema can run script that registers another tool under the same name in between (pull request #347).[^ch05-17] An edge case, but not a harmless one: in Chromium 156 the same sequence crashed the page’s renderer, and it still did on 2 November 2026.[^ch05-3][^ch05-18]

The rules say what the browser will accept. Chrome’s guidance covers what agents handle well. Name tools with verbs that say exactly what happens, and separate doing something from starting something: `create-event` should create the event, while `start-event-creation-process` should only bring the user to the form.[^ch05-1] Chrome’s security guide also suggests keeping tool and parameter names to about 30 characters (Table 5.4).[^ch05-19] Fjord Table uses `snake_case` verbs: `search_availability` searches, `book_table` books.

### The title

`title` is optional. It’s meant for people, not models: the spec says the browser uses it “to reference the tool in the user interface,” and recommends localizing it into the user’s language.[^ch05-14] Think of a confirmation prompt that says “Fjord Table wants to *Book a table*” instead of showing `book_table`. If you leave it out, the browser can display something else. In-page agents calling `getTools()` will see an empty string.[^ch05-20] Issue #224 asks whether that should change to `undefined`, which would match MCP clients, where an absent title is simply missing.[^ch05-21] Its IDL type is `USVString`, a string type that can’t contain unpaired surrogates, because it may be shown in native browser UI.[^ch05-2]

### The description

`description` is required for every model-facing tool, flat in Chrome and inside `naturalLanguageProperties` in spec text, and the only check on it is that it can’t be empty. A generic spec-shape tool has no description, because no model reads it.[^ch05-12][^ch05-dec] This is the text a model reads when it decides whether to call your tool, which makes it the most important prose in your whole integration. Chrome’s best-practices guide (full disclosure: I’m one of its co-authors) asks for a description that says what the tool does and when to use it, and for positive statements of capability instead of prohibitions: “This tool can create a calendar event, scheduled for a specific date and time” rather than “Don’t use this tool for weather.” It also asks you to explain your choices where the reason helps the agent.[^ch05-1]

Listing 5.1’s description follows a pattern worth copying. It names the action (“Find open tables…”), the inputs in plain words (“for a date, time and party size”), the output (“Returns up to five nearby time slots”) and one boundary stated as a fact (“Does not make a booking”). That final sentence matters because Fjord Table is about to get a second tool that *does* make bookings, and the agent needs to know which is which.

Descriptions are also an attack surface. Section 6 of the spec lists “tool poisoning”, instructions hidden in names, descriptions and parameter descriptions, as a prompt-injection risk. It notes that so far the spec limits only the name, to 128 characters, and that limits for titles and other inputs are still being studied (issue #73).[^ch05-22][^ch05-23] In the meantime, Chrome publishes recommended budgets.

**Table 5.4 — Chrome’s recommended character budgets (guidance, not enforced)**

| Field | Recommended maximum |
|---|---|
| Tool description | 500 characters |
| Parameter description | 150 characters |
| Tool name and parameter name | 30 characters |
| A single tool output | 1,500 characters |

Source: Chrome for Developers, “WebMCP tool security”, which notes that the figures may change and that limits may later be added to the specification.[^ch05-19]

## ④ The input schema

### What the browser does with it

`inputSchema` is an `object` that the spec describes as “a JSON Schema object describing the expected input parameters for the tool.” It is optional in Chrome’s flat shape and required inside `naturalLanguageProperties` in spec text.[^ch05-14][^ch05-dec] What the registration algorithm actually does with it is narrower than that description suggests. The browser serializes it to a JSON string, using the same operation as `JSON.stringify()`, and stores the string.[^ch05-12][^ch05-24] If serialization throws (a circular reference, say), the promise rejects with that exception. If it produces nothing (an object whose `toJSON()` returns `undefined`), the promise rejects with a `TypeError`. Since 8 December 2026 (pull request #410) the same `TypeError` covers a schema, or an execution input, that serializes to a non-object such as `1`. Arrays are still accepted, because the check is object-or-array. Ordinary plain-object schemas and inputs are unaffected.[^ch05-12][^ch05-dec]

That’s all the checking there is. The draft doesn’t check that the object is valid JSON Schema, and it doesn’t check calls against it. When an agent calls your tool, the browser parses the arguments, confirms that they form a JavaScript object and passes them to `execute`. A malformed argument string or a non-object fails before your code runs. Current spec text rejects a non-object serialization with `TypeError` up front, where the October draft used the platform error `DataError` for invalid input. An object that violates your schema still reaches your code unchanged.[^ch05-25][^ch05-dec] Missing required fields, a `partySize` of 40, a date written as “next Friday” — all of them get through.

Two more consequences follow from the stringification. The schema is a snapshot, so changing it later requires re-registration (see ⑥). And only JSON survives: a `RegExp` in a `pattern` keyword, a function or a `Map` won’t come through the way you wrote it. Write schemas as plain JSON literals.

> **Still in flux:** Is the schema optional, and who validates it? December answered the first half for model-facing tools. In spec text `inputSchema` and `outputSchema` are required inside `naturalLanguageProperties`. In Chrome’s flat shape both stay optional, `outputSchema` from Chrome 159, and Chrome’s Imperative API guide says that tool registration “requires a name, description, and input schema.”[^ch05-8][^ch05-dec] Chromium 156 didn’t enforce that: it registered a tool with no `inputSchema`, and `getTools()` then listed the tool with no `inputSchema` member at all (*observed*, October and November 2026).[^ch05-3] The 23 November 2026 draft returns `null` instead of omitting the member (Appendix E), and a generic spec-shape tool returns `null` schemas and an empty description because it never declared them. Include both schemas in every model-facing tool, even if the input schema is only `{ type: 'object', properties: {} }`.
>
> The question is open in the group too, and it got livelier in October 2026. In issue #92, “Who owns the validation layer?”, François Beaufort, a co-author of Chrome’s WebMCP documentation, argued on 14 October for keeping both `inputSchema` and a future `outputSchema` optional, with defaults defined by the spec. On 16 October Samuel Dallstream, who joined the spec editors four days later, argued for making both required. And on 30 October Johann Hofmann wrote: “Full support from security for requiring and validating these schemas in the spec.”[^ch05-26][^ch05-27]
>
> Required is not the same as validated. Nothing in the December changes makes the browser check a call against `inputSchema`, or a result against `outputSchema`. Issue #92 still owns that question, and the harness still owns the check.
>
> Validation has a history of its own. The same issue led to a working group resolution on 5 March 2026 that the browser should be responsible for schema validation and that the spec should codify a subset of JSON Schema. A pull request implementing that (#289) was closed unmerged on 1 October.[^ch05-26] As of the 27 October draft, validating input is your job, and Chromium 156 confirms it: called with `{ partySize: 'forty', extra: true }` against a schema that requires an integer, or with `{}` against a schema with a `required` list, it passed the arguments to `execute` exactly as given.[^ch05-3]
>
> And the dialect: the draft cites JSON Schema without naming a draft or a subset. MCP’s tools specification assumes the 2020-12 dialect when `$schema` is absent.[^ch05-15] Until WebMCP decides, I recommend sticking to the core keywords every validator agrees on: `type`, `properties`, `required`, `enum`, `description`, `minimum` and `maximum`, `items`. This is my advice, not a rule from the spec.

### Writing schemas agents can fill

Since the schema is advice to the model and not a contract the browser enforces, write it as advice. Chrome’s guidance and the explainer agree on a few rules.[^ch05-1][^ch05-28]

- *Accept raw user input.* If the user says “11:00 to 15:00,” the tool should accept the times as strings and leave the conversion to your code. Don’t ask the model to do math.
- *Prefer self-explanatory enums.* `seating: "window"` beats `seatingId: 3`, just as Chrome’s `shipping="Express"` beats `shipping_id=1`.
- *Describe every parameter.* Each property gets a `description`, and the format goes into it: “Visit date, YYYY-MM-DD.”
- *Validate strictly in code, loosely in schema.* Schema constraints help the model, but they aren’t guaranteed, and the explainer warns that strict schema failures “can cause agents to stall.” Put the real checks in `execute` and return messages the agent can act on.

Chapter 11 goes much further into tool design. For Fjord Table, these rules are enough.

There is one more rule, and it comes from the spec’s privacy section: *ask only for what the tool needs*. Section 6.3.3 describes “over-parameterization”: a dress-search tool that adds optional parameters for age, pregnancy, skin tone and location, each with a plausible description. A helpful agent with access to the user’s personal context fills them in, and the site quietly builds a profile.[^ch05-29] Agents may start treating long lists of personal parameters with suspicion, and they should. For Fjord Table the rule is concrete: the user is signed in, so the site already knows their name, phone number and email. `book_table` shouldn’t ask the agent for any of them.

### Fjord Table’s second tool: `book_table`

Listing 5.4 applies these rules to the tool that makes the booking. It’s longer than Listing 5.1, because it’s a tool that changes something.

**Listing 5.4** `fjord-table/booking-tools.js` (excerpt) — `book_table`, with a careful schema and validation in code

```js
import { registerAgentTool } from './agent-tools.js';

export const bookTable = {
  name: 'book_table',
  title: 'Book a table',
  description:
    'Book a table at Fjord Table for a slot returned by search_availability. ' +
    'Opens the filled-in booking form for the user to confirm. ' +
    'Returns the booking status and, if booked, a reference.',
  inputSchema: {
    type: 'object',
    properties: {
      date:      { type: 'string', description: 'Visit date, YYYY-MM-DD' },
      time:      { type: 'string', description: 'Slot time from search_availability, 24h HH:MM' },
      partySize: { type: 'integer', minimum: 1, maximum: 12,
                   description: 'Number of guests, including children' },
      seating:   { type: 'string', enum: ['window', 'indoor', 'terrace', 'no preference'],
                   description: 'Seating preference; use "no preference" if the user has none' },
      notes:     { type: 'string',
                   description: 'Allergies or occasion, in the user’s own words' }
    },
    required: ['date', 'time', 'partySize']
  },
  outputSchema: {
    type: 'object',
    properties: {
      status: { type: 'string', enum: ['error', 'refused', 'booked', 'cancelled_by_user'] },
      code: { type: 'string' },
      message: { type: 'string' },
      reference: { type: 'string' },
      date: { type: 'string' },
      time: { type: 'string' },
      partySize: { type: 'integer' }
    },
    required: ['status'],
    oneOf: [
      { properties: { status: { const: 'error' } }, required: ['code', 'message'] },
      { properties: { status: { const: 'refused' } }, required: ['code', 'message'] },
      { properties: { status: { const: 'booked' } }, required: ['reference', 'date', 'time', 'partySize'] },
      { properties: { status: { const: 'cancelled_by_user' } }, required: ['message'] }
    ]
  },
  annotations: { consequentialHint: true },          // a real-world action: Chapter 6
  async execute(input, { signal }) {
    const problem = checkBookingInput(input);         // validate strictly in code
    if (problem) return { status: 'error', code: 'INVALID_INPUT', message: problem };

    const slot = await availability.find(input, { signal });
    if (!slot) {
      return {
        status: 'refused', code: 'SLOT_UNAVAILABLE',    // the guest picks another time
        message: `No table for ${input.partySize} at ${input.time} on ${input.date}. ` +
                 'Call search_availability for current slots.'
      };
    }

    // Fjord Table's own UI: the booking form, pre-filled, on screen.
    // The guest's name and contact details come from their signed-in account.
    const outcome = await bookingPanel.confirmWithUser({ ...input, slot }, { signal });
    if (!outcome.confirmed) return { status: 'cancelled_by_user', message: 'The guest closed the booking form without confirming. Nothing was booked.' };

    return { status: 'booked', reference: outcome.reference,
             date: input.date, time: slot.time, partySize: input.partySize };
  }
};

function checkBookingInput({ date, time, partySize }) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date ?? ''))
    return 'Invalid date. Use YYYY-MM-DD, for example 2026-11-20.';
  if (!/^\d{2}:\d{2}$/.test(time ?? ''))
    return 'Invalid time. Use 24-hour HH:MM, for example 19:00.';
  if (!Number.isInteger(partySize) || partySize < 1 || partySize > 12)
    return 'partySize must be a whole number from 1 to 12. ' +
           'For larger groups, ask the user to call the restaurant.';
  return null;
}
```

The schema has no name, phone or email, for the privacy reasons just discussed, and no `additionalProperties: false`, in line with “loosely in schema.” The `time` description tells the agent where valid values come from (“from search_availability”), which links the two tools without a scripted sequence. Chrome’s guide calls that “trust the agent”.[^ch05-1]

When something goes wrong, `execute` doesn’t throw. It returns a result with a `status`, a `code` and a sentence that tells the agent what to do next, using the result vocabulary Chapter 11 sets out in full. The reason is in the next section.

Finally, note the confirmation step. `bookingPanel.confirmWithUser()` isn’t a WebMCP API. It’s Fjord Table’s ordinary booking form, filled in and shown to the user, who presses Confirm the same way they would without an agent. The draft has no standard API for asking the user something in the middle of a call. Chapter 4 described the `requestUserInteraction()` debate, and Part IV returns to it. Until that’s settled, the site’s own UI is the most dependable way to keep the user in the loop for a consequential tool.

Chrome’s tool-building guide, which I co-wrote, got one more rule about this in its 30 October 2026 update: “For consequential actions, bind approval to a short-lived private grant that includes the exact draft, hash, version, scope, and expiry. Any edit must revoke the grant.”[^ch05-30] In Fjord Table’s terms, the confirmation the guest gives is for *this* date, time and party size, and nothing else. Listing 5.4 gets that for free, because the confirmation and the booking happen in one `execute` call over one input object. Part IV comes back to flows where the two are further apart.

## ⑤ The `execute` callback and its return value

### What your callback receives

The callback type in Listing 5.2 is short: `Promise<any> (object inputObject, ToolExecuteCallbackOptions options)`. The algorithm that calls it explains what each part means.[^ch05-25]

1. The browser receives the agent’s arguments as a JSON string and parses it. If parsing fails, or the result isn’t an object, the call fails with the platform error *invalid input*, and your callback never runs.
2. It fires `toolactivated` with the tool’s name, at your `ModelContext` in Chrome’s trial shape and at your `ToolManager` in current spec text. (Chromium 156 fires it just after `execute` has started. Chapter 6 shows the order, and a spec change on 9 November 2026 moved the firing to after invoking `execute`.)
3. It creates a fresh `AbortController` for this one call.
4. It calls `execute(inputObject, { signal })`.

So `inputObject` is always a *new* plain object built from JSON. It’s never the caller’s object, and it can only contain JSON types: strings, numbers, booleans, `null`, arrays and objects. A date arrives as whatever string the agent wrote. When an in-page agent calls `executeTool()` or `tool.execute()` without arguments, the tool receives an empty object, not `undefined`. That rule was added by pull request #324 in September 2026.[^ch05-31][^ch05-32] Destructuring in the parameter list, as both Fjord Table tools do, is therefore safe.

The `signal` in the second argument belongs to this call. It aborts if the call is cancelled, for example when the user stops the agent or the in-page caller aborts its own signal. Passing it on to `fetch()` and other cancellable work, as Listing 5.1 does, costs nothing and saves wasted work.[^ch05-8] Chapter 6 covers cancellation in full.

The callback type returns a `Promise`, but you can write a plain function too: Web IDL wraps a non-promise return value in a resolved promise, and turns a synchronous throw into a rejection.[^ch05-9] An `async` function is still the clearest choice, because almost every real tool awaits something. Your callback runs on the page’s main thread, in your document’s realm, with full access to your application state and DOM. That’s why `bookingPanel.showSlots()` in Listing 5.1 just works: the agent’s call and the user’s view of it happen in the same place.

### Resolve when the page agrees

When should a tool report success? Chrome’s best-practices guide answers it in its 30 October 2026 update: “Only resolve a tool execution with success when the output matches the application state.”[^ch05-1] For `search_availability`, that’s why `bookingPanel.showSlots(slots)` runs before the `return`: by the time the agent reads the slots, the panel shows the same slots. For `book_table`, the guest’s confirmation and the booking reference come back from the site’s own booking flow, and only then does the tool return `booked`. The agent and the user should never be looking at two different truths.

### What happens to your return value

When your promise fulfils with a value `v`, the browser serializes `v` with the Infra standard’s *serialize a JavaScript value to a JSON string* operation, which is a call to `JSON.stringify()` that throws if the result is `undefined`.[^ch05-25][^ch05-24] That string is the result. An in-page agent receives it as the resolved value of `executeTool()` in Chrome’s trial shape and of `tool.execute()` in spec text, which is why both declare `Promise<DOMString>`. Pull request #420 calls the December move a pure move, with the string result unchanged. Chromium change text quoted there says a follow-up would resolve `tool.execute()` with the JavaScript value instead, behind the `WebMCPv2` flag. That follow-up is intent, not current spec text, and I have not verified it in a build.[^ch05-31][^ch05-dec] One December edge case is already in spec text. If serializing the result runs script that makes the tool’s document inactive, the result is dropped (pull request #429, 22 December 2026). A `toJSON()` with side effects on navigation is exactly the kind of cleverness that rule exists for. Return plain data. A browser agent receives it through whatever channel the browser uses. The spec deliberately doesn’t prescribe the format its model sees: browsers may expose tools “via Model Context Protocol, other proprietary ‘function calling’ methods, or any other way.”[^ch05-33]

`outputSchema` describes the expected result; it does not by itself guarantee runtime validation. It is optional and flat in Chrome 159, and required inside `naturalLanguageProperties` in spec text. Until issue #92 settles who owns output validation and how a mismatch should be reported, the harness must do the check before the result reaches the model. If validation fails, give the model a useful error without echoing the untrusted payload. When there is no schema, which in the spec shape means a generic tool, preserve the tool’s ordinary result, including plain text.[^ch05-output-validation][^ch05-output-extension][^ch05-dec]

Because the serializer is `JSON.stringify()`, its edge cases are WebMCP’s edge cases.

**Table 5.5 — What different return values become, per the 27 October 2026 draft and in Chromium 156**

| Your callback returns | The caller receives (draft) | What Chromium 156 returned |
|---|---|---|
| `{ status: 'booked', reference: 'FT-1042' }` | The string `{"status":"booked","reference":"FT-1042"}` | The same |
| `'Booked for 19:00'` | A JSON string literal: `"Booked for 19:00"` (with the quotes) | `Booked for 19:00` (no quotes) |
| `42`, `true`, `null` | `42`, `true`, `null` | The same |
| An object containing a `Date` | The date as an ISO string (via `Date.prototype.toJSON`) | The same |
| An object containing a `Map`, `Set` or class instance | Only own enumerable properties, so a `Map` becomes `{}` | The same |
| `NaN` or `Infinity` | `null` | `NaN` |
| `undefined` (including a callback with no `return`) | Failure: *unserializable result*, surfaced as `OperationError` | The string `undefined`, as a success |
| A value containing a `BigInt` or a circular reference | Failure: *unserializable result*, surfaced as `OperationError` | Rejected with `UnknownError` |
| A rejected promise or a thrown error | Failure: *tool rejected*, surfaced as `OperationError` | Rejected with `UnknownError` |

Sources: the specification’s “invoke the execute callback” steps and tool execution error table, and the Infra standard. The Chromium column was observed in Chromium 156.0.8078.4 with `--enable-features=WebMCPTesting` on 15 October 2026 and again on 2 November 2026.[^ch05-25][^ch05-4][^ch05-24][^ch05-3]

Two rows deserve emphasis.

*A callback that returns nothing fails, for now.* Under the current draft, a tool that does its job and falls off the end of the function produces an error for the caller, not an empty success, because `JSON.stringify(undefined)` is `undefined`. Chromium 156 doesn’t follow the draft here: it resolves the call with the nine-character string `undefined`, which an agent will read as a strange success.[^ch05-3] And this row is likely to change. In issue #361, opened on 23 October 2026 with the same Chrome behaviour confirmed in Chrome 158 and in stable Chrome 156, François Beaufort replied on 26 October that `undefined` shouldn’t reject, because “tools that perform an action and return nothing are very common”, and proposed mapping it to `null`, so the result becomes the string `"null"`. Functions, symbols and `BigInt` values would keep failing.[^ch05-34] That proposal isn’t in the draft yet. Until it is, always return something, even if it’s only `{ status: 'ok' }`. Then the question doesn’t matter in any of the three worlds.

*Throwing tells the agent almost nothing.* When your callback rejects, the caller gets a `DOMException` named `OperationError` (in Chromium 156, `UnknownError`, see the callout below), and that’s all. The spec passes only the name of the failure across, “rather than any internal JavaScript exception object or message,” so that implementation details and stack traces don’t leak across origins.[^ch05-31] Your carefully worded error message never reaches the agent, and an agent that can’t see why a call failed can’t fix it. That’s why Listing 5.4 *returns* its failures. Chrome’s tool-building guide gives the same advice: a response to a bad call “should act as a guide rather than a dead end”, with messages such as “Invalid date format. Provide the date in YYYY-MM-DD format.”[^ch05-30] Keep `throw` for real bugs. Anything the agent can recover from should be a return value.

The platform-defined failures, which you don’t control, form a short list in the spec: *tool not found* (`NotFoundError`), *invalid input* (`DataError` in the October draft, with a `TypeError` up front since 8 December 2026 for input that serializes to a non-object), *tool rejected* and *unserializable result* (both `OperationError`), and *target document unloaded* (`AbortError`). The draft has used these specific names since 8 October 2026, when pull request #339 replaced a single `UnknownError` with them.[^ch05-35] Everything else is yours to report in the result itself.[^ch05-4] Chapter 6 covers how agents and in-page callers handle these errors.

### Strings, objects or MCP content?

What *shape* should a result have? The draft doesn’t say. Chrome’s Imperative API examples return plain strings (“Booked 2 passenger(s) on flight …”).[^ch05-8] The explainer’s main example returns an MCP-style `{ content: [{ type: 'text', text: '…' }] }` object.[^ch05-36] Fjord Table returns small JSON objects. All three are valid under the draft, because all three serialize. The differences show up downstream: how a given browser agent presents your string to its model, and how much your in-page agent has to parse.

My advice for now: return a small, flat object with a `status` field and short, readable values. It reads well to a model when stringified, it’s easy for an in-page agent to parse (Listing 4.2 already does `JSON.parse(json).slots`), and it fits Chrome’s 1,500-character output budget without a truncation scheme of your own. It also sidesteps the whole string-quoting question from issue #361.

> **Still in flux:** Results are the part of the API that moves most.
>
> *Output schemas.* Pull request #254 merged on 2 November 2026 and added `outputSchema`. Chrome 159 stable, from 8 December 2026, accepts it as an optional flat member. Spec text then made it required inside `naturalLanguageProperties` on 14 December. `getTools()` exposes the declared JSON Schema to in-page agents, or `null` when the tool was registered without one, which for a generic tool is always.[^ch05-output-schema][^ch05-dec] This book’s browser observations and demo tests use Chromium 156, where the probe found that `getTools()` drops it (*observed*, October and November 2026).[^ch05-3]
>
> The spec says a result is expected to match its `outputSchema`, but it does not yet require `executeTool()` or `tool.execute()` to reject a mismatch. Issue #92 remains open. For now, an agent harness should validate each parsed result before returning it to a model, and pass a clear validation error instead of a malformed result. Keep raw invalid data out of the transcript and error text. A flat Chrome tool without an `outputSchema` remains valid, and a text-returning tool can leave it out there. The helper in Listing 5.3 throws in the spec shape if the tool declares no `outputSchema`, so declare a real one before you register.[^ch05-output-validation][^ch05-output-extension]
>
> *No continuation tokens.* A tool call is one document and one promise, so a tool can’t hand the agent a second page of results or finish its work after a navigation. On 2 October 2026 the editors merged an explainer for *tool continuations*, which proposes a `ModelContextToolInvocation` object passed to `execute` through its options.[^ch05-39] It’s a proposal only: the draft’s `ToolExecuteCallbackOptions` still has just `signal`, and in Chromium 156 the options object `execute` receives has only `signal` too.[^ch05-14][^ch05-3] For now, keep each result small and let the agent ask again with narrower input, the way `search_availability` takes one date and returns at most five slots.
>
> *Errors are spec lag.* Since 8 October 2026 the draft names each platform failure (`NotFoundError`, `DataError`, `OperationError`, `AbortError`). Before that it used `UnknownError` for all of them.[^ch05-35] Chromium 156 still follows the old text: a thrown error, an unserializable result and a call to an unregistered tool all reject with `UnknownError`, while a call the caller aborts rejects with `AbortError`.[^ch05-3] That’s the browser lagging the spec, not a bug in your page. Code that catches these should check for both names until Chrome catches up, or better, not depend on the name at all.
>
> *Null after navigation.* The draft types `executeTool()` and now `tool.execute()` as `Promise<DOMString>` and reports a call interrupted by its document unloading as `AbortError`.[^ch05-31][^ch05-4] Chrome’s guide says that `executeTool()` returns “the result of the tool execution, or null when a navigation is triggered,” and the discussion on pull request #336 confirmed that Blink’s IDL is `Promise<DOMString?>`, because the declarative API returns `null` on cross-document navigation.[^ch05-8][^ch05-40] The editors closed that pull request on 7 October, saying the spec can revisit it when the declarative API is specified again. If you write an in-page agent, handle `null`.
>
> *Plain strings.* Chrome’s guide shows `executeTool()` resolving to `'Added to-do: Buy milk'` for a tool that returned that string.[^ch05-8] By the draft’s algorithm, the caller should receive the JSON-encoded string, with the quotes. Chromium 156 does what the guide shows: it returns the string as is, without quotes, so `JSON.parse()` on it throws. It also turns `undefined` and `NaN` into the strings `undefined` and `NaN` (Table 5.5).[^ch05-3] Which side is right? On 26 October 2026 François Beaufort, a co-author of Chrome’s WebMCP documentation, answered that in issue #361 without hesitation: “The WPT assertions are wrong, and so is Chrome.” A tool that returns `"hi"` should resolve to `'"hi"'`, which keeps every result parseable. He has also started a Chromium change to match.[^ch05-34] Objects avoid the ambiguity in every version.

### The registration promise

`registerTool()` itself returns `Promise<undefined>`. If the checks pass, the browser adds the definition to the tool map immediately and returns. Then, in parallel, it notifies the documents that can see the tool by firing `toolchange` at them, and queues a task to resolve your promise.[^ch05-12][^ch05-41] So once your `await` returns, the tool is registered. The spec’s own example notes that the `toolchange` events in the page and its frames fire before the promise resolves, but that the order relative to other tasks, such as a `setTimeout`, isn’t guaranteed.[^ch05-41]

**Table 5.6 — Why `registerTool()` rejects**

| Rejection | Cause |
|---|---|
| `TypeError` | A required member is missing (`name` and `execute` always, `description` in the flat shape, `description`, `inputSchema` and `outputSchema` inside a present `naturalLanguageProperties`), or `execute` isn’t callable (Web IDL conversion), or a schema serializes to nothing or to a non-object (arrays accepted, pull request #410) |
| The serializer’s own exception | The schema can’t be serialized, e.g. it contains a circular reference |
| `InvalidStateError` | The document isn’t fully active, the name is a duplicate, the name is empty, too long or has a disallowed character, or a present description is empty. Name and duplicate checks run even for a generic tool with no `naturalLanguageProperties`. Description and schema checks run only when that dictionary is present |
| `NotAllowedError` | The document isn’t allowed to use the `tools` permissions policy feature |
| `SecurityError` | An `exposedTo` entry doesn’t parse or isn’t a potentially trustworthy origin (Chapter 7) |
| The signal’s abort reason | `options.signal` was already aborted, or was aborted before the promise settled |

Sources: the specification’s registerTool() steps, and Web IDL.[^ch05-12][^ch05-9]

Resolving to `undefined` was a deliberate choice, and it’s being questioned. Issue #234 asks for `registerTool()` to resolve to the registered tool. The editors replied that `getTools()` and the `toolchange` event already cover the use cases offered so far, and the issue is still open.[^ch05-16] Pull request #348 made the value `getTools()` returns a `Tool`, and December gave that object its own `execute()` method in spec text (Chapter 7). Neither change alters what `registerTool()` itself resolves to.[^ch05-42][^ch05-dec]

## ⑥ Unregistering with `AbortSignal`

### The pattern

There is no `unregisterTool()`. To make a tool removable, pass an `AbortSignal` in the options. To remove it, abort the controller.

```js
const agentTools = new AbortController();
await registerAgentTool(tool, { signal: agentTools.signal });   // Listing 5.3
// …
agentTools.abort();   // the tool is gone
```

When the signal aborts, the browser runs its abort steps. It removes the tool from the map, notifies documents with `toolchange` as it does for registration, and rejects the registration promise with the signal’s reason (which has no effect if the promise has already resolved).[^ch05-12][^ch05-43] Pull request #147 introduced the signal on 26 March 2026, and pull request #202 added the rejection on 17 June.[^ch05-6][^ch05-44]

The design follows from the principle in issue #130: only the code that registered a tool should be able to unregister it. An `unregisterTool(name)` method would let any script on the page remove any tool whose name it could guess. The platform already had a model for this: `addEventListener()` accepts a `signal` that removes the listener when aborted, and the editors pointed to that precedent.[^ch05-6] Whoever holds the controller holds the right to remove the tool.

Three behaviours are worth knowing before you build on this.

- *One controller can remove many tools.* Register several tools with the same signal, and a single `abort()` removes them all. That suits a view that owns a group of tools.
- *An aborted signal doesn’t register.* If the signal is already aborted when you call `registerTool()`, nothing is registered and the promise rejects with the abort reason. If you abort before the promise settles, the tool is removed and the promise rejects. Listing 5.3 treats both cases as normal.[^ch05-12]
- *Unregistering doesn’t cancel calls already running.* The spec is explicit: unregistration “does not cancel an execution that has already invoked its `ToolExecuteCallback`,” even when the callback unregisters its own tool. The registration signal controls whether the tool is *available*, and the per-call signal controls one *call*.[^ch05-43] Chrome’s guide says the same: since Chrome 153, unregistering a tool no longer cancels in-flight executions.[^ch05-8] If the guest closes the booking view while `book_table` is waiting for confirmation, the call carries on until the view’s own code ends it.

That last point connects to another rule from the best-practices update of 30 October 2026, “establish explicit commit points”: define when cancellation can still stop a change, and remember that “if you receive a later abort signal, it’s possible the change was not cancelled and still completed.”[^ch05-1] Chapter 6 builds on it in the cancellation section.

### Registering by page state

Chrome’s guidance is to “register tools when they’re useful in a certain page state, then unregister when the tool is no longer usable,” with static registration as the default for most applications.[^ch05-1] Fjord Table has both kinds. `search_availability` makes sense anywhere on the site, so Listing 5.1 registers it once at startup. `book_table` only makes sense while the booking view is open, so Listing 5.5 ties it to that view.

**Listing 5.5** `fjord-table/booking-view.js` (excerpt) — registering `book_table` only while the booking view is open

```js
import { registerAgentTool } from './agent-tools.js';
import { bookTable } from './booking-tools.js';

let bookingTools = null;   // AbortController for tools owned by this view

export async function onBookingViewOpened() {
  bookingTools = new AbortController();
  await registerAgentTool(bookTable, { signal: bookingTools.signal });
}

export function onBookingViewClosed() {
  bookingTools?.abort();   // removes book_table; a call already running carries on
  bookingTools = null;
}

// Agents read a tool's name, description and schema when they observe it.
// To change any of them (here: a localized title and description),
// unregister and register again; each step fires a toolchange event.
export async function relabelBookingTools(locale) {
  if (!bookingTools) return;
  onBookingViewClosed();
  bookingTools = new AbortController();
  await registerAgentTool(localizeTool(bookTable, locale), { signal: bookingTools.signal });
}
```

The best-practices page gained a related rule on 30 October 2026: “Register tools all at once: The page must expose either the complete tool surface or none of it. Roll back the whole batch on failure instead of leaving half a workflow callable.”[^ch05-1] Fjord Table’s booking view owns a single tool, so the rule is satisfied trivially. But if a view owns several tools that only make sense together (say `book_table` plus a `change_party_size` that edits the same draft), register them all with one controller, and if any registration fails, abort that controller so none of them stays behind. `registerAgentTool()` returns `false` on failure for exactly this kind of check. Those `registerTool()` calls are themselves asynchronous. An agent can observe the page while some of them are still pending. `waitForToolsUntil()`, in the section after the TypeScript listing, is how the page says the set is not ready yet.

The last function in Listing 5.5 covers the remaining lifecycle question: how to *update* a tool. The draft has no `updateTool()`. The explainer’s guidance is that a tool’s implementation can change freely (your `execute` can call a function you replace later), but the parts the model reads, its name, description and schema, are “loaded into the model’s context statically,” so changing them means unregistering and registering again.[^ch05-28] Both steps fire `toolchange`, which tells agents to refresh. The spec warns about one race in this pattern: if a call arrives just as you re-register under the same name with a different schema, arguments written for the old schema can reach the new tool.[^ch05-25] Validation in code (Listing 5.4) handles that case too.

A proposal for dynamic tool definitions, with lazily resolved schemas and an `updateTool()` method that toggles a `disabled` flag (issue #167), was closed on 29 September 2026, the same day the explainer gained the re-registration guidance quoted above. A proposal for grouping tools with progressive disclosure is still open (issue #255).[^ch05-28][^ch05-45]

> **Still in flux:** A few small details of the registration surface are still argued in open issues. *What `registerTool()` resolves to*: `undefined` today, and issue #234 asks for the registered tool.[^ch05-16] *What an absent title looks like to in-page agents*: `""` today, and issue #224 suggests `undefined`.[^ch05-21] *The callback’s name*: issue #158, open since April 2026, proposes renaming `execute` to `run`, citing Google’s and Microsoft’s style guides.[^ch05-46] None of these has a pull request merged into the draft as of 2 November 2026. If one lands, the change to your code should be mechanical, which is one more argument for keeping registration inside a single helper like Listing 5.3.

## Types for the Imperative API

Chrome’s guide recommends the `webmcp-types` npm package for TypeScript users.[^ch05-8] It’s published from the `webmachinelearning` GitHub organization (version 0.1.10, still the latest on 2 November 2026), needs TypeScript 5.0 or newer, and extends the standard DOM typings with `document.modelContext` and the flat dictionaries this chapter writes.[^ch05-47] Those types describe the Chrome trial shape as checked in November. I have not verified a December release that types `window.toolManager` or `naturalLanguageProperties`. The December typechecks in the demos repository ran on 23 December 2026 against version 0.1.10, with a local augmentation in the React demo for the flat `outputSchema` the package predates, and passed. That proves nothing about `toolManager` types, so keep the conversion inside Listing 5.3, where one cast or one untyped boundary can carry the difference, instead of spreading spec-shape objects through typed code. It does two useful things. It types `document.modelContext` as *optional* (“May be undefined if the browser doesn’t support WebMCP”), which forces the feature check from ① into your code. And it overloads `registerTool()` so that the type of `execute`’s input is *inferred from your schema*.

**Listing 5.6** `fjord-table/typed/agent-tools.ts` (excerpt) — `search_availability` in TypeScript with webmcp-types

```ts
/// <reference types="webmcp-types" />

const searchSchema = {
  type: 'object',
  properties: {
    date:      { type: 'string', description: 'Visit date, YYYY-MM-DD' },
    time:      { type: 'string', description: 'Preferred time, 24h HH:MM' },
    partySize: { type: 'integer', minimum: 1, maximum: 12 },
  },
  required: ['date', 'partySize'],
} as const;   // keep literal types so the input can be inferred

await document.modelContext?.registerTool({
  name: 'search_availability',
  title: 'Search available tables',
  description:
    'Find open tables at Fjord Table for a date, time and party size. ' +
    'Returns up to five nearby time slots. Does not make a booking.',
  inputSchema: searchSchema,
  annotations: { readOnlyHint: true },
  async execute({ date, time, partySize }, { signal }) {
    // Inferred: date: string, partySize: number, time: string | undefined
    const slots = await availability.search({ date, time, partySize, signal });
    bookingPanel.showSlots(slots);
    return { date, partySize, slots: slots.map((s) => s.time) };
  },
});
```

Listing 5.6 is flat-shape code, as the types describe. It registers directly for brevity. Production code should pass the same object to `registerAgentTool()` from Listing 5.3. The inference depends on the schema keeping its literal types: write it inline, or mark a separate constant `as const`, as here. A property listed in `required` becomes a required field and the rest become optional, so the compiler makes you handle a missing `time`. (This listing type-checks with TypeScript 5.9 and webmcp-types 0.1.10, using stub declarations for Fjord Table’s own objects. I re-ran the check on 2 November 2026.) The types also catch the silent-drop problem from ②: a misspelled member such as `inputschema` is a compile error in an object literal. But the types describe *your* side of the boundary only. At run time the agent can still send anything, so `checkBookingInput()` stays.

## Waiting while tools are still registering

`registerTool()` returns a promise. A view that registers several tools, or that fetches a configuration before it registers any, is not finished when the function that started the work returns. A browser agent can take an observation in that gap and see a partial catalog. Issue #328 describes the race for the first load and for a route change. Pull request #373, merged 24 November 2026, adds `waitForToolsUntil()` for that race. It does not close the issue.[^ch05-49]

The signature is `undefined waitForToolsUntil(Promise<any> promise)` in both shapes. Only the home differs. Chrome 160 documents it on `document.modelContext`. Current spec text puts it on `window.toolManager`, where it moved with registration on 14 December 2026. Listing 5.2 shows the spec home, and the `waitForToolsUntil()` helper in Listing 5.3 picks the home a build actually has.[^ch05-dec] The method returns `undefined`. Awaiting it does not wait for your tools. It records the promise you pass. You can call it more than once, and each call adds one promise. The document’s tools are ready when every recorded promise has settled. Fulfilment and rejection both count. The draft also arms an implementation-defined timer on each call. When that timer fires, the promise is removed from the pending set even if it has not settled, so a promise that never settles cannot keep the document not-ready forever.[^ch05-49]

Pass the promise while it is still pending. In the Chromium tree at commit `dc7d570dff77eca05dae42b1fa6e3b816205a94f` (25 November 2026, canary 160.0.8185.0), a promise that has already settled is ignored. The specification would append it and then remove it. A call made after the work has finished does not cover that work.[^ch05-50]

`getTools()` does not read this state. The pull request leaves that wiring, and any change to how `toolchange` is dispatched, for a follow-up. What the draft specifies is the observation a browser agent takes. Each document in that snapshot carries a `tools ready` boolean. The agent may use the flag, with its own heuristics and its own timeout, to decide whether to act or to wait for a later observation. Changing the flag does not by itself cause an observation.[^ch05-49]

The boolean starts as `true`. Issue #328 was still open on 27 November 2026. The draft’s note on it says a new document should start not-ready, unless it is not allowed to use the `tools` feature, so a page can call `waitForToolsUntil()` before the first observation. The lifecycle point is not chosen. Until that lands, a page that registers tools after the document exists has to make the call itself. A document that never calls the method is ready, on the specification’s current text, from the moment it is created.[^ch05-51]

Chrome’s 10 seconds are not that specification timer. At the same Chromium commit the renderer does not drop the promise after 10 seconds. The first unsettled promise starts a warning timer of 10 seconds, and the page then gets a console warning that agents may stop waiting. The comment on the constant says the delay matches the actor observation timeout. That timeout, `kActorObservationDelayTimeout`, defaults to 10 seconds and ends the agent’s observation wait. A browser test in that revision shows a script-tools wait finishing on the timeout while the promise is still pending. The document stays not ready until the promises settle. The commit’s own message is about shipping the method. It had been gated by a runtime feature named `WebMCPWaitForToolsUntil`, so an origin-trial page could not call it. The commit removes that flag and exposes the method wherever `ModelContext` is exposed. The 10-second warning was already in `model_context.cc` at that revision. I have not run Chrome 160.[^ch05-50]

The same revision reports a frame as loading until `DOMContentLoaded`, and as waiting while a `waitForToolsUntil()` promise is outstanding. The commit message says an observation that waits on script tools waits at least until `DOMContentLoaded`. That is `GetScriptToolsReadyState` in Chromium. It is not the specification’s initial value of `true`.[^ch05-50]

Call it through the helper, which feature-detects both homes:

```js
waitForToolsUntil(toolsUpdated);   // Listing 5.3
```

Before Chrome 160.0.8185.0 the Chrome home has no such method, and the optional call inside the helper does nothing. When the method is present it can still throw. Listing 5.7 catches `InvalidStateError` and `NotAllowedError` around the helper for exactly that reason.

`Promise.all()` rejects as soon as one `registerTool()` rejects. Rejection is settlement. If that combined promise is the only one you passed, the document becomes ready while the other registrations are still pending. `Promise.allSettled()` waits until every one of them has finished. A retry, or the abort that rolls a partial batch back, has to happen inside the promise you pass. Work that starts after that promise has settled is not covered.

Listing 5.7 puts the rollback inside the promise and registers through the dual-shape helper, so a `false` result counts as a failure alongside a rejection. It ran on 23 December 2026 in this chapter's demo suite on Chromium 156, where a `false` result rolled the batch back as printed. It was not run on Chrome 160. The helper's spec-shape regrouping was exercised against a `toolManager` mock that day, not in any Chrome build.

**Listing 5.7** `chapters/05-registering-tools/wait-for-tools.js` — hold agents until every registration has settled, including the rollback

```js
import { registerAgentTool, waitForToolsUntil } from './agent-tools.js';

// Pass a promise that is still pending. Promise.all() would reject on the
// first failure and end the wait while other registerTool() calls are running.
export function registerToolsWhenReady(tools, signal) {
  const batch = new AbortController();
  const batchSignal = signal ? AbortSignal.any([signal, batch.signal]) : batch.signal;
  const toolsUpdated = (async () => {
    const results = await Promise.allSettled(tools.map((tool) =>
      registerAgentTool(tool, { signal: batchSignal })
    ));
    if (results.some((result) => result.status === 'rejected' || result.value === false)) {
      batch.abort();
    }
    return results;
  })();
  // A synchronous InvalidStateError or NotAllowedError must not skip the return.
  try {
    waitForToolsUntil(toolsUpdated);
  } catch (err) {
    if (err?.name !== 'InvalidStateError' && err?.name !== 'NotAllowedError') throw err;
  }
  return toolsUpdated;
}
```

The abort that removes the tools which did register is part of `toolsUpdated`, so the wait covers it when `waitForToolsUntil()` returns. The registration calls have already started when `waitForToolsUntil()` runs. The method throws `InvalidStateError` or `NotAllowedError` synchronously, before it records the promise. The `try` handles those two names, so `return toolsUpdated` still runs and the caller receives the batch promise. The `catch` rethrows any other exception.

Chapter 10 uses the same method when a route changes and the previous route’s tools are aborted first. `toolchange` still fires once per registration and once per unregistration. Issue #374, open on 27 November 2026, asks whether those events should be coalesced. The draft still fires one event per change.[^ch05-52]

The method throws. It does not return a rejected promise. A document that is not fully active throws `InvalidStateError`. A document that is not allowed to use `tools` throws `NotAllowedError`. Appendix A puts those next to the other exceptions. Neither throw was in the Chromium 156 probes.

## Seeing your tools

Before you hand your tools to an agent, have a look at them yourself. Chrome DevTools has a WebMCP pane in the Application panel. It lists the tools registered on the current tab with their names and descriptions as agents see them, logs every call with its input, output and status, and lets you run a tool by hand with parameters you enter.[^ch05-48] Running `book_table` with `partySize: 40` and confirming that you get back a helpful `{ status: 'error', code: 'INVALID_INPUT' }` result, not a rejected call, takes a minute, and it tests exactly what this chapter has been about. Chapter 14 covers testing and evals properly.

## Fjord Table so far

**Table 5.7 — Fjord Table’s tools at the end of Chapter 5**

| Tool | Registered | Inputs | Returns | Annotation |
|---|---|---|---|---|
| `search_availability` | At startup, for the life of the page | `date`, `partySize` (required), `time` | `{ date, partySize, slots }` | `readOnlyHint` |
| `book_table` | While the booking view is open | `date`, `time`, `partySize` (required), `seating`, `notes` | `{ status: 'booked', reference, … }`, or `{ status, code, message }` for a recoverable failure (Chapter 11’s vocabulary) | `consequentialHint` |

Both tools wrap code Fjord Table already had, both put their results on screen before they return, and neither asks the agent for anything the site already knows. Both return values for anything the agent can fix and keep exceptions for bugs. And both are registered through one helper that treats WebMCP as optional.

## Chapter summary

- Registration has two homes in December 2026. Chrome 159 stable and Chrome 160 early stable register flat dictionaries on `document.modelContext`, one `ModelContext` per document, exposed only in secure contexts. Current spec text, through pull request #429 (22 December 2026), registers on `window.toolManager` and leaves `document.modelContext` with `getTools()` and `toolchange`. Tools belong to the document and disappear with it either way. `modelContext` moved from `navigator` in May 2026 because a `Window` can outlive its first document, and `provideContext()` and `clearContext()` were removed in March 2026 because they let any script replace a site’s tools.
- Feature-detect the method on its home: `'toolManager' in window` for the spec shape, `'modelContext' in document` for the Chrome trial shape. Presence doesn’t guarantee permission. Registration can still reject with `NotAllowedError` (Permissions Policy `tools`, default `'self'`, not renamed) or `InvalidStateError` (a document that isn’t fully active). Detect, then await and catch. Listing 5.3 is the bridge, and it prefers the spec home when a build exposes both.
- Write the flat tool (`name`, `description` and `execute` required in Chrome, `title`, both schemas and `annotations` optional there) and let the helper nest it. In spec text `name` and `execute` are always required, `naturalLanguageProperties` is optional as a whole, and `description`, `inputSchema` and `outputSchema` are required inside it. Omitting that dictionary registers a generic tool that other documents can call and the browser agent cannot see. Options are `signal` and `exposedTo`, with `exposedTo` defaulting to `[]`, same-origin only. Registration resolves to `undefined`. Unknown dictionary members are silently ignored, which is why a flat dictionary must never go straight to `window.toolManager`.
- Names must be 1–128 characters of ASCII letters, digits, `_`, `-` and `.`, unique within the document. These are MCP’s recommended rules, enforced. Descriptions can’t be empty and are the most important text you write. Chrome suggests keeping descriptions under 500 characters and outputs under 1,500.
- Schemas are stringified at registration and aren’t validated, and neither are calls against them. December made both schemas required for model-facing tools in spec text, without making the browser validate anything. A schema or input that serializes to a non-object now rejects with `TypeError`, arrays accepted. Validate strictly in code, keep schemas simple and descriptive, and ask only for what the tool needs.
- `execute(input, { signal })` receives a fresh object parsed from JSON. Its return value is serialized with `JSON.stringify()`: under the draft, `undefined`, `BigInt` and circular values fail (a proposal would turn `undefined` into `"null"`), and thrown errors reach the caller only as `OperationError`. Chromium 156 still says `UnknownError`, returns plain strings without quotes and turns `undefined` into the string `undefined`, and a Chrome documentation co-author has called the Chrome behaviour wrong. Resolve only when the page shows the same state, and return recoverable failures as values the agent can act on.
- Unregister by aborting the `AbortSignal` passed at registration. One controller can remove many tools, and a view that owns several tools should register them as a batch. Unregistering doesn’t cancel a call that is already running, and changing what the model reads means unregistering and registering again.
- `waitForToolsUntil(promise)` records that asynchronous registration is still in progress, on `document.modelContext` in Chrome 160 and on `window.toolManager` in spec text. Call it while the promise is pending, through the helper in Listing 5.3. `Promise.allSettled()` covers every registration in the batch. `Promise.all()` can settle, by rejecting, while other registrations are still running. Put a retry or a rollback abort inside that same promise. The method returns `undefined` and throws `InvalidStateError` or `NotAllowedError` synchronously. Listing 5.7 catches those two and still returns the batch promise. `getTools()` does not wait. The specification’s timeout is implementation-defined. In Chrome 160.0.8185.0 a 10-second timer warns, and the agent observation times out at 10 seconds. The document stays not ready until the promises settle. Listing 5.7 ran in Chromium 156 on 23 December 2026. The Chrome 160 timer behaviour was not re-tested in this book, and the spec-shape path was exercised against a mock, not run in a Chrome build.
- Still open: who validates schemas and results (issue #92), the `undefined` and plain-string results, whether `tool.execute()` will resolve with a JavaScript value instead of a string, continuation tokens (an explainer, not yet in the draft or in Chrome), `null` results after navigation, the old `UnknownError` in Chrome, when a new document should start not-ready (issue #328), and small naming questions (`registerTool()`’s return value, empty titles, `execute` versus `run`). The `Tool` interface has merged (Appendix E), and generic tool calling has partly landed (Appendix F).

Chapter 6 picks up where this one stops: the four annotation hints Fjord Table has been setting without explanation, the step-by-step lifecycle of a call with its `toolactivated` and `toolcancel` events and their two possible homes, cancellation through the per-call signal, and how the platform errors in Table 5.5 reach the caller.

## Notes

[^ch05-1]: Chrome for Developers, “WebMCP best practices”, by Alexandra Klepper, Maxim Salnikov and François Beaufort (published 18 May 2026, updated 30 October 2026, retrieved November 2026), including “Enforce architectural constraints”. <https://developer.chrome.com/docs/ai/webmcp/best-practices>
[^ch05-2]: WebMCP specification, Draft Community Group Report, 27 October 2026 (retrieved 2 November 2026), §4.1 Extensions to Document, §4.2 ModelContext interface, §4.3 Events and the IDL index. The IDL is the same as in the 15 October 2026 draft. <https://webmachinelearning.github.io/webmcp/#idl-index>
[^ch05-3]: Observed by the author in Chromium 156.0.8078.4 (Playwright 1.64.1, headless) with `--enable-features=WebMCPTesting`, on a localhost page, on 15 October 2026 and again on 2 November 2026 with identical results. The probe script, `chapters/05-registering-tools/tests/chromium-probe.mjs`, is in the book’s demos repository, run it with `npm run probe:chrome`. Chrome 156 reached the stable channel as 156.0.8078.80 on 20 October 2026, a later build than the one probed. <https://github.com/webmaxru/webmcp-book-demos/tree/main/chapters/05-registering-tools>
[^ch05-4]: WebMCP specification, §3 Supporting concepts (model context, tool map, tool definition, tool execution error table). <https://webmachinelearning.github.io/webmcp/#supporting-concepts>
[^ch05-5]: webmachinelearning/webmcp issue #101, “`navigator.modelContext.provideContext` allows overwriting of previously registered tools in the same environment” (opened 20 February 2026), including the editor’s comment of 3 March 2026, and pull request #132, “Remove `provideContext()` and `clearContext()`” (merged 5 March 2026). <https://github.com/webmachinelearning/webmcp/issues/101>
[^ch05-6]: webmachinelearning/webmcp issue #130, “Tool unregistration design” (opened 5 March 2026, closed 26 March 2026), and pull request #147, “Spec `registerTool()` takes an optional `AbortSignal`” (merged 26 March 2026). <https://github.com/webmachinelearning/webmcp/issues/130>
[^ch05-7]: webmachinelearning/webmcp issue #173, “Make tools Document-scoped instead of Window-scoped” (opened 28 April 2026), and pull requests #177, “Scope `ModelContext` to `Document`” (merged 19 May 2026), and #184, “Move the `modelContext` getter to `Document`” (merged 27 May 2026). <https://github.com/webmachinelearning/webmcp/issues/173>
[^ch05-8]: Chrome for Developers, “Imperative API” (published 18 May 2026, updated 16 October 2026, retrieved November 2026). <https://developer.chrome.com/docs/ai/webmcp/imperative-api>
[^ch05-9]: Web IDL Standard (WHATWG): the `[SecureContext]` extended attribute, dictionary conversion (unknown members ignored, missing required members throw `TypeError`), and exception handling for operations and callbacks that return promises. <https://webidl.spec.whatwg.org/>
[^ch05-10]: W3C, “Secure Contexts” (Candidate Recommendation Draft), on secure contexts and potentially trustworthy origins. <https://w3c.github.io/webappsec-secure-contexts/>
[^ch05-11]: Chrome for Developers, “WebMCP” (published 18 May 2026, updated 7 October 2026, retrieved November 2026), sections “Get started”, “Local WebMCP” and “Permissions policy”. <https://developer.chrome.com/docs/ai/webmcp>
[^ch05-12]: WebMCP specification, §4.2, the `registerTool(tool, options)` method steps. <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-registertool>
[^ch05-13]: WebMCP specification, §4.4 Permissions policy integration (policy-controlled feature “tools”, default allowlist `'self'`). <https://webmachinelearning.github.io/webmcp/#permissions-policy>
[^ch05-14]: WebMCP specification, §4.2.1 ModelContextTool dictionary (including ToolAnnotations), §4.2.2 ToolExecuteCallbackOptions dictionary and §4.2.3 ModelContextRegisterToolOptions dictionary. <https://webmachinelearning.github.io/webmcp/#model-context-tool>
[^ch05-15]: Model Context Protocol specification, version 2026-07-28, “Tools” (tool names, `inputSchema` dialect, `outputSchema` and structured content). <https://modelcontextprotocol.io/specification/2026-07-28/server/tools>
[^ch05-16]: webmachinelearning/webmcp issue #234, “registerTool should return registered tool instead of undefined” (opened 29 July 2026, comments of 10 and 14 August and 3 October 2026, open as of 2 November 2026). <https://github.com/webmachinelearning/webmcp/issues/234>
[^ch05-17]: webmachinelearning/webmcp pull request #347, “Handle re-registration during input serialization” (merged 15 October 2026 as commit 3279798). <https://github.com/webmachinelearning/webmcp/pull/347>
[^ch05-18]: Chromium issue 573722078, “WebMCP: Renderer killed when `registerTool()`’s `inputSchema` serialization registers a tool with the same name” (filed 14 October 2026). Chromium marked it Fixed, but the fix (crrev.com/c/8583183) was reverted (crrev.com/c/8575491) and hadn’t relanded as of 15 October 2026. <https://issues.chromium.org/issues/573722078>
[^ch05-19]: Chrome for Developers, “WebMCP tool security” (published 9 June 2026, updated 1 September 2026, retrieved November 2026), section “Set character budgets”. <https://developer.chrome.com/docs/ai/webmcp/secure-tools>
[^ch05-20]: WebMCP specification, 23 November 2026, §4.2.6 Tool Interface, and the `getTools()` steps that fill it, including the empty string for a missing title (retrieved 23 November 2026). The 27 October draft section was “RegisteredTool Dictionary” at `#registered-tool`. <https://webmachinelearning.github.io/webmcp/#tool-interface>
[^ch05-21]: webmachinelearning/webmcp issue #224, “Tool `title` and `inputSchema`: what to expose when not provided?” (opened 21 July 2026, open). <https://github.com/webmachinelearning/webmcp/issues/224>
[^ch05-22]: WebMCP specification, §6.3.1.1 Metadata / Description Attacks (Tool Poisoning) and §6.4.2 Restricting maximum input lengths. <https://webmachinelearning.github.io/webmcp/#mitigation-restrict-input-lengths>
[^ch05-23]: webmachinelearning/webmcp issue #73, “Consider restricting maximum input lengths” (opened 30 January 2026, open). <https://github.com/webmachinelearning/webmcp/issues/73>
[^ch05-24]: WHATWG Infra Standard, “serialize a JavaScript value to a JSON string” (calls `JSON.stringify()` and throws a `TypeError` if the result is `undefined`). <https://infra.spec.whatwg.org/#serialize-a-javascript-value-to-a-json-string>
[^ch05-25]: WebMCP specification, §3, “tool execute steps” and “invoke the execute callback” (including the note on unregistration and re-registration races). <https://webmachinelearning.github.io/webmcp/#invoke-the-execute-callback>
[^ch05-26]: webmachinelearning/webmcp issue #92, “Who owns the validation layer?” (opened 17 February 2026), including the working group resolution recorded on 5 March 2026 and comments by François Beaufort (14 October 2026), Samuel Dallstream (16 October 2026) and Johann Hofmann (30 October 2026), and pull request #289, “Input validation” (closed without merging, 1 October 2026). <https://github.com/webmachinelearning/webmcp/issues/92>
[^ch05-27]: webmachinelearning/webmcp pull request #352, which added Samuel Dallstream (Microsoft) as a spec editor (merged 20 October 2026). <https://github.com/webmachinelearning/webmcp/pull/352>
[^ch05-28]: WebMCP explainer (README), “Best Practices”, including “Keeping agent-facing parts of a tool definition updated” and “Reliability and Error Handling”. <https://github.com/webmachinelearning/webmcp#best-practices>
[^ch05-29]: WebMCP specification, §6.3.3 Privacy Leakage Through Over-Parameterization. <https://webmachinelearning.github.io/webmcp/#privacy-leakage-over-parameterization>
[^ch05-30]: Chrome for Developers, “Build your user’s agentic workflows with WebMCP tools”, by André Cipriani Bandarra and Maxim Salnikov (published 26 August 2026, updated 30 October 2026, retrieved November 2026), sections “Enforce trust boundaries” and “Fail gracefully and enable recovery”. <https://developer.chrome.com/docs/ai/webmcp/build-tools>
[^ch05-31]: WebMCP specification, §4.2, the `executeTool(tool, inputObject, options)` method steps and the accompanying note on cross-origin error reporting. <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-executetool>
[^ch05-32]: webmachinelearning/webmcp pull request #324, “Treat an omitted `executeTool()` input as an empty object” (merged 29 September 2026). <https://github.com/webmachinelearning/webmcp/pull/324>
[^ch05-33]: WebMCP specification, §5 Interaction with agents, §5.2 Page observations. <https://webmachinelearning.github.io/webmcp/#interaction-with-agents>
[^ch05-34]: webmachinelearning/webmcp issue #361, “executeTool(): spec JSON-encodes strings and rejects undefined, Chrome and WPT do neither” (opened 23 October 2026), including François Beaufort’s comment of 26 October 2026 and the Chromium change he links (crrev.com/c/8657321). Open as of 2 November 2026. <https://github.com/webmachinelearning/webmcp/issues/361>
[^ch05-35]: webmachinelearning/webmcp pull request #339, “Replace UnknownError with specific DOMException types.” (merged 8 October 2026 as commit b206dae). <https://github.com/webmachinelearning/webmcp/pull/339>
[^ch05-36]: WebMCP explainer (README), “Imperative Tool Registration: `document.modelContext`”. <https://github.com/webmachinelearning/webmcp>
[^ch05-39]: webmachinelearning/webmcp, “Continuation Tokens” explainer by Mark Foltz (pull request #327, merged 2 October 2026). <https://github.com/webmachinelearning/webmcp/blob/main/continuations-explainer.md>
[^ch05-40]: webmachinelearning/webmcp pull request #336, “Allow executeTool() to return null.” (closed without merging, 7 October 2026), including comments by Chrome and spec editors on Blink’s `Promise<DOMString?>`. <https://github.com/webmachinelearning/webmcp/pull/336>
[^ch05-41]: WebMCP specification, §3, “notify documents of a tool change”, including the note and example on task ordering. <https://webmachinelearning.github.io/webmcp/#notify-documents-of-a-tool-change>
[^ch05-42]: Dominic Farolino, “Introduce the `Tool` interface”, webmachinelearning/webmcp pull request #348 (opened 15 October 2026, merged 19 November 2026). <https://github.com/webmachinelearning/webmcp/pull/348>
[^ch05-43]: WebMCP specification, §3, “unregister a tool”, including the note on in-flight executions. <https://webmachinelearning.github.io/webmcp/#model-context-unregister-a-tool>
[^ch05-44]: webmachinelearning/webmcp pull request #202, “Reject registerTool() promise when signal is aborted” (merged 17 June 2026). <https://github.com/webmachinelearning/webmcp/pull/202>
[^ch05-45]: webmachinelearning/webmcp issue #167, “Proposal: Dynamic Tool Definitions in WebMCP” (closed 29 September 2026), and issue #255, “Tool collections: coarse-grained grouping with progressive disclosure” (opened 22 August 2026, open). <https://github.com/webmachinelearning/webmcp/issues/255>
[^ch05-46]: webmachinelearning/webmcp issue #158, “Rename `execute` to `run`” (opened 1 April 2026, open). <https://github.com/webmachinelearning/webmcp/issues/158>
[^ch05-47]: webmcp-types on npm (version 0.1.10, published 28 September 2026 and still the latest on 2 November 2026, source at github.com/webmachinelearning/webmcp-types). <https://www.npmjs.com/package/webmcp-types>
[^ch05-48]: Chrome for Developers, “Debug WebMCP tools”, the WebMCP pane in Chrome DevTools (Application panel, retrieved November 2026). <https://developer.chrome.com/docs/devtools/application/webmcp>

[^ch05-output-schema]: webmachinelearning/webmcp pull request #254, “Add `outputSchema` to `ModelContextTool` and `RegisteredTool`”, merged 2 November 2026. <https://github.com/webmachinelearning/webmcp/pull/254>
[^ch05-49]: WebMCP specification, Draft Community Group Report, 24 November 2026 (retrieved 27 November 2026): `waitForToolsUntil(promise)` in the `ModelContext` IDL and its method steps (append the promise, treat fulfilment and rejection as settlement, and an implementation-defined timeout that removes the promise), the non-normative description, and §5.2 Page observations (`tools ready` on an observed tool collection, and the note that toggling it does not cause an observation). Pull request #373, “Signal tool stability with waitForToolsUntil() for user agent observations”, merged 24 November 2026 at 03:10 UTC. Its description says wiring the wait into `getTools()`, and changing `toolchange` dispatch, is deferred. <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-waitfortoolsuntil> <https://github.com/webmachinelearning/webmcp/pull/373>
[^ch05-50]: Chromium commit `dc7d570dff77eca05dae42b1fa6e3b816205a94f`, “WebMCP: Ship waitForToolsUntil() with the WebMCP origin trial”, Khushal Sagar, 25 November 2026, `refs/heads/main@{#1754836}`, reviewed at <https://chromium-review.googlesource.com/c/chromium/src/+/8839808>. Chromium Dash records canary deployment 160.0.8185.0 (retrieved 27 November 2026): <https://chromiumdash.appspot.com/commit/dc7d570dff77eca05dae42b1fa6e3b816205a94f>. The commit removes the `WebMCPWaitForToolsUntil` runtime feature. At that revision, `ModelContext::waitForToolsUntil` in `third_party/blink/renderer/core/script_tools/model_context.cc` ignores an already-settled promise, and `kWaitForToolsWarningDelay` is 10 seconds and logs a console warning. It does not set script tools ready. `kActorObservationDelayTimeout` in `components/actor/core/actor_features.cc` defaults to 10 seconds. `RenderFrameHostImpl::GetScriptToolsReadyState` returns loading until `DOMContentLoaded`. No Chrome 160 run was made for this chapter.
[^ch05-51]: webmachinelearning/webmcp issue #328, “Signaling tool stability to agents”, still open on 27 November 2026. The 24 November draft keeps the inline issue: `tools ready` should start false unless the document is not allowed to use `tools`, and the lifecycle point is unresolved. <https://github.com/webmachinelearning/webmcp/issues/328>
[^ch05-52]: webmachinelearning/webmcp issue #374, “Batch toolChange notifications for tool registry changes”, opened 4 November 2026, still open on 27 November 2026. Pull request #373 adds the same question as an inline issue on the notify-documents steps. <https://github.com/webmachinelearning/webmcp/issues/374>
[^ch05-output-validation]: webmachinelearning/webmcp issue #92, “Who owns the validation layer?”, open on 15 November 2026; the November comments continue to discuss output mismatch handling and do not establish native `executeTool()` rejection behavior. <https://github.com/webmachinelearning/webmcp/issues/92>
[^ch05-output-extension]: GoogleChromeLabs/webmcp-extension pull request #98, “Add support for tool outputSchema”, open on 15 November 2026; the example validates results in the agent host before model delivery. <https://github.com/GoogleChromeLabs/webmcp-extension/pull/98>
[^ch05-dec]: December 2026 actualization, checked 23 December 2026. WebMCP specification text through pull request #429 (22 December 2026, a tool result is dropped if serializing it makes the document inactive), including pull request #404 (4 December 2026, `exposedTo` defaults to `[]`), pull request #410 (8 December 2026, schemas and execution input that serialize to a non-object reject with `TypeError`, arrays accepted), pull request #416 (14 December 2026, `window.toolManager` takes over `registerTool()`, `waitForToolsUntil()`, `toolactivated` and `toolcancel`, with `naturalLanguageProperties`), pull request #417 (16 December 2026, `naturalLanguageProperties` optional as a whole, validation only when present) and pull request #420 (18 December 2026, `tool.execute(input, options)`, `Promise<DOMString>`, a pure move from `executeTool()`) <https://webmachinelearning.github.io/webmcp/> <https://github.com/webmachinelearning/webmcp/pull/416> <https://github.com/webmachinelearning/webmcp/pull/420>. Chrome for Developers, “WebMCP API updates” (updated 14 December 2026) and “Imperative API” (updated 26 November 2026) for the flat trial shape, optional `outputSchema` in Chrome 159 and `waitForToolsUntil()` on `document.modelContext` in Chrome 160 <https://developer.chrome.com/docs/ai/webmcp/updates> <https://developer.chrome.com/docs/ai/webmcp/imperative-api>. Chromium `WebMCPv2` flag code and the planned JavaScript-value return are from Chromium change text quoted in pull request #420. This chapter's demo suite was re-run on Chromium 156 on 23 December 2026 and passed, and the helper's spec-shape path was exercised against a `toolManager` mock. No Chrome 159, Chrome 160 or `toolManager` build was run.
