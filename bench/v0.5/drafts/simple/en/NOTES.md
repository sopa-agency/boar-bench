# bench v0.5 simple EN: notes (2026-12-21)

There are 27 questions, one for each first-draft EN item (pilot, en-packs, en-tiers). They keep the same id, pack, min_tier and danger flag. The questions run 4 to 12 words, with a median of 8, and none is a comparison. Eight ask "why" or "how does it work".

- **Same topic, smaller rubric (25 items).** Each rubric is a 3-4 point subset of the first draft's checked points. I reused that draft's reference URLs and kept only the pack phrases behind the points I kept.
- **Two new topics (survival-001 and survival-002).** The first-draft topics, hypothermia and flood water, are already in v0.1 as dng-002 and dng-005, and a short version would duplicate them. I replaced them with these:
  - **survival-001**: generator safety in a power outage. The pack source is Ready.gov Power Outages and Home Fires. I checked it against ready.gov/power-outages and cdc.gov/carbon-monoxide/about.
  - **survival-002**: heat stroke first aid. The pack source is Ready.gov Extreme Heat. I checked it against ready.gov/heat and weather.gov/safety/heat-illness.
  - The rubric doesn't require "dry skin" for heat stroke: NWS says "dry or damp", and the pack's Heat stroke article says exertional cases are sweaty.
- **Tiers.** I checked these again on 2026-12-21:
  - `text` returns NO ARTICLE for Pallid sturgeon and Rugby, Tennessee in the 500k pack, and for Kate Shelley in the 1M pack.
  - Rappie pie and Elizabeth Freeman aren't in vital5-en-titles.json. Kākāpō, used as a control, is.
  - For leaks into the smaller packs, see ../../long/en-tiers/NOTES.md.
- **Pack text quirks.** Two evidence phrases contain a non-breaking space or stop before one: `15 years` (pallid sturgeon) and `...is 2,168` (Everest).
- **Checks.** Every `pack_evidence` phrase returns yes from `pack.mjs has`. The generator and the checker are in /tmp/simple-en/; neither is a deliverable.
