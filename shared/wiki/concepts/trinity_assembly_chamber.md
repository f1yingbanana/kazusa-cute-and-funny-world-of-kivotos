---
name: "Trinity Assembly Chamber"
summary: "The green-panelled assembly chamber of Trinity General School, where the Tea Party convenes the factions' representatives in formal session."
known:
  trinity_school: knows
  tea_party: close
parent: trinity_school
backdrop: trinity-green-chamber
place_id: trinity_assembly_chamber
entry_minutes: 5
connections:
  - to: trinity_tea_party
    ways:
      - by: walk
        minutes: 5
  - to: trinity_old_library
    ways:
      - by: walk
        minutes: 2
  - to: trinity_opera_house
    ways:
      - by: walk
        minutes: 2
  - to: trinity_remedial_clinic
    ways:
      - by: walk
        minutes: 2
map:
  x: 1.6758
  y: 2.6132
---

# Trinity Assembly Chamber

A formal chamber at [[trinity_school|Trinity General School]]: green
panelling trimmed in gold, rows of green-backed seats in a horseshoe, and a
raised table at the head of the room. When the [[tea_party|Tea Party]] needs
more than a terrace conversation, it calls the representatives of Trinity's
factions here, and the votes taken in this room are the ones the whole school
has to live with.
