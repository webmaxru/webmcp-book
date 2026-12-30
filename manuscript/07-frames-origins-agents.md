# Chapter 7: Frames, Origins and Page-Embedded Agents

> *“I wonder if it would be better to reposition this idea as a general way to call functions in other environments.”*
>
> — Jake Archibald, webmachinelearning/webmcp issue #236[^ch07-1]

## A page is more than one document

Chapters 4 to 6 treated a WebMCP site as one page: Fjord Table registers its tools on `window.toolManager`, and an agent in the browser finds and calls them. That is the common case, but how many real pages are really one document? A SaaS dashboard embeds a payment form from its processor, a chat bubble from a support vendor, a map, a video player and a couple of analytics frames. Every `<iframe>` holds a document of its own, often from a different origin, and every document registers its own tools.[^ch07-2][^ch07-dec]

This chapter is about what happens to tools in that tree of documents. It answers three questions:

- **Who may register tools?** The `tool-composition` Permissions Policy decides which frames get to use the API at all (the trial API calls the feature `tools`).
- **Who may see and call them?** `exposedToOrigins` on the provider’s side and `fromOrigins` on the consumer’s side decide whether tools cross an origin boundary.
- **Who is the agent?** Besides the browser’s own agent, the specification has room for agents written in JavaScript that live in the page (`ToolSource` for discovery, `tool.execute()` to call), and in practice there are also agents that live in browser extensions. There is a fourth party to keep in mind: another document calling a generic tool that no browser agent can see.

The running example is the book’s third project, the **Helpdesk Widget**. Supportly, a fictional support-software vendor, serves an embeddable help widget from `https://widget.supportly.example`. Ledgerly, a fictional invoicing dashboard at `https://app.ledgerly.example`, embeds it. The widget registers three tools: `search_articles` and `get_ticket_status`, which only read, and `create_ticket`, which opens a ticket with Supportly’s staff. Ledgerly has an assistant of its own, a small in-page agent that should be able to use Supportly’s tools as well as Ledgerly’s. Nobody else on the page should.

This chapter follows the specified API: the Draft Community Group Report dated 24 December, repository text through pull request #445 of 29 December, checked on 30 December.[^ch07-3][^ch07-dec] The cross-origin model is three opt-ins. What the specified API renamed is worth stating once: the policy feature is `tool-composition`, the provider option is `exposedToOrigins` (default `[]`), discovery is `ToolSource`, and a tool without `naturalLanguageProperties` is generic, discoverable and executable by other documents through the same gates, invisible to the browser agent. The trial API in Chrome and Edge today calls the policy `tools` and the option `exposedTo`, and discovers with `getTools()`; the helper and the listings name the transition where it matters.

Every behaviour marked “tested” was observed in Chromium 156.0.8078.4 with the `WebMCPTesting` feature switched on, the trial API, with Ledgerly and Supportly served from two different local origins. The tests live in the book’s demos repository, in `chapters/07-frames-origins-agents/`, and all 30 of them passed on 15 October 2026 and again on 2 November 2026.[^ch07-4] Those results are dated history of the trial API. Where they differ from the specified API, I say so.

![Figure 7.1 — Ledgerly’s frame tree. The top-level document and Supportly’s widget frame each register their own tools. Three independent opt-ins stand between the widget’s tools and Ledgerly’s agent.](images/figure-7-1.png)

Figure 7.1 shows the shape of the whole chapter. A cross-origin tool reaches an agent only if three different parties have each said yes: the embedder, the tool provider and the tool consumer. If any of them stays silent, the answer is no.

## Two kinds of agent, two ways to see tools

The gates depend on which kind of agent is looking.

The specification describes a **browser agent**: the assistant built into the browser, which “does not run JavaScript on the page.” It gets its view of the page by performing an *observation*, an implementation-defined snapshot that includes, at minimum, a tool map. The observation walks every document in the tab’s frame tree and records, for each document, an *observed tool collection* with that document’s origin and its tools. A note in the draft adds that user agents “are expected to include the origin field to avoid confusion that could be exploited by an attacker.”[^ch07-5] The browser agent sees the model-facing tools of every frame, labelled by origin. That means tools registered with `naturalLanguageProperties`. A generic tool without that dictionary is not exposed to the browser agent, however the gates are set. The `exposedToOrigins` and `fromOrigins` options don’t apply to the browser agent, because it isn’t a document. Only the Permissions Policy decides which frames can register tools in the first place.

The second kind is an **in-page agent**: an agent written in JavaScript that runs inside a document, “and possibly living in iframes,” in the draft’s words.[^ch07-2] It constructs a `ToolSource` for a window to discover tools, then calls one with `tool.execute()`. In the trial API it uses `document.modelContext.getTools()` and `executeTool()` instead. Discovery is also how it meets generic tools, which arrive with an empty description and `null` schemas. An in-page agent is just script in some origin, so the same-origin policy applies to it like to any other script, and that is what the two-sided opt-in is for. The same gates govern a document calling a generic tool for its own purposes, with no model involved.

A third kind, the extension agent, sits between the two. It runs JavaScript, but with the privileges of a browser extension. It gets its own section later in this chapter.

## Gate 1: the `tool-composition` Permissions Policy

### The default is `'self'`

