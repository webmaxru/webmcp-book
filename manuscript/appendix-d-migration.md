# Appendix D: Migration Notes: navigator.modelContext to document.modelContext to window.toolManager

> *“WebMCP is currently focused on the imperative `document.modelContext.registerTool()` API described above, which is what the specification defines.”*
>
> — WebMCP README, November 2026[^appd-1]
>
> That sentence was true in November. In December 2026 the draft moved registration to `window.toolManager` while Chrome kept the flat shape, so this appendix now covers three eras.[^appd-dec]

If you wrote WebMCP code in the first half of 2026, or you’re reading a tutorial from back then, it probably starts with `navigator.modelContext.provideContext({ tools: [...] })`. None of that runs in a current browser. This appendix shows what changed, when, and how to port the code, using the same Fjord Table tools in both shapes. Chapter 5 tells the story behind the two big changes. This appendix is the practical checklist, and since this edition it also covers the shorter step from the book’s first edition (October 2026) to November 2026 (Section D.6) and the December 2026 move to the `toolManager` shape (Section D.7).

The dates come from the commit history of the specification repository, `webmachinelearning/webmcp`, read on 14 October 2026 and re-checked on 15 October 2026. I checked the merge times of the key pull requests against GitHub’s own records.[^appd-2] The specification has no changelog section of its own, so the commit log is the record. The “after” code for the first two eras was tested in Chromium 156.0.8078.4 with `--enable-features=WebMCPTesting`. The listings and their tests are in the book’s demos repository, in `appendices/d-migration/`, and I re-ran all 20 checks on 2 November 2026: they still pass. The suite was re-run on 23 December 2026 and passed, 22 checks, with Listing D.6 syntax-checked among them. The helper policy D.6 prints was exercised that day against a `toolManager` mock in the Fjord Table demo (Chapter 14). The D.6 file itself is not imported by the suite, and no `toolManager` build was run.

## D.1 What changed, and when

**Table D.1 — API-shape changes in the WebMCP specification, February to October 2026**

| Date (UTC) | Change | Pull request / commit |
|---|---|---|
| 5 March 2026 | `provideContext()` and `clearContext()` removed | #132, `fe84c67`[^appd-3] |
| 26 March 2026 | `registerTool()` takes an optional `AbortSignal`, and `unregisterTool(name)` is removed | #147, `6708e33`[^appd-4] |
| 19 May 2026 | `ModelContext` scoped to the `Document` instead of the `Navigator` | #177, `986f461`[^appd-5] |
| 27 May 2026 | The `modelContext` getter moved from `Navigator` to `Document` | #184, `c7b5c70`[^appd-6] |
| 8 June 2026 | `registerTool()` returns a promise | #200, `ec37ec4`[^appd-7] |
| 11 June 2026 | `ModelContextClient` (the execute callback’s second argument, with `requestUserInteraction()`) removed | #205, `067a1c9`[^appd-8] |
| 19 August 2026 | The execute callback receives `{ signal }` for cancellation | #247, `83e893a`[^appd-9] |
| 8 October 2026 | Declarative API removed from the specification | #338, `14ae813`[^appd-10] |
| 8 October 2026 | `UnknownError` replaced by specific exception names in `executeTool()` | #339, `b206dae`[^appd-11] |

Two of these rows break old code outright: 5 March and 27 May. The others change details you’ll meet while porting. The two October rows don’t affect migration from `navigator`, but they explain what you see in Chrome today (Appendix A, Tables A.7 and A.8). And the table stops in October for a reason. The draft of 27 October 2026 has exactly the same IDL as the 15 October one. The IDL changes after that date are `outputSchema`, the `Tool` interface and `waitForToolsUntil()` (Section D.6), then the December move to `window.toolManager` and `tool.execute()` (Section D.7).

![Figure D.1 — The WebMCP API shape, February to November 2026: from navigator.modelContext with provideContext() to document.modelContext with registerTool(tool, { signal }), a draft with no IDL change on 27 October, and the open proposals that could change code again. The December 2026 move to window.toolManager is in Section D.7 and is not drawn.](images/figure-d-1.png)

## D.2 Before: the early-2026 shape

Listing D.1 is Fjord Table’s two tools written the way the explainer and early tutorials wrote them, close to the example in the explainer of November 2025.[^appd-12] It uses everything that has gone since: the `navigator` namespace, `provideContext()` to set the whole tool list in one call, `clearContext()` to drop it, and a second `execute` argument (a `ModelContextClient`) whose `requestUserInteraction()` asked the browser to let the page talk to the user mid-call.

