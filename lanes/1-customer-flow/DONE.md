# Lane 1: customer flow — DONE

Artifact: https://claude.ai/artifact/BFJ6SsnMTixx2kjtArUW1k
Slug: 52fa5578-75b3-43f6-9c9b-fa981fe622e7 (private to the owner until shared; live version 1796500529-42d9)

## Summary
1. Designed the customer ↔ agent (powered by Keiki) ↔ owner conversation from first message on any channel to accepted quote: 9 numbered steps, 7 decision points (`flow.md`).
2. The dimension feasibility gate (D3) comes before any option question, using lane 2's policy (inches, round down with filler up to 3 in, out of range → owner review); existing cabinets reach it through photo intake and a repair-or-replace call (D2, 50% threshold, key lock always checked) that the owner confirms.
3. Covers "customer doesn't know" (field's `x-if-unknown` default, listed in `unknowns`; dimensions never assumed), proposed owner-approval rules, sending the quote (30-day validity, 3/5-week lead time) and follow-up/revision (a change re-runs the gate).
4. Dimension-capture spike with web research: a phone is good enough for the feasibility gate (cm-level), not for cutting (catalog tolerance is 1/8 in); no API, MCP tool or iPhone web page measures directly; recommend tape or Measure screenshot, agent read-back, owner site measure (`spike-dimension-capture.md`, 17 sources).
5. Published one page: swimlane flow diagram as inline SVG (gate in orange), the seven decisions, then the spike table, recommendation and sources.

## Files
- `lanes/1-customer-flow/flow.md`
- `lanes/1-customer-flow/spike-dimension-capture.md`
- `lanes/1-customer-flow/artifact.html` (source of the published page)
- `lanes/1-customer-flow/DONE.md`

## Verified / not verified
- Verified: field names in `flow.md` checked by reading lane 2's `catalog.schema.yaml` and `catalog.yaml` v0.2.0 (2026-12-05); every required `spec` and `spec_item` field is filled by a step (table at the end of `flow.md`). Page rendered in headless Chrome at 1280 px before the first publish; the republish only changed text.
- Verified: each spike claim comes from a cited web source found on 2026-12-05.
- Not verified: no accuracy measured on our own devices; no published accuracy figure exists for RoomPlan or for vision-model size estimates (marked unverified); RoomPlan's category list comes from Apple's ML page and a tutorial, not the current API reference.
- Estimated/assumed: D6 approval thresholds and the day-2/day-7 follow-up timing are proposals.

## Open questions for the team
1. Lane 2: add the proposed fields? `removal_of_old` (replace jobs), a quote version number for revisions, a `safety_flag` for the unsafe-cabinet handover.
2. Owner approval thresholds (D6) and follow-up timing: what does the owner want?
3. Which channels do we actually demo through Keiki: SMS, iMessage, WhatsApp, or only web chat?
4. Worth ten minutes in the room: Measure app vs tape on the dark file cabinet, five readings, to give the pitch our own accuracy number.