Access to the whole API is gated behind a policy-controlled feature called `tool-composition`, with a default allowlist of `'self'` (pull request #433, 23 December).[^ch07-6][^ch07-dec] The trial API in Chrome and Edge calls the same feature `tools`, which is the name Chrome’s documentation uses and the name an `allow` attribute and a `Permissions-Policy` header need during the transition. The listings in this chapter therefore still say `tools`; read it as the trial spelling of `tool-composition`. Every method checks the policy first. `registerTool()`, discovery and execution each begin by asking whether the calling document is allowed to use the feature and, if not, fail with a `NotAllowedError` `DOMException`.[^ch07-7] `window.toolManager.waitForToolsUntil()` makes the same check and throws `NotAllowedError` instead of rejecting a promise (Chapter 5). Discovery also skips any document in the tree that isn’t allowed to use the feature.[^ch07-8]

With the default allowlist, that means:

- the top-level document can use WebMCP,
- same-origin iframes can use it, with no markup needed,
- cross-origin iframes can’t, unless the embedder delegates the feature to them.

Chrome’s Imperative API guide puts it the same way, in trial terms: “Tool registration is disabled by default in cross-origin iframes. A page must delegate access using the `tools` Permissions Policy.”[^ch07-9]

### Delegating to one frame with `allow="tools"`

Ledgerly delegates the feature to Supportly’s frame with the iframe’s `allow` attribute. Listing 7.1 is Ledgerly’s whole page.

**Listing 7.1** `ledgerly/index.html` — Ledgerly embeds Supportly’s widget and delegates `tools` to it

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Ledgerly · Invoices</title>
  <link rel="stylesheet" href="ledgerly.css">
</head>
<body>
  <header><strong>Ledgerly</strong> · Invoices</header>
  <main id="dashboard">…</main>

  <aside id="assistant" aria-label="Ledgerly Assistant">
    <form id="ask"><input name="goal" placeholder="Ask the assistant"><button>Ask</button></form>
    <ol id="transcript"></ol>
  </aside>

  <!-- Supportly's help widget, from a third-party origin. -->
  <iframe id="supportly"
          title="Supportly help"
          src="https://widget.supportly.example/embed.html?customer=ledgerly"
          allow="tools"></iframe>

  <script type="module" src="agent/assistant.js"></script>
</body>
</html>
```

In an `allow` attribute, a feature name with no allowlist uses the default value `src`: the feature is allowed in this iframe “as long as the document loaded into it comes from the same origin as the URL in its `src` attribute.”[^ch07-10] So `allow="tools"` here, the trial spelling, means “Supportly’s documents in this frame may use WebMCP.” If the widget navigates somewhere else, the delegation doesn’t follow it.

### Setting the policy for the whole page

The `allow` attribute delegates, but it doesn’t restrict. Any other iframe on the page with `allow="tools"` would get the same power, and a marketing team’s tag manager can add iframes. The `Permissions-Policy` response header sets the ceiling for the document and everything inside it. Listing 7.2 is the header Ledgerly sends with its HTML.

**Listing 7.2** `ledgerly/permissions-policy.txt` — Ledgerly’s response header

```http
Permissions-Policy: tools=(self "https://widget.supportly.example")
```

The header’s allowlist takes quoted origins, `self` and `*`. An empty list, `()`, disables the feature in the top-level document and in every nested frame.[^ch07-10] With Listing 7.2 in place, only Ledgerly itself and Supportly’s origin can ever be granted the feature, whatever iframes appear later. The iframe still needs its own `allow="tools"`: the header says who *may* be granted the feature, and the attribute grants it to a particular frame.

For pages that shouldn’t expose tools at all, the specification lists the empty allowlist as a mitigation of its own. An empty-allowlist header (`Permissions-Policy: tools=()` in trial spelling) makes the feature “unavailable to the document and its descendants,” it applies “to every descendant frame, including both same-origin and cross-origin ones,” and the user agent “enforces this before script runs on the page, protecting against malicious scripts or dependencies from using WebMCP APIs.”[^ch07-11] Ledgerly’s settings pages, where nobody needs an agent, are good candidates.

Table 7.1 shows what Supportly’s widget experienced under each configuration in the tests.

**Table 7.1 — Can Supportly’s cross-origin iframe register tools? (tested, Chromium 156)**

| Ledgerly’s header | `allow` on the iframe | Result inside the widget |
|---|---|---|
| none | none | `registerTool()` rejects with `NotAllowedError` |
| none | `allow="tools"` | Registers |
| `tools=(self "https://widget.supportly.example")` (Listing 7.2) | `allow="tools"` | Registers |
| `tools=(self)` | `allow="tools"` | `NotAllowedError`: the header wins over the attribute |
| `tools=()` | `allow="tools"` | `NotAllowedError` in the widget, and Ledgerly’s own discovery rejects with `NotAllowedError` too |

The error message Chromium gives is `Access to the feature "tools" is disallowed by permissions policy.` A same-origin iframe with no `allow` attribute registered its tools without complaint, as the `'self'` default predicts.

### Feature detection doesn’t see the policy

One result in those tests deserves its own paragraph. In every blocked case, `'modelContext' in document` was still `true` inside the widget (*tested*, Chromium 156, trial API). The same caution applies to `'toolManager' in window` in the specified API: the attribute exists in a secure context where the browser supports WebMCP, policy or no policy.[^ch07-2] The policy is checked when you call a method, not when you look for the attribute. Chapter 5 recommended detecting the API, then awaiting registration and catching errors. In an embeddable widget that advice stops being optional. A widget is embedded by customers you don’t control, and some of them will forget `allow="tools"`. Listing 7.3 returns `'blocked'` in that case instead of throwing, so the widget still works as an ordinary help widget for humans.

> **Still in flux:** Today one feature covers both providing tools and consuming them. On 23 September 2026 issue #317 described a host that composes several cross-origin apps and one agent in iframes, and wants the apps to provide tools without using each other’s. It asked whether the policy should be split into two independently delegatable features, “conceptually” `allow="tools-provide"` and `allow="tools-consume"`.[^ch07-12] The same question came back after the Community Group’s face-to-face meeting at TPAC in late October: in issue #236, Mozilla’s Benjamin VanderSloot suggested that the policy should decide whether a frame’s tools may be rolled up into the embedder’s tool list, not whether the frame may register a tool at all, and Google’s Johann Hofmann concluded “I think we need to add a second permissions policy.”[^ch07-1] Both issues were still open on 2 November 2026. If a split lands, Listing 7.1’s single `allow="tools"` may need to become something more specific.

## Gates 2 and 3: `exposedToOrigins` and `fromOrigins`

Getting past the Permissions Policy only means the widget can register tools. By default nobody outside Supportly’s origin can see them. Chrome’s security guide says it directly: “By default, other websites or cross-origin iframes can’t observe or interact with your tools.”[^ch07-13] Crossing that line takes one opt-in from each side.

### The provider’s side: `exposedToOrigins`

The tool dictionary carries `exposedToOrigins`: an array of origins that control which documents this tool is exposed to, in the current document’s tree. It defaults to `[]`, and an empty list exposes the tool to same-origin documents only. Its sibling `composedUnderAncestorOrigins` covers composition under ancestor frames. In the trial API the same list is the `exposedTo` member of the second argument to `registerTool()`; Listing 5.3’s helper converts, and Listing 7.3 passes it as `exposedToOrigins` in the helper options.[^ch07-14][^ch07-dec] Listing 7.3 is the widget’s registration code. Each Supportly tool declares a real `outputSchema`, as the specified API requires.

**Listing 7.3** `supportly/widget-tools.js` — Supportly registers three tools for the embedding page’s agent

```js
// Supportly help widget: tools for the embedding page's agent.
// Runs inside https://widget.supportly.example/embed.html.
import { helpdesk } from './helpdesk-api.js';
import { confirmTicket } from './widget-ui.js';

// Which origins each customer has registered with Supportly.
const CUSTOMER_ORIGINS = {
  ledgerly: ['https://app.ledgerly.example'],
};

// Transition registration, as in Listing 5.3: write the specified tool,
// register it on window.toolManager where present, adapt it to the
// trial API in Chrome and Edge otherwise.
async function registerAgentTool(tool, options = {}) {
  const { signal, exposedToOrigins = [] } = options;
  if (window.toolManager?.registerTool) {
    return window.toolManager.registerTool({
      ...tool, exposedToOrigins, ...(signal ? { signal } : {}),
    });
  }
  const nl = tool.naturalLanguageProperties;
  if (!nl) throw new TypeError(`Tool "${tool.name}" is generic and has no trial equivalent`);
  const { title, description, inputSchema, outputSchema, annotations } = nl;
  return document.modelContext.registerTool({
    name: tool.name,
    ...(title ? { title } : {}),
    description, inputSchema, outputSchema,
    ...(annotations ? { annotations: trialAnnotations(annotations) } : {}),
    execute: tool.execute,
  }, { signal, exposedTo: exposedToOrigins });
}

function trialAnnotations(annotations) {
  return {
    readOnlyHint: annotations.effectHint === 'none',
    consequentialHint: annotations.effectHint === 'consequential',
    untrustedContentHint: annotations.outputTrustHint === 'untrusted',
    ...(annotations.audienceHint === 'developer' ? { debugging: true } : {}),
  };
}

export async function registerWidgetTools(signal) {
  if (!('toolManager' in window) && !('modelContext' in document)) {
    return 'unsupported';
  }

  const customer = new URLSearchParams(location.search).get('customer');
  const exposedToOrigins = CUSTOMER_ORIGINS[customer] ?? [];   // ①

  try {
    await registerAgentTool({
      name: 'search_articles',
      naturalLanguageProperties: {
      title: 'Search help articles',
      description:
        'Search the Supportly help centre for articles that answer a ' +
        'question about the product. Returns titles, links and a short excerpt.',
      inputSchema: {
        type: 'object',
        properties: { query: { type: 'string', maxLength: 200 } },
        required: ['query'],
      },
      outputSchema: {
        type: 'object',
        properties: {
          status: { enum: ['error'] },
          code: { type: 'string' }, message: { type: 'string' },
          articles: { type: 'array', items: { type: 'object' } },
        },
      },
      annotations: { effectHint: 'none' },
      },
      async execute({ query }) {
        if (typeof query !== 'string' || !query.trim()) {
          return { status: 'error', code: 'INVALID_INPUT',
                   message: 'Provide "query" as a non-empty string.' };
        }
        return { articles: await helpdesk.search(query.slice(0, 200)) };
      },
    }, { signal, exposedToOrigins });                                   // ②

    await registerAgentTool({
      name: 'create_ticket',
      naturalLanguageProperties: {
      title: 'Open a support ticket',
      description:
        'Open a support ticket with the Supportly team on the user\'s behalf. ' +
        'The user reviews and sends it in the help widget. Returns the ticket ID.',
      inputSchema: {
        type: 'object',
        properties: {
          subject: { type: 'string', maxLength: 120 },
          body: { type: 'string', maxLength: 4000 },
          priority: { type: 'string', enum: ['low', 'normal', 'high'] },
        },
        required: ['subject', 'body', 'priority'],
      },
      outputSchema: {
        type: 'object',
        properties: {
          status: { enum: ['error', 'cancelled_by_user', 'created'] },
          code: { type: 'string' }, message: { type: 'string' },
          ticketId: { type: 'string' },
        },
        required: ['status'],
      },
      annotations: { effectHint: 'consequential' },
      },
      async execute({ subject, body, priority }, { signal }) {
        if (!subject?.trim() || !body?.trim()) {
          return { status: 'error', code: 'INVALID_INPUT',
                   message: 'Provide a non-empty "subject" and "body".' };
        }
        if (!['low', 'normal', 'high'].includes(priority)) {
          return { status: 'error', code: 'INVALID_INPUT',
                   message: '"priority" must be low, normal or high.' };
        }
        const draft = { subject: subject.slice(0, 120), body: body.slice(0, 4000), priority };
        const sent = await confirmTicket(draft, signal);          // ③
        if (!sent) {
          return { status: 'cancelled_by_user',
                   message: 'The user closed the ticket form without sending it.' };
        }
        const ticket = await helpdesk.createTicket(draft);
        return { status: 'created', ticketId: ticket.id };
      },
    }, { signal, exposedToOrigins });

    await registerAgentTool({
      name: 'get_ticket_status',
      naturalLanguageProperties: {
      title: 'Check a support ticket',
      description:
        'Get the status and latest reply of a Supportly ticket by its ID ' +
        '(for example SUP-1042).',
      inputSchema: {
        type: 'object',
        properties: { ticketId: { type: 'string', pattern: '^SUP-[0-9]+$' } },
        required: ['ticketId'],
      },
      outputSchema: {
        type: 'object',
        properties: {
          status: { enum: ['error'] },
          code: { type: 'string' }, message: { type: 'string' },
          ticketId: { type: 'string' }, ticketState: { type: 'string' },
          latestReply: { type: 'string' },
        },
      },
      annotations: { effectHint: 'none', outputTrustHint: 'untrusted' },  // ④
      },
      async execute({ ticketId }) {
        if (!/^SUP-[0-9]+$/.test(ticketId ?? '')) {
          return { status: 'error', code: 'INVALID_INPUT',
                   message: '"ticketId" looks like SUP-1042.' };
        }
        const ticket = await helpdesk.getTicket(ticketId);
        if (!ticket) {
          return { status: 'error', code: 'TICKET_NOT_FOUND',
                   message: `No ticket ${ticketId} on this account.` };
        }
        // The ticket's own state is ticketState, so status stays free for outcomes.
        return { ticketId, ticketState: ticket.status, latestReply: ticket.latestReply };
      },
    }, { signal, exposedToOrigins });

    return 'registered';
  } catch (err) {
    if (err.name === 'NotAllowedError') return 'blocked';         // ⑤
    throw err;
  }
}
```

The markers point at the parts that matter for this chapter.

① **Who gets the tools.** The widget doesn’t trust the page that embeds it to say who it is. It reads a customer ID from its own URL and looks up the origins that customer registered with Supportly. In a real product the table would come from Supportly’s server, keyed by the customer’s account. If someone embeds the widget with `?customer=ledgerly` on a site that isn’t Ledgerly, nothing leaks: `exposedToOrigins` names the origin that may *consume* the tools, and the browser checks it against the caller’s actual origin. An unknown customer gets an empty list, which is now also the IDL default, and exposes the tools to nobody outside Supportly. The tests cover that case: the widget still registers its tools, and Ledgerly’s agent sees none of them.

② **One option per registration.** Each registration gets the same `signal` and the same `exposedToOrigins`. Exposure is per tool, so a vendor could expose `search_articles` widely and keep `create_ticket` for a shorter list.

③ **The provider confirms.** `create_ticket` has consequences, so it carries `effectHint: 'consequential'` (Chapter 6) and asks the user in the widget’s own UI before anything is sent. Who should ask is a real design question once two companies are involved. My answer here is the tool’s owner: Supportly can’t know whether Ledgerly’s agent asked the user, but it can always ask in its own frame. The confirmation card is wired to the call’s `signal`, so if the agent cancels, the card disappears.

④ **Content Supportly doesn’t vouch for.** Ticket replies are typed by people, and a customer can type anything, including text written to steer an agent. `outputTrustHint: 'untrusted'` tells the consumer that this output shouldn’t be read as instructions (Chapters 6 and 12).

⑤ **The policy failure is a value.** As shown above, a missing `allow="tools"` surfaces as `NotAllowedError` from the first `registerTool()` call. The widget reports `'blocked'` and carries on as a widget for humans.

The draft is strict about the origins themselves. Each entry goes through the URL parser, and if parsing fails “or its origin is not potentially trustworthy,” registration rejects with a `SecurityError`.[^ch07-7] *Potentially trustworthy* means, roughly, HTTPS or a local origin such as `http://localhost`, which is why the tests can run on two local ports. In Chromium 156 both a plain-HTTP origin and a string that isn’t a URL at all were refused with `SecurityError: Only secure origins are allowed in the exposedTo list.` (trial wording) (tested). There is no wildcard either. In issue #317, one of the editors, Khushal Sagar, wrote on 26 October that he forgot why `*` was disallowed in the exposure list and that “the absence of it seems against the spirit of open web”, so this may yet change.[^ch07-12]

### The consumer’s side: `fromOrigins`

The second opt-in belongs to the agent. `new ToolSource(window, { fromOrigins })` takes the origins whose documents may be queried: documents whose origin appears in the list, or are same-origin with the caller, have their tools included. An empty list only includes same-origin documents. In the trial API the same option is `document.modelContext.getTools({ fromOrigins })`.[^ch07-15][^ch07-dec] Its entries are validated like those of `exposedToOrigins`, and an insecure origin is a `SecurityError`.

The rule fits in one sentence. For each document in the tree, a tool is included only if the document is allowed to use the feature, the document is same-origin with the caller *or* listed in `fromOrigins`, and the tool is exposed to the caller’s origin.[^ch07-8] That last check is a four-line algorithm: return true if the tool’s owner is same-origin with the caller, or if the caller’s origin is in the tool’s exposed origins, otherwise return false.[^ch07-16]

Chrome’s guide sums up the effect for developers, in trial terms: “Even if a tool is exposed to your origin, you must still explicitly request it from the hosting origin using the `fromOrigins` option.”[^ch07-9] Table 7.2 puts the three opt-ins side by side.

**Table 7.2 — The three opt-ins for a cross-origin tool**

| Gate | Who decides | Mechanism | Default | Failure |
|---|---|---|---|---|
| 1. Delegation | The embedder (Ledgerly) | `Permissions-Policy` header and `allow="tools"` on the iframe | `'self'`: top-level and same-origin frames only | `NotAllowedError` from any method |
| 2. Exposure | The tool provider (Supportly) | `exposedToOrigins` in the tool dictionary | Same-origin callers only | The tool is silently absent from the consumer’s list |
| 3. Request | The tool consumer (Ledgerly’s agent) | `new ToolSource(window, { fromOrigins })` | Same-origin documents only | The document’s tools are silently absent |

Two things about the table are easy to miss. First, gates 2 and 3 fail silently. A tool you didn’t expose, or an origin you didn’t ask for, simply isn’t in the list, and no error tells you why. When a cross-origin tool is missing, check all three gates in order. Second, gate 3 exists so that a page isn’t flooded with tools it never asked for. The next section explains why, in the specification’s own words.

Both directions work, by the way. Exposure is about origins, not about who embeds whom. In the tests, Ledgerly registered a tool exposed to Supportly’s origin, and the widget, asking with `fromOrigins: [Ledgerly’s origin]`, found and called it. A vendor widget could use that to ask the host for context (“which invoice is the user looking at?”) without a custom `postMessage` protocol. A tool Ledgerly registered without exposure stayed invisible to the widget.

Exposure also drives change notification. A `ToolSource` watching a window fires `change` when a tool it may see is registered or unregistered; in the trial API the equivalent `toolchange` event fires at the watching document’s `document.modelContext`.[^ch07-18][^ch07-dec] In the tests, Ledgerly’s `toolchange` listener fired when the widget registered its exposed tools. The event carries no details, so a listener re-reads the tool list to find out what changed. Listing 7.5 does exactly that.

### What the specification now says about it

In the first edition this was a “Still in flux” box: §6.3.4 of the 15 October draft, then titled “Violation of Same-Origin Boundaries”, had only a placeholder line where the text should be. On 27 October 2026 pull request #326 replaced it with a full section, “Interaction with the Same-Origin Policy”.[^ch07-17] It describes exactly the model of this chapter, and I recommend reading it in full. Three points from it are worth having in your head.

The reason for strictness. A registered tool’s `execute` callback “always runs within the registering Document’s execution context, with full access to that origin’s DOM, storage, and ambient credentials.” So letting a cross-origin document discover a tool, invoke it and receive its result “crosses a privilege boundary.” By default WebMCP enforces “strict same origin isolation”, and cross-origin documents can’t discover, observe `toolchange` events for, or execute a tool “unless three independent access-control gates are satisfied” — the embedder’s delegation, the provider’s exposure list and the consumer’s `fromOrigins`.[^ch07-19]

Why both sides have to agree. The section calls this “Why Two-Sided Opt-In Matters”: mutual consent “prevents both unauthorized cross-origin actuation and unsolicited tool-list pollution.” Without the provider’s opt-in, a malicious parent page could invoke internal tools inside an embedded third-party widget. Without the consumer’s opt-in, a compromised iframe “could unilaterally expose tools with deceptive names or prompt-injected descriptions” into the parent’s tool list.[^ch07-19] The section’s own code example is a parent at `https://app.example.com` requesting tools `fromOrigins` and a widget at `https://widget.example.org` exposing its tools to the parent — Ledgerly and Supportly under other names.

What stays risky. The section names two residual risks. Even after mutual opt-in, the two origins remain separate trust domains: providers must treat arguments as untrusted input, callers must treat cross-origin descriptions and results as untrusted data, and callers should inspect `origin` and `source` on each `Tool` to tell same-named tools apart. Listing 7.5 keys tools by origin and name.[^ch07-19] And an agent working across several origins may carry state from one into tool calls on another. The spec calls this “a general risk of agentic browsing across the web rather than a WebMCP-specific threat.”[^ch07-19] Chapter 12 picks up both.

## Discovery and execution: building an in-page agent

With the gates open, Ledgerly can build its assistant. Discovery is `ToolSource`: construct it for a window, read `tools`, listen for `change`. Execution is `tool.execute(input, { signal })`, resolving to the JSON value the tool returned. Listing 7.4 is the IDL. In the trial API in Chrome and Edge today, discovery is `document.modelContext.getTools({ fromOrigins })` with a `toolchange` event, and execution is `document.modelContext.executeTool(tool, input, { signal })`, resolving to a JSON string. Appendix E is the transition reference. `waitForToolsUntil()` is not in this listing. It tells a browser agent that registration is unfinished. It does not make discovery wait (Chapter 5).

**Listing 7.4** Discovery and execution, from the specification’s IDL (draft dated 24 December, repository text through pull request #445, abridged)

```webidl
[Exposed=Window, SecureContext]
interface ToolSource : EventTarget {
  constructor(WindowProxy window, optional ToolSourceOptions options = {});
  readonly attribute FrozenArray<Tool> tools;
  attribute EventHandler onchange;
};

dictionary ToolSourceOptions {
  sequence<USVString> fromOrigins = [];
  AbortSignal signal;
};

dictionary ToolExecuteOptions { AbortSignal signal; };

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

### What discovery returns

`ToolSource.tools` is a frozen list of `Tool` objects.[^ch07-21] Most members repeat what the tool’s owner registered: `name`, `title`, `description`, a deep copy of `inputSchema` and of `outputSchema`, and the annotations. A schema or an annotations object that was not provided is `null`, not `undefined`. A missing `title` is still `""`. A generic tool registered without `naturalLanguageProperties` is the extreme case of the same rule. Its `description` is `""`, both schemas are `null`, and its annotations are `null`. That is how a consumer tells a web-to-web tool from a model-facing one, and Listing 7.7 filters on it before anything reaches a model. Two members locate the tool:

- `source` is the `WindowProxy` of the document that registered the tool, or `null` if that document is no longer fully active. In Chromium 156 the member was `window`, and in the tests it was strictly equal to the iframe’s `contentWindow`. This edition has not re-tested that equality for `source` on Chrome 160. The specification’s getter returns that browsing context’s `WindowProxy`.
- `origin` is the serialized origin of that document. The draft explains that it matters for cross-origin tools, because the consumer cannot otherwise get the tool’s origin from `source`.[^ch07-21]

A `null` `source` means the registering document is gone; `??` would hide that null. Appendix E covers reading tools in the trial API, where older builds named the member `window`. Do not `JSON.stringify` a `Tool` or spread it. Both produce an empty result, and `structuredClone` throws a `DataCloneError`.[^ch07-32]

The list covers every document in the caller’s *top-level* frame tree: the method walks the inclusive descendants of the tab’s top-level document, not just the caller’s own descendants.[^ch07-8] That is why the widget, a child frame, could find Ledgerly’s tools above it. Documents in other tabs, popups and openers aren’t included. Issue #227, open since 21 July 2026, argues that discovery should cover the whole browsing context group, and it now has a concrete proposal attached (more on that at the end of the chapter).[^ch07-22] The list is sorted by tool name across all frames, which the tests confirmed: Ledgerly’s `find_invoice` came back between Supportly’s `create_ticket` and `get_ticket_status`. Don’t rely on list position to tell frames apart.

And that leads to a practical problem. Two frames can register tools with the same name. Supportly has `search_articles`, and a documentation widget from another vendor might have one too. Names are unique only within one document’s tool map. A consumer that hands tools to a language model needs names that are unique across the page, so Listing 7.5 keys each tool by vendor and name.

**Listing 7.5** `ledgerly/agent/discover.js` — Ledgerly’s agent discovers the tools it may use

```js
// Ledgerly's in-page agent: find the tools it is allowed to use.
// Specified API first: new ToolSource(window, { fromOrigins }).tools,
// with a 'change' event. Trial API in Chrome and Edge today:
// document.modelContext.getTools({ fromOrigins }), with 'toolchange'.
const SUPPORTLY = 'https://widget.supportly.example';

export async function discoverTools() {
  // Same-origin tools come back by default; Supportly's only if we ask
  // for its origin AND Supportly exposed them to us.
  const tools = typeof ToolSource === 'function'
    ? new ToolSource(window, { fromOrigins: [SUPPORTLY] }).tools
    : await document.modelContext.getTools({ fromOrigins: [SUPPORTLY] });

  // Key every tool by origin + name: two frames may both register "search".
  const catalog = new Map();
  for (const tool of tools) {
    const vendor = tool.origin === location.origin ? 'ledgerly' : 'supportly';
    catalog.set(`${vendor}__${tool.name}`, tool);
  }
  return catalog;
}

export function watchTools(onChange, signal) {
  let pending = null;
  const source = typeof ToolSource === 'function'
    ? new ToolSource(window, { fromOrigins: [SUPPORTLY], signal })
    : document.modelContext;
  source.addEventListener(
    typeof ToolSource === 'function' ? 'change' : 'toolchange', () => {
      // The event carries no details, and frames register tools one by one,
      // so coalesce bursts and re-read the whole list.
      clearTimeout(pending);
      pending = setTimeout(async () => onChange(await discoverTools()), 50);
    }, { signal });
}
```

`watchTools()` debounces `change`. In the trial tests the widget registered its three tools one after another, and Ledgerly received a separate `toolchange` event for each. Re-reading the list once after the burst is cheaper than three times.[^ch07-18]

### What execution does

`tool.execute(input, { signal })` runs a tool “on the document it was registered on” and resolves to the JSON value it returned (pull requests #420 and #426). In the trial API, `executeTool(tool, input, { signal })` resolves to a JSON string instead; Listing 5.3’s `executeAgentTool()` normalises both to a value, and Listing 7.6 uses it.[^ch07-20][^ch07-dec] Chapter 6 followed a call from the agent’s side, so here are only the cross-origin details.

**It is a method on the discovered object, not a dictionary you built.** Callers cannot fabricate a `Tool`. The browser looks the tool up by the internal id stored on that object, not by name. If the tool has been unregistered, the call rejects with `NotFoundError` even when a new tool has since been registered under the same name.[^ch07-23] In Chromium 156, when the trial value was still a dictionary, a shallow copy of a discovered tool executed normally (*tested*). That copy is not a `Tool` and has no `execute()` method.

**It doesn’t let you probe.** If the id is gone, or the tool is not exposed to the caller, the draft rejects with the same `NotFoundError`, so the caller cannot tell those two cases apart.[^ch07-23] The 27 October draft used that same error name to stop a caller from probing with a fabricated dictionary. Chromium 156 gave one answer for a made-up `name` and a forged `origin`, only under a different name: both rejected with `UnknownError` and the message “The operation failed for an unknown transient reason” (tested). The draft itself used `UnknownError` for these cases until 8 October 2026, when pull request #339 (commit b206dae) replaced it with `NotFoundError` and the other specific names, and Chromium 156 still implements the older text.[^ch07-30]

> **Note:** Issue #349, executing a tool whose document has an opaque origin, was still unresolved when checked: execution rejects that case with `NotSupportedError`.[^ch07-31] Listings 7.5 to 7.7 pass through the discovered `Tool` object itself.

**Only a name crosses back.** When a tool fails, the caller sees a `DOMException` whose name comes from a small table of platform failures. The draft says that passing only the error’s name, rather than “any internal JavaScript exception object or message thrown in targetDocument,” prevents “leaking provider implementation details or stack traces across origins.”[^ch07-23] The tests checked this from the attacker’s side: the widget registered a tool that threw `new Error('db password is hunter2')`, and Ledgerly’s agent got `UnknownError: Tool was executed but the invocation failed…` with no trace of the message. Recoverable failures still belong in the return value, as Listing 7.3 does with `{ status: 'error', code: 'INVALID_INPUT', message: '"priority" must be low, normal or high.' }`, using the result vocabulary Chapter 11 sets out.

**Cancellation crosses origins.** The caller’s `signal` is wired to the target. In the Chromium 156 tests, aborting Ledgerly’s controller rejected the call with an `AbortError` in Ledgerly and aborted the `signal` that Supportly’s `execute` callback received (*tested*, trial API). The signal wiring is the specified behaviour; the trial API’s `toolcancel` event is not in the specified API. The widget’s confirmation card disappeared, as Listing 7.3 intended. This matches the draft’s cancellation steps exactly.[^ch07-24] Chapter 6 covers cancellation in full, including why a cancelled tool may still finish its work.

Listing 7.6 wraps all of that into one function the agent loop can call.

**Listing 7.6** `ledgerly/agent/run-tool.js` — running a tool with a deadline, a stop button and honest errors

```js
// Run one tool for the in-page agent, with a deadline and a stop button.
export async function runTool(tool, input, { stop, timeoutMs = 15000 } = {}) {
  const signal = AbortSignal.any([stop, AbortSignal.timeout(timeoutMs)]);
  const hints = tool.annotations ?? {};
  try {
    // Specified: tool.execute() resolves to the JSON value. Outgoing
    // trial: executeTool() resolves to a JSON string. Normalise.
    const raw = typeof tool.execute === 'function'
      ? await tool.execute(input, { signal })
      : await document.modelContext.executeTool(tool, input, { signal });
    let value = raw;
    if (typeof raw === 'string') {
      try { value = JSON.parse(raw); } catch { /* plain string result */ }
    }
    return {
      ok: true,
      origin: tool.origin,
      // Content the tool owner itself doesn't vouch for: label it, never obey it.
      untrusted: hints.outputTrustHint === 'untrusted' || hints.untrustedContentHint === true,
      value,
    };
  } catch (err) {
    // Across origins you only ever get an exception name, never the message
    // or stack from the other document.
    const reason = signal.aborted
      ? (stop.aborted ? 'stopped by user' : 'timed out')
      : err.name;
    return {
      ok: false,
      origin: tool.origin,
      reason,
      // Never retry something with real-world effects on your own.
      retryable: hints.effectHint !== 'consequential' && !hints.consequentialHint && reason !== 'stopped by user',
    };
  }
}
```

`AbortSignal.any()` combines the user’s stop button with a timeout, so one signal covers both. When the call fails, the code checks the signal first: a timeout and a user’s stop both reject with an abort-type error, and the agent needs to know which one it was. Results flagged `outputTrustHint: 'untrusted'` are labelled, so the planner can treat them as data rather than instructions. The checks accept the trial API’s boolean hints too, because a discovered tool’s annotations carry whichever form the browser that registered it used. Tools flagged as consequential are never retried automatically. Why? If `create_ticket` timed out, the user may have clicked Send a moment too late, and a retry could open a second ticket.

Table 7.3 collects what the tests observed when cross-origin calls went wrong, next to what the draft specifies.

**Table 7.3 — Cross-origin call failures: the 27 October 2026 draft and Chromium 156 (tested)**

| Situation | Draft | Chromium 156 |
|---|---|---|
| The tool’s `execute` throws | `OperationError` (“tool rejected”) | `UnknownError`, generic message |
| Forged `name` or forged `origin` | `NotFoundError` | `UnknownError` (same message for both) |
| Caller aborts its signal | Rejects with the signal’s reason, target’s signal aborted | `AbortError`, target’s signal aborted, `toolcancel` fired (trial event) |
| Target iframe navigates away mid-call | `AbortError` (“target document unloaded”) | `UnknownError` |
| Target iframe removed mid-call | `AbortError` (“target document unloaded”) | `UnknownError` |
| Non-secure origin in `exposedToOrigins` / `fromOrigins` | `SecurityError` | `SecurityError` |
| Calling document blocked by policy | `NotAllowedError` | `NotAllowedError` |

Sources: the draft’s tool execution error table and method steps,[^ch07-25] and the Chromium results from this chapter’s tests, re-run on 2 November 2026. Every `UnknownError` in the Chromium column is a case the draft named `UnknownError` until 8 October 2026.[^ch07-30]

Chrome’s guide adds one more case for the trial API: `executeTool()` returns “null when a navigation is triggered.”[^ch07-9] Neither that nor the specified *target document unloaded* error gives the caller a value to act on. In this chapter’s test, where the *widget’s* tool navigated the widget’s own frame, the caller got `UnknownError` and not `null`. Treat both as “the call didn’t complete, check the page”, and design consequential tools so that a lost answer can be checked afterwards: `create_ticket` returns a ticket ID, and `get_ticket_status` can confirm it.

### The loop

An in-page agent is a loop: show the model the tools, let it choose, run the choice, feed the result back, repeat. Listing 7.7 is Ledgerly’s. The planner is deliberately abstract. It could be a server-side model, Chrome’s built-in Prompt API (whose tool-use mode the Chrome team’s example extension can use behind a flag[^ch07-26]), or, as in the demos repository, a rule-based stand-in that keeps the tests deterministic. Chapter 14 builds a real test agent.

**Listing 7.7** `ledgerly/agent/agent-loop.js` — a minimal in-page agent loop

```js
// A minimal in-page agent loop. The planner (a model) chooses; this code acts.
import { discoverTools } from './discover.js';
import { runTool } from './run-tool.js';

export function toFunctionDeclarations(catalog) {
  // Generic tools have no description and are not for the model.
  return [...catalog].filter(([, tool]) => tool.description).map(([alias, tool]) => ({
    name: alias,
    description: `${tool.description} (provided by ${tool.origin})`,
    parameters: tool.inputSchema ?? { type: 'object', properties: {} },
  }));
}

export async function runAgent(goal, planner, { stop, maxSteps = 6, onStep = () => {} }) {
  const history = [{ role: 'user', text: goal }];
  for (let step = 0; step < maxSteps && !stop.aborted; step++) {
    const catalog = await discoverTools();          // tools can change between steps
    const decision = await planner.next({ history, tools: toFunctionDeclarations(catalog) });

    if (decision.answer !== undefined) {
      history.push({ role: 'agent', text: decision.answer });
      onStep({ type: 'answer', text: decision.answer });
      return history;
    }

    const tool = catalog.get(decision.call);
    const result = tool
      ? await runTool(tool, decision.args ?? {}, { stop })
      : { ok: false, reason: `no tool called ${decision.call}`, retryable: false };
    history.push({ role: 'tool', name: decision.call, result });
    onStep({ type: 'tool', name: decision.call, result });
  }
  return history;
}
```

Four choices in Listing 7.7 are worth copying. Generic tools are filtered out before the model sees the catalog, because a tool with no description was never meant for it. The catalog is rebuilt on every step, because frames come and go and tools appear after navigations. The tool’s origin is appended to the description the model sees, so a tool called `delete_everything` from an unexpected origin at least *looks* unexpected. And the planner never touches execution itself: it returns a decision, and code that knows the rules about consequential tools and timeouts carries it out.

![Figure 7.2 — The Helpdesk Widget at runtime: Ledgerly’s in-page agent discovers tools in two origins, runs create_ticket in Supportly’s frame, and the user confirms inside the widget.](images/figure-7-2.png)

The demos repository runs exactly this flow. A test asks Ledgerly’s agent to “open a ticket: CSV export is missing the VAT column,” waits for the confirmation card to appear inside Supportly’s frame, clicks Send there, and checks that the agent got back `{ status: 'created' }` with a ticket ID such as `SUP-1043`.

## Extensions as agents

The specification names two consumers, the browser agent and in-page agents. The explainer names a third. Its opening says that tools “can be invoked by AI agents, including those built into the browser, hosted in iframes, or running in extensions.”[^ch07-27] The extension is the shape many early WebMCP agents have taken, including the Chrome team’s own example: an agent in a side panel that “reads `document.modelContext.getTools()` and listens for `ontoolchange`, in the top page and in same-origin and cross-origin iframes.”[^ch07-26]

### Content scripts can already use the API

There is no extension-specific WebMCP API yet. An extension uses the page API through a content script, and Chrome’s security guide says so in a note: “Chrome Extensions can query and execute WebMCP tools using content scripts.”[^ch07-13] Content scripts “live in an isolated world,” a private JavaScript environment that shares the page’s DOM but not its globals, and a manifest can inject them into every frame with `"all_frames": true`.[^ch07-28] Whether `document.modelContext` works from an isolated world wasn’t stated in any source I could find, so I tested it. It does: in Chromium 156 with the testing flag, a content script of an unpacked Manifest V3 extension called `getTools()` and `executeTool()` successfully, from the top frame and from inside Supportly’s cross-origin frame (*tested*, October and November 2026). Whether `window.toolManager` is reachable from an isolated world, and whether a `Tool` from `getTools()` there carries `execute()`, was not tested. Listing 7.9 feature-detects execution for that reason.

Please note one data point that doesn’t match. On 20 October 2026, Kenneth Christiansen, who works on an extension that consumes WebMCP tools, wrote in issue #74 that “today we have to inject a script into the page’s own world to reach `document.modelContext`, which any page script can see and interfere with.”[^ch07-29] I can’t tell from the comment which Chrome build or setup that refers to, and I tested only a page with the testing flag on, not one that enables WebMCP through an origin-trial token. If your extension targets origin-trial pages, test the isolated world there before you rely on it.

Listings 7.8 to 7.10 are a minimal tool inspector built that way.

**Listing 7.8** `extension/manifest.json` — the extension’s manifest

```json
{
  "manifest_version": 3,
  "name": "Tool Inspector",
  "version": "0.1.0",
  "description": "Lists and runs the WebMCP tools of every frame on a page.",
  "background": { "service_worker": "background.js" },
  "content_scripts": [{
    "matches": ["https://app.ledgerly.example/*", "https://widget.supportly.example/*"],
    "js": ["content-script.js"],
    "all_frames": true,
    "run_at": "document_idle"
  }]
}
```

**Listing 7.9** `extension/content-script.js` — the content script, one instance per frame

```js
// Runs in every matching frame, in the extension's isolated world.
// It shares the frame's DOM and origin, so it sees the frame's own tools.

// `null` means the registering document is gone. `??` would replace that
// null with `window`. Remove the fallback when Chrome 160 reaches Stable
// (5 January 2027).
function toolSource(tool) {
  return tool.source !== undefined ? tool.source : tool.window;
}

// Discovery, specified API first. The trial API in Chrome and Edge
// discovers with document.modelContext.getTools() instead.
async function discoverOwnTools() {
  if (typeof ToolSource === 'function') {
    return new ToolSource(window).tools;
  }
  return document.modelContext.getTools();
}

function executeDiscovered(tool, args) {
  if (window.toolManager?.registerTool && typeof tool.execute === 'function') {
    return tool.execute(args);
  }
  // Trial API: resolves to a JSON string.
  return document.modelContext.executeTool(tool, args)
    .then((text) => { try { return JSON.parse(text); } catch { return text; } });
}

async function report() {
  if (!('toolManager' in window) && !('modelContext' in document)) return;
  try {
    const tools = await discoverOwnTools();
    chrome.runtime.sendMessage({
      type: 'tools',
      origin: location.origin,
      tools: tools
        .filter((t) => toolSource(t) === window)
        .map((t) => ({
          name: t.name,
          description: t.description,
          inputSchema: t.inputSchema ?? null,
          annotations: t.annotations ?? null,
        })),
    });
  } catch (err) {
    chrome.runtime.sendMessage({ type: 'tools', origin: location.origin, error: err.name });
  }
}

chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
  if (msg.type !== 'execute') return;
  (async () => {
    const tools = await discoverOwnTools();
    const tool = tools.find((t) => t.name === msg.name && toolSource(t) === window);
    if (!tool) return reply({ error: 'NotFound' });
    try {
      const result = await executeDiscovered(tool, msg.args);
      reply({ result });
    } catch (err) {
      reply({ error: err.name });
    }
  })();
  return true;   // we will reply asynchronously
});

