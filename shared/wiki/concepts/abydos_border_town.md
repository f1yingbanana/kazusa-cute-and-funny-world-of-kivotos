---
name: Abydos Border Town
summary: "A busier town at the district's edge: supermarket, cafés, a cycle shop. Local bus from Suburban Town every 30 min until 20:00, or a 40-min walk."
known:
  everyone: heard of
  abydos_school: knows
parent: abydos_town
backdrop: abydos-sand-street
place_id: abydos_border_town
entry_minutes: 40
connections:
  - to: abydos_suburban_town
    ways:
      - by: bus
        minutes: 18
      - by: walk
        minutes: 40
    note: Local bus from the market stop, every 30 minutes until 20:00; the time includes the wait.
  - to: abydos_closed_middle_school
    ways:
      - by: walk
        minutes: 2
  - to: abydos_desert
    ways:
      - by: walk
        minutes: 3
map:
  x: 1.6128
  y: 3.9072
---

# Abydos Border Town

Where the desert gives out, the town comes back to life: pavements without sand
on them, shoppers, a [[abydos_supermarket|supermarket]], cafés, a
[[abydos_parfait|parfait parlour]] and a [[abydos_cycle_shop|cycle shop]].
Abydos students come here for anything the
[[abydos_suburban_market|Suburban Market]] doesn't sell, and for the sweets.