**Listing D.1** `appendices/d-migration/before/fjord-tools.before.js` — before: Fjord Table’s tools with `provideContext()`

```js
// BEFORE (navigator.modelContext, early 2026). Does not run in current browsers.
// provideContext() replaced the page's whole tool set; clearContext() removed it.
if ('modelContext' in navigator) {
  navigator.modelContext.provideContext({
    tools: [
      {
        name: 'search_availability',
        description: 'Find open tables at Fjord Table for a date, time and party size.',
        inputSchema: {
          type: 'object',
          properties: {
            date: { type: 'string', description: 'Visit date, YYYY-MM-DD' },
            time: { type: 'string', description: 'Preferred time, 24h HH:MM' },
            partySize: { type: 'integer', minimum: 1, maximum: 12 }
          },
          required: ['date', 'partySize']
        },
        async execute({ date, time, partySize }) {
          const slots = await availability.search({ date, time, partySize });
          return { date, partySize, slots: slots.map((s) => s.time) };
        }
      },
      {
        name: 'book_table',
        description: 'Book a table at Fjord Table. Asks the user to confirm first.',
        inputSchema: {
          type: 'object',
          properties: {
            date: { type: 'string' },
            time: { type: 'string' },
            partySize: { type: 'integer', minimum: 1, maximum: 12 },
            name: { type: 'string' }
          },
          required: ['date', 'time', 'partySize', 'name']
        },
        // The second argument was a ModelContextClient.
        async execute(booking, client) {
          const ok = await client.requestUserInteraction(() => confirmBooking(booking));
          if (!ok) return { booked: false, reason: 'The user declined.' };
          return { booked: true, reference: await bookings.create(booking) };
        }
      }
    ]
  });

  // Leaving the booking view: drop every tool on the page.
  window.addEventListener('pagehide', () => navigator.modelContext.clearContext());
}
```

Listing D.2 is the other early pattern: adding and removing single tools with `registerTool()` and `unregisterTool(name)`. `registerTool()` returned nothing then.[^appd-4][^appd-7]

**Listing D.2** `appendices/d-migration/before/register-unregister.before.js` — before: registering and unregistering by name

```js
// BEFORE (navigator.modelContext, February 2026). Does not run in current browsers.
// registerTool() returned nothing, and tools were removed by name.
navigator.modelContext.registerTool({
  name: 'search_availability',
  description: 'Find open tables at Fjord Table for a date, time and party size.',
  inputSchema: { type: 'object', properties: { date: { type: 'string' } }, required: ['date'] },
  async execute({ date }) {
    return { date, slots: (await availability.search({ date })).map((s) => s.time) };
  }
});

// Any script on the page could do this, including to tools it didn't register.
navigator.modelContext.unregisterTool('search_availability');
```

In Chromium 156 neither listing works (tested). `'modelContext' in navigator` is `false`, so Listing D.1’s guard quietly skips everything: no error, and no tools. Listing D.2 has no guard and throws a `TypeError` on its first line. The quiet failure is the dangerous one. The page keeps working for people, and agents simply find nothing.

## D.3 After: the current shape

Listing D.3 is the same two tools for the flat shape, the draft dated 27 October 2026 and the shape Chrome’s trial still runs.[^appd-13] Section D.7 carries them into the December shape. It is close to Chapter 5’s Listing 5.1, wrapped in a function so the test can call it, and its results follow Chapter 11’s convention: a booking returns `status: 'booked'`, and a guest who says no in the page’s dialog gives `status: 'cancelled_by_user'`.

**Listing D.3** `appendices/d-migration/after/fjord-tools.js` — after: Fjord Table’s tools on `document.modelContext`