if (typeof ToolSource === 'function') {
  new ToolSource(window).addEventListener('change', report);
} else {
  document.modelContext?.addEventListener('toolchange', report);
}
report();
```

**Listing 7.10** `extension/background.js` — the service worker keeps the catalog and runs tools

```js
// Service worker: keeps the latest tool list per frame, runs tools on request.
const frames = new Map();   // "tabId:frameId" -> { origin, tools }

chrome.runtime.onMessage.addListener((msg, sender) => {
  if (msg.type !== 'tools') return;
  frames.set(`${sender.tab.id}:${sender.frameId}`, {
    origin: msg.origin, tools: msg.tools ?? [], error: msg.error,
  });
});

// Called by the extension's own UI (a side panel, say) with a user's request.
async function runTool(tabId, frameId, name, args) {
  return chrome.tabs.sendMessage(tabId, { type: 'execute', name, args }, { frameId });
}

self.toolInspector = { frames, runTool };
```

The design runs one content script in each frame and has each script report only its own frame’s tools, filtered with `tool.source === window`. A `null` `source` fails that test, so a document that is no longer fully active is left out. The fields are copied onto a plain object before `sendMessage`, because a `Tool` is not structured-cloneable. In Chromium 156 the trial tool’s window member was strictly equal to the content script’s `window` (tested); the `source` comparison is the specified form. The service worker then knows every frame’s tools, keyed by tab and frame ID, and can run a tool in a specific frame with `chrome.tabs.sendMessage(…, { frameId })`. In the test, the worker’s catalog showed Ledgerly’s frame with `find_invoice` and Supportly’s frame with its three tools, and a `search_articles` call routed to Supportly’s frame came back with the article about bank feeds.

### Notice what that bypassed

Look again at what the content script in Supportly’s frame did. It discovered tools with no `fromOrigins`, and it saw Supportly’s tools anyway. A content script runs with the origin of the frame it’s injected into, so for the browser it is a same-origin caller, and same-origin callers see every tool in the document, exposed or not. Gates 2 and 3 are about origins on the page, and an extension with access to both origins simply stands on both sides. Gate 1 still applies, because a frame that isn’t allowed to use the feature can’t register anything for the extension to find.

Is this a hole in WebMCP? Not really. Chrome’s security guide points out that extensions with host permissions “can manipulate the page by running custom JavaScript, even without WebMCP.”[^ch07-13] An extension that can inject scripts into Supportly’s frame could click Supportly’s buttons too. But it does change what exposure means: it limits which *web origins* can use your tools, not which *software on the user’s machine* can. Treat it as an access-control list for in-page agents, not as a secret. The consequential parts of your tools, such as Listing 7.3’s confirmation card, are what protect the user from any agent.

### A WebExtensions API, maybe

Issue #74, opened on 3 February 2026, suggests that the specification’s authors work with the WebExtensions Community Group on “an API exposed to browser extensions that allows them to enumerate and invoke tools defined with WebMCP.” An earlier comment asked whether such an API is still needed, given that an extension can already run script that discovers and executes tools in the page. The October comment quoted above answers from practice: a dedicated API would let an extension “list, observe and call a tab’s tools” with tab, frame and document identity on every tool and call. The topic had a TPAC breakout session, and the issue was still open when checked.[^ch07-29] Listing 7.9 is a practical response in code: it works, but every extension has to reinvent per-frame bookkeeping and cross-world messaging, and the browser can’t tell an extension’s calls apart from the page’s own.

> **Still in flux:** Nothing in the draft mentions extensions. Whether content scripts keep their access, whether extension calls will be labelled or permission-gated, and whether a dedicated `chrome.*` or `browser.*` API appears are all open (issue #74).[^ch07-29] The behaviour described above was observed in Chromium 156 with the testing flag only.

## Design note: is this really a general communication primitive?

Strip away the language-model vocabulary and look at what this chapter built. One document registers named functions with JSON-described inputs. Another document, in a different origin, lists them, calls one with a JSON object, can cancel the call, and gets a value back. Both sides opt in by origin, and the embedder holds a veto. That is a cross-origin remote procedure call mechanism, with better access control than most hand-written `postMessage` protocols. The specification now treats that reading as a feature. A tool registered without `naturalLanguageProperties` is exactly that mechanism, with the browser agent deliberately left out.[^ch07-dec]

Jake Archibald made that observation in issue #236 on 3 August 2026. Calling functions across windows and workers is “a pain,” he wrote, which is why libraries such as Comlink exist. WebMCP’s registration plus per-origin exposure is most of a built-in Comlink, and the language-model use could “just fall out of the other capabilities.” He went further: service workers could register tools without any window open, and tools could be exposed “to the browser,” and through it to WebDriver and other tooling.[^ch07-1] The issue got busy again after TPAC. On 30 October the discussion turned to what the permissions policy should mean if tools become generic communication (the second-policy idea from the box above). The generic tool-calling explainer merged on 2 December, registration moved to `window.toolManager` on 14 December, execution moved to `tool.execute()` on 18 December, discovery became `ToolSource` on 23 December, and Mozilla’s position moved to positive on 16 December, tied to this direction. Workers and discovery beyond the frame tree did not land. Appendix F keeps the two lists apart.[^ch07-1][^ch07-dec]

There are good arguments both ways. In favour: a general primitive would get more scrutiny and more users, the same cross-origin rules would serve the Helpdesk Widget whether or not a model is involved, and Ledgerly’s widget-to-host context tool from earlier in this chapter is already a non-agent use. Against: everything about WebMCP’s design is shaped by the fact that a probabilistic model chooses the calls. Natural-language descriptions, annotations such as `outputTrustHint` and `effectHint`, and the security section’s long discussion of prompt injection make little sense for a plain RPC library, and a general primitive would invite developers to expose functions that were never written with an agent in mind.

My view, for what it’s worth: build your tools as if the general reading might win, because good practice is the same either way. Validate every input in code, make consequential actions confirm in your own UI, return errors as values, and expose tools to as few origins as you can. Those habits hold up whether the caller is Chrome’s assistant, Ledgerly’s agent, an extension or a test harness.

### Where the consumer API went, and what is still proposal

Issue #227 proposed a different arrangement in October 2026. The provider side would stay put, and the consumer side would move to a `ModelContextClient` on any window the caller holds a reference to, reaching beyond one tab’s frame tree and extending to workers.[^ch07-22] The specification chose a neighbouring arrangement instead. Registration lives on `window.toolManager`, execution on the `Tool` object, and discovery in a `ToolSource` over a window, inside the top-level frame tree. There is no `ModelContextClient`, no `ToolObserver` and no worker registration in the specified API. Those remain explainer material (Appendix F). The three gates, `origin` and `source`, the name-only errors and the advice in this chapter all carried over, which is why this chapter needed new homes rather than a new argument.

> **Still in flux:** Three open items could still change this chapter’s API surface: #236 (how far generic tool calling goes, and possibly a second permissions policy),[^ch07-1] #227 (discovery across the browsing context group),[^ch07-22] and #317 (let the host decide which frames may expose and use tools, and possibly allow `*` in the exposure list).[^ch07-12] The first part of #236 landed. The rest was still open in the sources checked on 30 December.[^ch07-31][^ch07-dec]

## The Helpdesk Widget so far

The demos repository folder `chapters/07-frames-origins-agents/` contains this chapter as code. `npm start` serves Ledgerly on `http://localhost:47101` and Supportly on `http://127.0.0.1:47102`, two different origins that are both potentially trustworthy, and rewrites the production origins in the listings to those local ones as it serves them. A few small files that the book doesn’t print fill the gaps: the widget’s page and its in-memory helpdesk backend, the confirmation card, Ledgerly’s assistant wiring and its rule-based planner. The folder’s README maps every file to its listing.

