# Cabinet quoting agent: hackathon brief

We are at a hackathon building a **quoting agent** for small trades businesses.
The agent talks to the customer on the business's behalf, gathers the right
specification, and sends the quote. The demo product is **custom cabinets**,
because cabinets are in the hackathon room and sit between "too complex to
quote" and "buy it off the shelf".

Read these before you start:

- `docs/hackathon-notes.md`: the team's problem statement and plan, verbatim.
- `docs/video-transcript.txt`: Whisper transcript of the team's walkthrough
  video (two speakers, some mis-hearings: "Cloud" means Claude).
- `docs/frames/*.jpg`: stills of the cabinets in the room (file names are the
  video timestamp in seconds). Some are blurred or rotated.

## What the team decided

- The pain: quoting eats owner time (email, phone), and money is lost when the
  estimate is wrong because the right question was never asked, or when the
  quote arrives after a competitor's.
- The agent (1) specs the job by asking the customer, (2) sends the quote,
  (3) is reachable on every channel. The notes say it is "powered by Keiki".
  Use that name as written and do not invent facts about Keiki.
- Customer flow, in the team's words: the first gate is "can this be done,
  given the dimensions"; only then walk through colour, material, door and
  hardware choices. Wrong sizes cause recuts, delay and extra cost.
- A second speaker wants the agent to judge from a photo whether an existing
  cabinet needs repair or replacement, including whether a key lock works.
- Cabinets in the room to demo with: a dark two-drawer lateral file cabinet
  with a key lock and bar pulls; light slab-door kitchen base cabinets with bar
  handles under a white countertop; a long run of dark drawer-base storage
  cabinets under a white top; a tall dark storage cabinet. Stacking units was
  named as an option.
- Cabinet families named in the video: room, storage, kitchen, washroom. (The
  speaker says "three types" and lists four. Keep all four.)
- Open spike from the video: can the customer capture dimensions from a phone,
  for example the iPhone Measure app, an iMessage app, or an MCP tool?

## Lanes

Three lanes run in parallel, one agent each. A fourth agent builds the pitch
deck after the three finish.

| Lane | Directory | Owns |
| --- | --- | --- |
| 1. Customer flow | `lanes/1-customer-flow/` | The agent-to-customer conversation flow, as a flow diagram |
| 2. Cabinet schema | `lanes/2-cabinet-schema/` | The YAML schema and sample catalog of cabinet options we sell |
| 3. Company and quote | `lanes/3-company-quote/` | Reverse engineering of local cabinet companies, the quote template PDF, the agent skill |
| 4. Pitch deck | `lanes/4-pitch-deck/` | The presentation, built after lanes 1 to 3 |

### Shared vocabulary

Lane 2 is the authority on field names. Lane 2 writes a first draft of
`lanes/2-cabinet-schema/catalog.yaml` early, before polishing. Lanes 1 and 3
read that file before they finalize, and use its field names, so that every
question the agent asks in lane 1 fills a field in lane 2, and every quote line
in lane 3 prices a field in lane 2. Until the file exists, use: family
(kitchen, washroom, storage, room), width, height, depth, material, finish
colour, door style, handle, key lock, stackable.

### Lane 1: customer flow

Design the conversation between the quoting agent, the customer and the
business owner, from first contact to accepted quote.

- Cover: intake on any channel; the feasibility gate on dimensions first; photo
  intake and the repair-or-replace judgment; the option walkthrough; what the
  agent does when the customer does not know an answer; the points where the
  owner must approve or take over; sending the quote; follow-up and revision.
- Run the dimension-capture spike with web research: what can actually measure
  a cabinet from a phone today, how accurate it is, and how the result would
  reach the agent. Say plainly what is possible and what is not. Write it to
  `spike-dimension-capture.md` with sources.
- Files: `flow.md` (the flow as numbered steps and decision points) and the
  spike file.
- Artifact: one page whose main content is the flow diagram, drawn as inline
  SVG, with the spike findings below it.

### Lane 2: cabinet schema

Define what we sell, in YAML, so the agent knows what to ask and how to price.

- `catalog.schema.yaml`: the schema. Families, base products, dimension
  ranges and increments (these drive the feasibility gate), options with their
  allowed values and price effect, constraints between options, and for each
  field the question the agent asks the customer to fill it.
- `catalog.yaml`: a sample catalog that conforms to the schema, with demo
  products modelled on the cabinets in the room (see the stills), covering all
  four families, with SKUs and illustrative prices.
- `examples/`: two or three filled-in customer specs that conform.
- Check that every YAML file parses and that the examples conform to the
  schema, and say how you checked.
- Artifact: one page that presents the schema and the sample catalog so a
  judge can read it in a minute, with the YAML shown.

### Lane 3: company and quote

Learn how real local cabinet shops sell and quote, then build our mock
company's quoting assets from that.

- Research two or three real custom-cabinet companies near the hackathon from
  their public websites: product lines, options, how they price, what they ask
  a customer before quoting, how long a quote takes. The city is not
  confirmed. The clues point to Alberta, Canada (the machine is on Mountain
  time and a speaker says "washroom"), so default to Calgary and Canadian
  dollars, and state that assumption at the top of your artifact. Write the
  research to `research.md` with sources. Mark every price as sourced or
  estimated.
- The quote is for a **fictional mock company** with its own invented name and
  look. Do not use a real company's name, logo, branding or address on the
  quote, the skill or the artifact, and mark the quote as a sample.
- Deliverable 1, `quote-template.pdf`: a quote for one realistic job, with
  line items that carry SKU, description, quantity, unit price and total, plus
  the terms a real shop puts on a quote. Keep the HTML source beside it.
- Deliverable 2, `skill/cabinet-quote/`: an agent skill (a `SKILL.md` with
  frontmatter, plus reference files and any script) that the company's agent
  loads as its tool: the catalog, the pricing rules, the questions to ask, and
  how to produce a quote from a filled-in spec. Use lane 2's field names.
- Deliverable 3, the artifact: one presentable page that wraps this up: what
  the research found, how it maps to our catalog, the quote rendered in HTML
  (a page cannot embed a PDF), and what the skill does.

### Lane 4: pitch deck

Built with the team, interactively, after lanes 1 to 3 report done. See the
prompt in that tab.

## Rules for every lane

- Write only inside your own lane directory. Read anything.
- Do not read `.env`. Do not commit, push or change git config.
- Publish your artifact with the claude-artifacts tools (call its `guide`
  first). It stays private to the user.
- Finish by writing `DONE.md` in your lane directory, last, containing: the
  artifact URL and slug, a five-line summary of what you made, the files you
  produced, and open questions for the team. Other agents wait on this file.
- Report what you verified and what you did not. Mark anything estimated or
  assumed as such.