```js
// AFTER (document.modelContext, 27 October 2026 draft; Chromium 156).
// One registerTool() call per tool, one AbortController per view.
export async function registerFjordTools({ availability, bookings, confirmBooking }) {
  if (!('modelContext' in document)) return null;   // progressive enhancement
  const view = new AbortController();
  const options = { signal: view.signal };

  await document.modelContext.registerTool({
    name: 'search_availability',
    description: 'Find open tables at Fjord Table for a date, time and party size.',
    inputSchema: {
      type: 'object',
      properties: {
        date: { type: 'string', description: 'Visit date, YYYY-MM-DD' },
        time: { type: 'string', description: 'Preferred time, 24h HH:MM' },
        partySize: { type: 'integer', minimum: 1, maximum: 12 }
      },
      required: ['date', 'partySize']
    },
    annotations: { readOnlyHint: true },
    async execute({ date, time, partySize }, { signal }) {
      const slots = await availability.search({ date, time, partySize, signal });
      return { date, partySize, slots: slots.map((s) => s.time) };
    }
  }, options);

  await document.modelContext.registerTool({
    name: 'book_table',
    description: 'Book a table at Fjord Table. The user confirms in the page first.',
    inputSchema: {
      type: 'object',
      properties: {
        date: { type: 'string' },
        time: { type: 'string' },
        partySize: { type: 'integer', minimum: 1, maximum: 12 },
        name: { type: 'string' }
      },
      required: ['date', 'time', 'partySize', 'name']
    },
    annotations: { consequentialHint: true },
    // The second argument is now { signal }. Confirmation is the page's own UI.
    async execute(booking, { signal }) {
      const ok = await confirmBooking(booking, { signal });
      if (!ok) return { status: 'cancelled_by_user', message: 'The guest declined in the booking dialog.' };
      return { status: 'booked', reference: await bookings.create(booking) };
    }
  }, options);

  // Leaving the booking view: abort() unregisters exactly these two tools.
  window.addEventListener('pagehide', () => view.abort(), { once: true });
  return view;
}
```

Table D.2 lists the changes one by one.

**Table D.2 — Porting map: early-2026 shape to the 27 October 2026 draft**

| Before | After | Notes |
|---|---|---|
| `'modelContext' in navigator` | `'modelContext' in document` | The getter lives on `Document` and exists only in secure contexts.[^appd-13] |
| `navigator.modelContext.provideContext({ tools })` | One `document.modelContext.registerTool(tool, { signal })` per tool | Duplicate names reject with `InvalidStateError` instead of silently replacing a tool. |
| `navigator.modelContext.clearContext()` | `controller.abort()` on the signal(s) you registered with | You can only remove tools you registered yourself. |
| `navigator.modelContext.unregisterTool(name)` | `controller.abort()` | Unregistering doesn’t cancel calls already running (Chapter 6). |
| `registerTool(tool)` returns `undefined` | `await registerTool(tool, options)` | Errors arrive as a rejected promise, not a throw. |
| `execute(input, client)` | `execute(input, { signal })` | The second argument is now options with an `AbortSignal`. |
| `client.requestUserInteraction(cb)` | The page’s own confirmation UI, plus `annotations: { consequentialHint: true }` | See the callout below. |
| Results: any value | Return an object | The browser serializes it to a JSON string. Chromium 156 passes plain strings through unquoted, which the spec’s editors call a Chrome bug (Appendix A, Table A.5, and Section D.6). Use Chapter 11’s statuses, such as `cancelled_by_user` when the person declines. |
| `executeTool(tool, '{"date":"…"}')` (string input) | `executeTool(tool, { date: '…' })` | Chrome deprecated JSON-string input from Chrome 155.[^appd-14] |

Tested in Chromium 156: both tools register, `getTools()` returns them with their annotations, `search_availability` returns its slots through `executeTool()`, `book_table` goes through the page’s confirmation (both the yes and the no path), and `view.abort()` removes both tools and fires `toolchange`.

> **Still in flux: asking the user mid-call**
>
> `requestUserInteraction()` was removed on 11 June 2026 because, in the words of the pull request, “this interface and its only method are not fully specified and not implemented yet”. The removal is meant to last until issue #165 and pull request #204 settle a more permanent design.[^appd-8] So Listing D.1’s `book_table` never worked anywhere as written. Pull request #204, now titled “Replace requestUserInteraction with requestUserInput”, was still open on 2 November 2026 (Section D.6).[^appd-17] Until a replacement lands, confirm consequential actions in your own UI, as Listing D.3 does and Chapter 13 explains.

## D.4 Keeping the “swap the tool set” pattern

To be fair to `provideContext()`, it had one genuinely useful property: a single-page app could switch views and replace the whole tool list in one call. It was removed because the same call let any script on the page wipe out tools it didn’t own.[^appd-3] Chapter 5 tells that story. Listing D.4 keeps the useful half. A tool set owns one `AbortController`, and `replace()` aborts it and registers the new tools under a fresh one. It can only ever remove its own tools.

