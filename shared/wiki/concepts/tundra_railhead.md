---
name: Tundra Railhead
aliases:
  - the railhead
summary: "End of the Northern Trunk's freight extension: a snowed-in platform, a water tower and a heated waiting hut; a mixed train twice a day, when the line is clear."
known:
  red_winter_school: knows
  red_winter_public_works: knows
parent: frozen_tundra
backdrop: tundra-railroads
place_id: tundra_railhead
entry_minutes: 10
connections:
  - to: red_winter_snow_mountains
    ways:
      - by: train
        minutes: 50
    note: 'Northern Trunk freight extension over the passes: a mixed train twice a day, when the line is clear.'
  - to: tundra_seed_vault
    ways:
      - by: walk
        minutes: 2
  - to: tundra_volcanic_field
    ways:
      - by: walk
        minutes: 2
map:
  x: 2.7544
  y: 0.9117
---

# Tundra Railhead

A single snowed-in platform, a water tower and a heated waiting hut with a
stove that somebody always keeps lit. The mixed train from Red Winter arrives
twice a day when the passes are clear, and not at all when they are not.