The dated evidence is this: 30 checks, including 17 behavioural tests in Chromium 156 with the trial API enabled across the two origins (Tables 7.1 and 7.3 come from them) and one test that loads Listings 7.8 to 7.10 as an unpacked extension, all passed on 2 November 2026. That is a historical result for the trial API, not a verification of the specified-API listings.

Chapter 11 returns to the widget to ask how its tools should be designed and described, Chapter 12 uses it to model cross-origin threats, and Chapter 14 tests it.

## Chapter summary

- A page is a tree of documents, each registering its own tools. The browser agent observes the model-facing tools of every frame, labelled by origin, and never sees a generic tool registered without `naturalLanguageProperties`. In-page agents discover with `ToolSource`, execute with `tool.execute()`, and are bound by the same-origin rules below. The same gates govern one document calling another document’s generic tool. In the trial API in Chrome and Edge today, discovery is `document.modelContext.getTools()` and execution `executeTool()`.
- **Gate 1, delegation.** The `tool-composition` Permissions Policy defaults to `'self'`. Cross-origin iframes need delegation (`allow="tools"` in trial spelling), and the `Permissions-Policy` header sets the ceiling for the whole page. A blocked call fails with `NotAllowedError`, while `'toolManager' in window` can stay `true`, so catch the error.
- **Gate 2, exposure.** `exposedToOrigins` in the tool dictionary lists the origins that may see and call a tool. It defaults to `[]`. Same-origin callers always can. Non-secure origins fail with `SecurityError`, and there is no wildcard.
- **Gate 3, request.** `new ToolSource(window, { fromOrigins })` lists the origins the caller wants tools from. Gates 2 and 3 fail silently: a missing tool just isn’t in the list.
- **All three, or nothing.** A cross-origin tool is visible only if the embedder delegated, the provider exposed it to the caller’s origin, and the caller asked for the provider’s origin. The browser agent is not bound by gates 2 and 3, only by gate 1, and it only ever sees model-facing tools.
- Discovery covers the whole top-level frame tree, sorted by name, and each `Tool` carries `source` and `origin`. A generic tool arrives with an empty description and `null` schemas. Filter it out of a model-facing catalog. Key tools by origin and name, because names are unique only per document. The `change` event tells you to re-read the list, not what changed. Keep the discovered `Tool` object. Do not rebuild it.
- Execution resolves to the JSON value, passes cancellation through to the target, and lets only an exception name cross origins. One `NotFoundError` covers a tool whose id is gone and a tool not exposed to the caller. Chromium 156’s trial API used `UnknownError` for those cases (*tested*, dated).
- Extensions can use the page API from content scripts, in every frame (tested with the testing flag, trial API). A content script counts as same-origin with its frame, so it sees tools whatever their exposure. Exposure limits web origins, not installed software.
- Still open: a dedicated WebExtensions API (#74), discovery beyond one tab (#227), host control and possibly a second policy (#317, #236), workers, and how far generic tool calling goes beyond the part that landed (Appendix F).
[^ch07-1]: Jake Archibald, “Reposition feature as a generic communication tool?”, webmachinelearning/webmcp issue #236, opened 3 August 2026, open as of 2 November 2026, with the post-TPAC comments of 25 and 30 October 2026 by Benjamin VanderSloot (Mozilla), Johann Hofmann (Google) and others. <https://github.com/webmachinelearning/webmcp/issues/236>
[^ch07-2]: WebMCP specification, Draft Community Group Report dated 24 December 2026, `ToolManager` and `ToolSource` interfaces. Checked 30 December 2026. <https://webmachinelearning.github.io/webmcp/>
[^ch07-3]: WebMCP specification, Draft Community Group Report dated 27 October 2026, editors Brandon Walderman (Microsoft), Khushal Sagar (Google), Dominic Farolino (Google) and Samuel Dallstream (Microsoft, added 20 October 2026), published by the W3C Web Machine Learning Community Group. Retrieved November 2026. <https://webmachinelearning.github.io/webmcp/>
[^ch07-4]: Chrome for Developers, “WebMCP” overview (published 18 May 2026, last updated 7 October 2026, retrieved November 2026), section “Local WebMCP”: the `chrome://flags/#enable-webmcp-testing` flag. <https://developer.chrome.com/docs/ai/webmcp>
[^ch07-5]: WebMCP specification, 27 October 2026, §5.2 Page observations (non-normative): the browser agent “does not run JavaScript on the page”, the observation walks the inclusive descendant navigables, and each observed tool collection carries an origin. <https://webmachinelearning.github.io/webmcp/#observations>
[^ch07-6]: WebMCP specification, 27 October 2026, §4.4 Permissions policy integration. <https://webmachinelearning.github.io/webmcp/#permissions-policy>
[^ch07-7]: WebMCP specification, 27 October 2026, §4.2, the `registerTool()`, `getTools()` and `executeTool()` method steps (`NotAllowedError` when the document is not allowed to use “tools”, `SecurityError` for origins that fail to parse or are not potentially trustworthy). <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-registertool>
[^ch07-8]: WebMCP specification, 27 October 2026, §4.2, `getTools()` method steps: traversal of the top-level traversable’s inclusive descendant navigables, the “tools” check per document, the same-origin-or-`fromOrigins` check, the exposure check, and sorting by name. <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-gettools>
[^ch07-9]: Chrome for Developers, “Imperative API”, WebMCP documentation (published 18 May 2026, last updated 16 October 2026, retrieved November 2026), sections on discovering tools, executing tools and cross-origin iframes. <https://developer.chrome.com/docs/ai/webmcp/imperative-api>
[^ch07-10]: MDN Web Docs, “Permissions-Policy header”: syntax, allowlist values (`*`, `()`, `self`, `src`, quoted origins), and `src` as the default allowlist in an `<iframe>` `allow` attribute. Read 14 October 2026. <https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy>
[^ch07-11]: WebMCP specification, 27 October 2026, §6.4.1 Disabling WebMCP with Permissions Policy. <https://webmachinelearning.github.io/webmcp/#mitigation-disable-permissions-policy>
[^ch07-12]: “Host-controlled WebMCP access between iframes”, webmachinelearning/webmcp issue #317, opened 23 September 2026, open as of 2 November 2026, including Khushal Sagar’s comment of 26 October 2026 on `*` in `exposedTo`. <https://github.com/webmachinelearning/webmcp/issues/317>
[^ch07-13]: Chrome for Developers, “WebMCP tool security” (published 9 June 2026, last updated 1 September 2026, retrieved November 2026), the section on exposing tools carefully and its note on Chrome Extensions. <https://developer.chrome.com/docs/ai/webmcp/secure-tools>
[^ch07-14]: WebMCP specification, 27 October 2026, §4.2.3 ModelContextRegisterToolOptions Dictionary. <https://webmachinelearning.github.io/webmcp/#model-context-register-tool-options>
[^ch07-15]: WebMCP specification, 27 October 2026, §4.2.4 ModelContextGetToolOptions Dictionary. <https://webmachinelearning.github.io/webmcp/#model-context-get-tool-options>
[^ch07-16]: WebMCP specification, 27 October 2026, §4.2, “determine if a tool is exposed to an origin”. <https://webmachinelearning.github.io/webmcp/#tool-is-exposed-to-an-origin>
[^ch07-17]: Julia Pagnucco, “Document cross-origin tool exposure and two-sided opt-in in Section 6.3.4”, webmachinelearning/webmcp pull request #326, opened 28 September 2026, merged 27 October 2026. <https://github.com/webmachinelearning/webmcp/pull/326>
[^ch07-18]: WebMCP specification, 27 October 2026, §4.2, “notify documents of a tool change”, including the note on `toolchange` timing. <https://webmachinelearning.github.io/webmcp/#notify-documents-of-a-tool-change>
[^ch07-19]: WebMCP specification, 27 October 2026, §6.3.4 Interaction with the Same-Origin Policy, §6.3.4.1 Enforcing Same-Origin Isolation via Two-Sided Opt-In and §6.3.4.2 Residual Risks. Retrieved November 2026. <https://webmachinelearning.github.io/webmcp/#interaction-with-same-origin-policy>
[^ch07-20]: WebMCP specification, Draft Community Group Report, 23 November 2026, §4.2 ModelContext Interface (IDL) and §4.2.4–§4.2.6 (retrieved 23 November 2026). The 27 October 2026 draft had the same methods with `RegisteredTool` in place of `Tool`. <https://webmachinelearning.github.io/webmcp/#model-context-container>
[^ch07-21]: WebMCP specification, 23 November 2026, §4.2.6 Tool Interface, including `source`, `origin`, and `null` for a missing schema or annotations (retrieved 23 November 2026). The 27 October draft called this dictionary `RegisteredTool` and named the window member `window`. <https://webmachinelearning.github.io/webmcp/#tool-interface>
[^ch07-22]: “Tool discovery should not be limited to a single traversable navigable”, webmachinelearning/webmcp issue #227, opened 21 July 2026, open as of 2 November 2026, including Khushal Sagar’s proposal of 26 October 2026 (`ModelContextClient`) and the replies of 30 October 2026. <https://github.com/webmachinelearning/webmcp/issues/227>
[^ch07-23]: WebMCP specification, 23 November 2026, §4.2, `executeTool()` method steps: lookup by the `Tool`’s internal id, `NotFoundError` when that id is gone or the tool is not exposed, and the note that callers cannot fabricate a `Tool` (retrieved 23 November 2026). The 27 October draft described the same error as a defence against fabricated `RegisteredTool` dictionaries. <https://webmachinelearning.github.io/webmcp/#dom-modelcontext-executetool>
[^ch07-24]: WebMCP specification, 27 October 2026, §3.1 Pending tool executions (“cancel a pending tool execution”) and §4.3.2 ToolCancelEvent Interface. <https://webmachinelearning.github.io/webmcp/#pending-tool-executions>
[^ch07-25]: WebMCP specification, 27 October 2026, §3 Supporting concepts, the tool execution error table, and §3.1 unloading document cleanup steps. <https://webmachinelearning.github.io/webmcp/#supporting-concepts>
[^ch07-26]: GoogleChromeLabs, “Example Agentic Chrome Extension to test WebMCP”, README (retrieved November 2026), including the on-device backend’s `chrome://flags/#prompt-api-tool-use` requirement. <https://github.com/GoogleChromeLabs/webmcp-extension>
[^ch07-27]: WebMCP explainer, README of webmachinelearning/webmcp (retrieved November 2026). <https://github.com/webmachinelearning/webmcp>
[^ch07-28]: Chrome for Developers, “Content scripts” (Chrome Extensions documentation), sections “Work in isolated worlds” and “Specify frames” (`all_frames`). Read 14 October 2026. <https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts>
[^ch07-29]: “WebExtensions API to enumerate and invoke tools”, webmachinelearning/webmcp issue #74, opened 3 February 2026, open as of 2 November 2026, with comments, including Kenneth Christiansen’s comment of 20 October 2026 referring to the TPAC 2026 breakout session (w3c/tpac2026-breakouts issue #84). <https://github.com/webmachinelearning/webmcp/issues/74>
[^ch07-30]: webmachinelearning/webmcp pull request #339, “Replace UnknownError with specific DOMException types.” (merged 8 October 2026 as commit b206dae). <https://github.com/webmachinelearning/webmcp/pull/339>
[^ch07-31]: Dominic Farolino, “Introduce the `Tool` interface”, webmachinelearning/webmcp pull request #348 (opened 15 October 2026, merged 19 November 2026). Issue #349, “Allow `executeTool()` to execute tools registered by opaque-origin documents”, is still marked unresolved in the 23 November 2026 `executeTool()` steps. <https://github.com/webmachinelearning/webmcp/pull/348>
[^ch07-32]: Compatibility of `Tool` with `JSON.stringify`, object spread and `structuredClone`, and the Chrome 160.0.8173.0 rollout: see Appendix E and its notes.
[^ch07-dec]: Checked 30 December 2026. WebMCP Draft Community Group Report dated 24 December 2026 and repository text through pull request #445 (29 December): `window.toolManager.registerTool(tool)`, `naturalLanguageProperties`, `ToolSource` replacing `document.modelContext` discovery (pull request #435, 23 December), `tool-composition` policy (pull request #433), `exposedToOrigins` and `composedUnderAncestorOrigins` (pull request #439), `tool.execute()` resolving to a JSON value (pull requests #420, #426) <https://webmachinelearning.github.io/webmcp/>. Chrome for Developers, “Imperative API” and “WebMCP API updates”, for the trial API in Chrome and Edge today <https://developer.chrome.com/docs/ai/webmcp/imperative-api>. The Chromium 156 results keep their October and November 2026 dates.