**Listing D.4** `appendices/d-migration/after/tool-set.js` — a view-scoped tool set that replaces `provideContext()`

```js
// AFTER: the useful half of provideContext(), "swap this view's tools",
// without the dangerous half. It can only remove tools it registered itself,
// and it registers each set all or nothing.
export function createToolSet(modelContext = document.modelContext) {
  let current = null;
  return {
    async replace(tools) {
      current?.abort();                        // drop the previous set (ours only)
      const controller = new AbortController();
      current = controller;
      try {
        await Promise.all(tools.map((tool) =>
          modelContext.registerTool(tool, { signal: controller.signal })));
      } catch (err) {
        controller.abort();                    // roll back the tools that did register
        if (current === controller) current = null;
        throw err;
      }
    },
    clear() {
      current?.abort();
      current = null;
    }
  };
}
```

Tested in Chromium 156: with a tool registered by other code on the same page, `replace([menu_search, opening_hours])` followed by `replace([book_table])` leaves exactly `book_table` and the other code’s tool, and `clear()` leaves only the other code’s tool. Two tools with the same name in one `replace()` call reject with `InvalidStateError`, which `provideContext()` would have accepted without complaint. That rejection is why `replace()` has a `catch`. Since 30 October 2026 Chrome’s best-practices page recommends registering a view’s tools all at once and rolling back the whole batch when one of them fails, so an agent never sees half a tool surface.[^appd-22] The first edition’s version of Listing D.4 didn’t roll back: after a failed `replace()`, the tools that did register stayed. Tested in Chromium 156, the version above leaves no tool of the failed set behind.

## D.5 Finding old code paths

A site that ported half its code, or a library that still has a `navigator` branch, fails quietly. Listing D.5 tells the cases apart, so you can log them.

**Listing D.5** `appendices/d-migration/after/detect.js` — feature detection that spots the legacy namespace

```js
// AFTER: feature detection that also spots outdated code paths.
export function webmcpStatus() {
  if ('modelContext' in document) return 'current';           // document.modelContext
  if ('modelContext' in navigator) return 'legacy-navigator'; // a pre-May-2026 build
  return 'unavailable';
}
```

In Chromium 156 with `WebMCPTesting`, `webmcpStatus()` returns `'current'` (tested). `'legacy-navigator'` should only appear in old builds. A quick search of your codebase for `navigator.modelContext`, `provideContext`, `clearContext`, `unregisterTool` and `requestUserInteraction` finds the rest.



## D.6 From the first edition to now (October to November 2026)

If you followed the first edition of this book, the draft of 27 October 2026 has the same IDL as the 15 October draft the first edition used, line for line (I compared the two IDL indexes), and every listing in this appendix ran unchanged in the same Chromium 156 build.[^appd-13] What moved between those two drafts is around the API, not in it. The November changes are the callout after Table D.3.

**Table D.3 — What changed between the first edition and November 2026, and what to do**

