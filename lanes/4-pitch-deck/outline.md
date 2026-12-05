# Pitch deck: proposed outline (draft for team review)

Target: 10 slides plus 1 backup, about 4 minutes, with a live demo against the
cabinets in the room. Sources are in brackets. Lane inputs are placeholders
until each lane's `DONE.md` exists. Nothing from a lane is used before it is read.

## 1. Title
- Company: **Foundry Cabinets** (fictional mock company, decided by the team; lane 3's quote still says Larchline Cabinet Co.).
- One-liner: "A quoting agent that specs the job and sends the quote for you."
- Demo product: custom cabinets. Powered by Keiki (named as in the notes, no further claims). [notes, BRIEF]

## 2. The problem
- Owners spend their day on quoting email and phone calls, gathering details from the customer. [notes]
- Where the money goes: (1) wrong estimate because the right question was never asked, so trust is lost;
  (2) slow quote, so a competitor wins and the crew is paid for extra hours. [notes]

## 3. Why cabinets
- They sit between "too complex to quote" and "buy off the shelf": some customization, lots of back and forth. [video 0:50–1:07]
- Everyone meets them: kitchen, washroom, storage, room. They are in this room, so judges can touch them. [video, BRIEF]

## 4. The solution: three jobs
1. It specs for you: talks to the customer on your behalf and gets the right info.
2. It sends the quote: frees you from email and phone.
3. It is on every channel, powered by Keiki. [notes]

## 5. Customer flow (lane 1)
- The flow diagram from lane 1, simplified to one line of steps.
- Highlight the feasibility gate first ("can this be done, given the dimensions"), then colour, material, door, hardware.
- Owner approval / takeover points. [lane 1 flow.md, artifact]

## 6. Photo check: repair or replace (lane 1)
- Customer sends a photo; agent judges repair vs replace, including whether the key lock works. [video 2:02–3:31, 4:53–5:12]
- Show a still from the room (`docs/frames/`), e.g. the dark lateral file cabinet with key lock.

## 7. Getting dimensions from a phone (lane 1 spike)
- What actually works today, how accurate, how it reaches the agent. State plainly what is not possible.
  [lane 1 spike-dimension-capture.md]

## 8. What we sell, as data (lane 2)
- Four families, dimension ranges that drive the feasibility gate, options with price effects.
- Point to make: every question the agent asks fills a field; every quote line prices a field.
- Short YAML snippet + the demo SKUs modelled on the room cabinets. [lane 2 catalog.yaml, schema]

## 9. Grounded in real shops, ending in a real quote (lane 3)
- What local shops ask before quoting and how long quotes take (Calgary / CAD assumption stated). [lane 3 research.md]
- The sample quote for our fictional mock company, marked SAMPLE. [lane 3 quote]
- The agent skill that turns a filled spec into that quote. [lane 3 skill]

## 10. Live demo
- Pick a cabinet in the room → agent asks dimensions → feasibility gate → options → quote PDF.
- Fallback if the live run fails: screenshots of each step.

## 11. Close / ask
- Recap: faster quotes, fewer recuts, fewer lost jobs. What we would build next (from lanes' open questions).
- Team.

## Backup
- Lane artifact links; assumptions (city, prices estimated vs sourced); open questions.

## Questions for the team
1. ~~Product name for the title slide?~~ Foundry Cabinets.
2. Time limit for the pitch, and is the demo live or recorded?
3. Keep the photo repair-or-replace slide as its own slide, or fold it into the flow?
4. Do we have any numbers on owner hours spent quoting, or do we keep the problem slide qualitative?