| What changed | When | What to do in your code |
|---|---|---|
| The spec’s editors said Chrome is wrong to return plain strings unquoted, and proposed that `undefined` becomes `"null"` instead of rejecting (issue #361) | 26 October 2026 | Nothing, if you return objects. If a tool returns a bare string, expect it to arrive JSON-quoted once Chrome follows the spec. If a tool returns nothing, don’t depend on the `"undefined"` that Chromium 156 produces.[^appd-16] |
| Chrome’s Imperative API page now points React developers to the `use-webmcp-tool` package (a `useWebMCP` hook) instead of `usewebmcp`, and Vue developers to the `useWebMCP` composable in `@vueuse/core` | 16 October 2026 | Check which package your components use. Chapter 10 covers the React and Vue options.[^appd-18] |
| The same-origin to-do note in the spec’s security section became §6.3.4, “Interaction with the Same-Origin Policy”, with the two-sided opt-in written up | 27 October 2026 | No code change. Links to the old `#violation-same-origin-boundaries` anchor no longer resolve, so update them in your docs and comments.[^appd-19] |
| Chrome’s best-practices page added “register tools all at once” and explicit commit points for cancellation | 30 October 2026 | Make tool sets all or nothing (Listing D.4) and decide where a running tool stops honouring its `signal` (Chapter 6).[^appd-22] |
| Chrome 156 became the stable channel, Chrome 157 follows on 3 November 2026 | 20 October 2026 | Re-run your tests on each new stable version. The origin trial still runs to Chrome 162 (Chapter 15).[^appd-21] |

> **Still in flux: the next migration**
>
> `outputSchema` (#254) merged on 2 November 2026, and the `Tool` interface (#348) merged on 19 November 2026. Code that builds or copies `RegisteredTool` objects by hand, or that reads `tool.window`, has to change. Appendix E is that migration: use `tool.source !== undefined ? tool.source : tool.window` until Chrome 160 is stable on 5 January 2027, skip a `null` `source`, and copy fields explicitly instead of stringifying or spreading the tool. `waitForToolsUntil(promise)` (#373) merged on 24 November 2026. It does not change an existing call. On Chrome before 160.0.8185.0, call it with `document.modelContext.waitForToolsUntil?.()` (Chapter 5). What is still open, and not part of that migration, is `requestUserInput()` (#204) and an `openWorldHint` annotation (#355). The generic-calling explainer (#375, Appendix F) stopped being a proposal in December, when its direction became the draft text of Section D.7.[^appd-20][^appd-dec] Treat what `getTools()` returns as opaque, pass it back unchanged to whichever execution call the browser offers, and return objects from every tool.

## D.7 From the flat shape to the toolManager shape (December 2026)

December 2026 moved the API again, and this time the browser and the draft parted company. Chrome 159 shipped the flat `outputSchema` on 8 December and Chrome 160 carries `Tool` objects and `waitForToolsUntil()` on `document.modelContext`. The draft moved registration to `window.toolManager` on 14 December, regrouped the agent-facing fields under `naturalLanguageProperties`, made that dictionary optional as a whole on 16 December, and replaced `executeTool()` with `tool.execute()` on 18 December.[^appd-dec] No Chrome build shipping `window.toolManager` was verified for this edition. The reported plan is to ship WebMCP based on the new API before Chrome 166 and extend the old API’s origin trial to 166, with no Intent to Ship found in the December check (Chapter 15). Code that registers flat only will keep working in the trial and will register nothing the browser agent can see in the new shape. Code that registers regrouped only will do nothing in today’s Chrome. Ship both, behind one helper.

**Table D.4 — Flat shape to toolManager shape**

| Surface | Flat shape (Chrome trial) | toolManager shape (December draft) |
|---|---|---|
| Registration | `document.modelContext.registerTool(tool, options)` | `window.toolManager.registerTool(tool, options)` |
| Tool fields | `name`, `title`, `description`, `inputSchema`, `outputSchema`, `annotations` and `execute` side by side | `name` and `execute` at the top level. `title`, `description`, `inputSchema`, `outputSchema` and `annotations` inside `naturalLanguageProperties` |
| Required fields | `name`, `description` and `execute`. Both schemas optional | Inside `naturalLanguageProperties`, `description`, `inputSchema` and `outputSchema` are required. `title` and `annotations` stay optional |
| Omitting the agent-facing fields | Not possible. A flat tool is agent-visible | Omitting `naturalLanguageProperties` registers a generic tool. Other documents can call it. The browser agent never sees it |
| Discovery | `document.modelContext.getTools()`, `ontoolchange` | Unchanged, still `document.modelContext` |
| Execution | `document.modelContext.executeTool(tool, input, { signal })` | `tool.execute(input, { signal })`, currently returning `Promise<DOMString>` in the draft |
| Readiness and activation events | `waitForToolsUntil()`, `ontoolactivated` and `ontoolcancel` on `document.modelContext` (Chrome 160) | The same three on `window.toolManager`. `ontoolchange` stays on `document.modelContext` |
| Options | `{ signal, exposedTo }` | `{ signal, exposedTo }`, with `exposedTo` defaulting to an empty list since 4 December 2026 |

Listing D.6 is the helper Chapters 9 and 10 use. Keep your tool definitions flat, with a real `outputSchema` on every agent-visible tool (Chapter 11), and let the helper regroup. It refuses to register an agent-visible tool without a description or either schema, rather than inventing a meaningless schema for you. It always sends `naturalLanguageProperties`, so it never registers a generic tool by accident. If you want generic tools, register them deliberately and read Chapter 12 first.

**Listing D.6** `appendices/d-migration/after/register-agent-tool.js` — one helper for both registration shapes

```js
// Register a flat tool definition in whichever shape the browser offers.
// Feature-detect the home. Never sniff a browser version.
export function registerAgentTool(tool, options = {}) {
  const {
    name, title, description, inputSchema, outputSchema, annotations, execute,
  } = tool;
  if (typeof window.toolManager?.registerTool === 'function') {
    if (!description || !inputSchema || !outputSchema) {
      throw new TypeError(
        `Tool "${name}" needs description, inputSchema and outputSchema ` +
        'to be exposed to the browser agent.',
      );
    }
    return window.toolManager.registerTool(
      {
        name,
        naturalLanguageProperties: {
          title, description, inputSchema, outputSchema, annotations,
        },
        execute,
      },
      options,
    );
  }
  return document.modelContext.registerTool(tool, options);
}
```

Three call sites change around the helper. Execution feature-detects the method on the object `getTools()` returned, `typeof tool.execute === 'function' ? tool.execute(input, { signal }) : document.modelContext.executeTool(tool, input, { signal })`, and treats a fresh `Tool` object as the only handle worth keeping (Chapter 14). Readiness and activation listeners attach to whichever home exists, `window.toolManager ?? document.modelContext`, with `waitForToolsUntil?.()` for older builds. Detection logs both homes, so a page that registered nothing says which shape was missing. Declarative tools have no migration yet. Their event target under `ToolManager` is undefined in the draft, so keep the imperative twin (Chapter 8).

Listing D.6 was written for this edition and syntax-checked in this appendix's suite on 23 December 2026, which passed. Nothing imports the file yet. It is the printed helper readers copy. The same helper policy, in Listing 5.3, was exercised that day against a `toolManager` mock, regrouping, throw policy, generic tools and `tool.execute()` included (Chapter 14). No build offering `window.toolManager` was verified to run it against. The flat branch is the registration call the rest of the book tested in Chromium 156.

## D.8 Checklist

1. Replace `navigator.modelContext` with `document.modelContext`, and the feature test with `'modelContext' in document`. Then feature-detect `window.toolManager` as well (Listing D.6).
2. Turn each `provideContext({ tools })` into one `registerTool(tool, { signal })` per tool, sharing one `AbortController` per view or component.
3. Replace `clearContext()` and `unregisterTool(name)` with `abort()`.
4. `await` every `registerTool()` and handle rejections (`InvalidStateError`, `NotAllowedError`, `SecurityError`, see Appendix A, Table A.7).
5. Change `execute(input, client)` to `execute(input, { signal })`, and pass the signal to anything long-running.
6. Remove `requestUserInteraction()`. Confirm in your own UI instead and mark the tool `consequentialHint: true`.
7. Return objects, not strings or `undefined`. The spec and Chrome still disagree on both (Section D.6).
8. Pass objects, not JSON strings, to execution, through `tool.execute()` where it exists and `executeTool()` where it does not.
9. Register each view’s tools all or nothing (Listing D.4).
10. Give every agent-visible tool a real `outputSchema`, and never omit `naturalLanguageProperties` by accident. Omission registers a generic tool the browser agent cannot see.
11. Read `Tool` objects field by field, keep a fresh one from `getTools()`, and expect absent schemas and annotations to be `null`.
12. Re-test in Chrome with `chrome://flags/#enable-webmcp-testing` enabled, and again on every new stable version.[^appd-15]

## D.9 Summary

- Two changes break early-2026 code: `provideContext()` and `clearContext()` were removed on 5 March 2026, and `navigator.modelContext` moved to `document.modelContext` on 27 May 2026.
- In Chromium 156 old code fails quietly: `navigator.modelContext` doesn’t exist, guarded code registers nothing, and unguarded code throws.
- Register one tool per call and unregister by aborting the signal you passed. A small tool-set helper (Listing D.4) keeps the view-switching convenience of `provideContext()` without its risk, and now rolls back a failed set.
- The execute callback’s second argument is `{ signal }`. `requestUserInteraction()` is gone until a new design lands, so confirmation belongs in your page.
- Code written for the book’s first edition matched the 27 October 2026 IDL. Since then, `outputSchema` (#254) and the `Tool` interface (#348) have merged. Read `getTools()` with Appendix E, keep those objects opaque, and pass them back to execution unchanged.
- December 2026 split the shapes. Chrome runs the flat trial API, the draft registers regrouped on `window.toolManager` and executes through `tool.execute()`. Register through one dual-shape helper (Listing D.6), with a real `outputSchema` on every agent-visible tool.

[^appd-1]: webmachinelearning/webmcp README, section “Future Exploration: Declarative API”, as changed on 8 October 2026 (its last change as of 2 November 2026) (retrieved November 2026). <https://github.com/webmachinelearning/webmcp#future-exploration-declarative-api>
[^appd-2]: webmachinelearning/webmcp commit history (`git log` of `main` and `index.bs`), read 14 October 2026 (head 1636b33) and again on 15 October 2026 (head 3279798, 15 October 2026). Every date in Table D.1 was re-checked against the commits that day. Merge times for pull requests #132, #184 and #205 were read from the GitHub API the same day. <https://github.com/webmachinelearning/webmcp/commits/main/index.bs>
[^appd-3]: webmachinelearning/webmcp pull request #132, “Remove `provideContext()` and `clearContext()`”, by Dominic Farolino, merged 5 March 2026 at 19:47 UTC (commit fe84c67). Its description says it closes issue #101, “`navigator.modelContext.provideContext` allows overwriting of previously registered tools in the same environment” (opened by François Beaufort, 20 February 2026), and follows the proposal made there, with tool unregistration to be designed in issue #130. Read 15 October 2026. Issue: <https://github.com/webmachinelearning/webmcp/issues/101>. Pull request: <https://github.com/webmachinelearning/webmcp/pull/132>
[^appd-4]: webmachinelearning/webmcp commit 6708e33, “`registerTool()` takes an optional `AbortSignal` (#147)”, 26 March 2026: adds `ModelContextRegisterToolOptions.signal` and removes `unregisterTool(DOMString name)` from the IDL. Read 14 October 2026. <https://github.com/webmachinelearning/webmcp/commit/6708e3399871458c07ed4cddc04057dec2549955>
[^appd-5]: webmachinelearning/webmcp commit 986f461, “Scope `ModelContext` to `Document`, and handle detached documents (#177)”, committed 18 May 2026 at 22:19 −04:00 (19 May UTC). Read 14 October 2026. <https://github.com/webmachinelearning/webmcp/commit/986f4611d6696843c4ba86c96b7623a5cf2e5413>
[^appd-6]: webmachinelearning/webmcp pull request #184, “Move the `modelContext` getter to `Document`”, by Dominic Farolino, merged 27 May 2026 at 15:04 UTC (commit c7b5c70). It closes issue #173 and replaces `partial interface Navigator` with `partial interface Document`. Read 15 October 2026. <https://github.com/webmachinelearning/webmcp/pull/184>
[^appd-7]: webmachinelearning/webmcp commit ec37ec4, “Make `registerTool()` return a promise (#200)”, 8 June 2026: `undefined registerTool(…)` becomes `Promise<undefined> registerTool(…)`. Read 14 October 2026. <https://github.com/webmachinelearning/webmcp/commit/ec37ec4878e08a166f1460ac40b1ca4ab8096d14>
[^appd-8]: webmachinelearning/webmcp pull request #205, “Remove `ModelContextClient` for now”, merged 11 June 2026 (commit 067a1c9): the callback changes from `(object input, ModelContextClient client)` to `(object input)`. Quoted from its description, read 15 October 2026. <https://github.com/webmachinelearning/webmcp/pull/205>
[^appd-9]: webmachinelearning/webmcp commit 83e893a, “Spec `AbortSignal` integration with tool execution (#247)”, 19 August 2026: introduces `ToolExecuteCallbackOptions` with `signal`. Read 14 October 2026. <https://github.com/webmachinelearning/webmcp/commit/83e893ac3eaa8d72610062933c33a79494bf4fb5>
[^appd-10]: webmachinelearning/webmcp commit 14ae813, “Remove declarative API from the spec for now (#338)”, by François Beaufort, committed 8 October 2026. Read 14 October 2026. <https://github.com/webmachinelearning/webmcp/commit/14ae813cc4e9fe0d39313f4b1ee5b231746731ad>
[^appd-11]: webmachinelearning/webmcp commit b206dae, “Replace UnknownError with specific DOMException types. (#339)”, by Mark Foltz, committed 8 October 2026. Read 14 October 2026. <https://github.com/webmachinelearning/webmcp/commit/b206dae8bad34ea8e6ff7213b417b50b14a37e9a>
[^appd-12]: webmachinelearning/webmcp `docs/proposal.md` as of commit adbc2c5, “Fix provideContext API example”, 17 November 2025: the `window.navigator.modelContext.provideContext({ tools: [...] })` example, `execute({ text }, agent)`, and `registerTool` / `unregisterTool("add-todo")`. Read 14 October 2026. <https://github.com/webmachinelearning/webmcp/blob/adbc2c5374ec898d54bc312a871f9de62e582671/docs/proposal.md>
[^appd-13]: WebMCP specification, Draft Community Group Report, 27 October 2026, §4.1 Extensions to Document, §4.2 ModelContext interface and the IDL index, compared with the IDL index of the 15 October 2026 draft: identical (retrieved November 2026). <https://webmachinelearning.github.io/webmcp/#idl-index>
[^appd-14]: Chrome for Developers, “Imperative API” (published 18 May 2026, last updated 16 October 2026): “JSON stringified input arguments are deprecated from Chrome 155.” (retrieved November 2026). <https://developer.chrome.com/docs/ai/webmcp/imperative-api>
[^appd-15]: Chrome for Developers, “WebMCP” overview (published 18 May 2026, last updated 7 October 2026), section “Local WebMCP” (retrieved November 2026). <https://developer.chrome.com/docs/ai/webmcp>
[^appd-16]: webmachinelearning/webmcp issue #361, about how `executeTool()` serializes strings and `undefined` in the spec and in Chrome, opened 23 October 2026, with François Beaufort’s reply of 26 October 2026 (“The WPT assertions are wrong, and so is Chrome.”). Open on 2 November 2026. <https://github.com/webmachinelearning/webmcp/issues/361>
[^appd-17]: webmachinelearning/webmcp pull request #204, “Replace requestUserInteraction with requestUserInput”, by Brandon Walderman, opened 9 June 2026, last updated 29 October 2026, open on 2 November 2026. <https://github.com/webmachinelearning/webmcp/pull/204>
[^appd-18]: Chrome for Developers, “Imperative API” (last updated 16 October 2026), the React section (`use-webmcp-tool`, `useWebMCP` hook) and the new Vue section (`@vueuse/core`, `useWebMCP` composable) (retrieved November 2026). <https://developer.chrome.com/docs/ai/webmcp/imperative-api>
[^appd-19]: webmachinelearning/webmcp pull request #326, “Document cross-origin tool exposure and two-sided opt-in in Section 6.”, merged 27 October 2026. The new section is at <https://webmachinelearning.github.io/webmcp/#interaction-with-same-origin-policy>. Pull request: <https://github.com/webmachinelearning/webmcp/pull/326>
[^appd-20]: webmachinelearning/webmcp pull request #254, merged 2 November 2026, and pull request #348, merged 19 November 2026. Pull requests #204 and #355 were open on 2 November 2026. Pull request #375 was open on 23 November 2026. <https://github.com/webmachinelearning/webmcp/pulls>
[^appd-21]: Chromium Dash, release schedule: Chrome 156 stable since 20 October 2026, Chrome 157 stable date 3 November 2026 (retrieved November 2026). Origin trial milestones from Chrome Platform Status, feature 5117755740913664 (trial extended to Chrome 162). <https://chromiumdash.appspot.com/schedule>
[^appd-22]: Chrome for Developers, “WebMCP best practices” (published 18 May 2026, last updated 30 October 2026), section “Enforce architectural constraints”: register tools all at once, establish explicit commit points (retrieved November 2026). <https://developer.chrome.com/docs/ai/webmcp/best-practices>
[^appd-dec]: December 2026 re-check, accessed 23 December 2026. Specification text through pull request #429 (22 December 2026): registration on `window.toolManager` with `naturalLanguageProperties` (pull request #416, 14 December), that dictionary optional as a whole with generic tools not exposed to the browser agent (pull request #417, 16 December), `tool.execute()` replacing `document.modelContext.executeTool()` (pull request #420, 18 December), and `exposedTo` defaulting to an empty list (pull request #404, 4 December). Chrome 159 stable on 8 December 2026 with flat `outputSchema`, Chrome 160 in early stable with `Tool` objects and `waitForToolsUntil()` on `document.modelContext`, full stable scheduled for 5 January 2027. The reported plan to ship based on the new API before Chrome 166, the reported trial extension to 166, and the absence of an Intent to Ship are recorded with their hedges in Chapter 15. No Chrome build shipping `window.toolManager` was verified in that check. Listing D.6 was syntax-checked in this appendix's suite on 23 December 2026, and the helper policy it prints was exercised against a `toolManager` mock that day. <https://webmachinelearning.github.io/webmcp/> <https://developer.chrome.com/docs/ai/webmcp/updates>
