---
name: Central Control Center Operations Floor
aliases:
  - CCC Operations Floor
  - Highlander Dispatch Floor
summary: "A dim room of screens tracking every train in Kivotos: dispatch desks, radios, a snack drawer; staffed around the clock, frantic at rush hours."
known:
  highlander_control_center: close
  highlander_railroad_academy: knows
parent: highlander_school
backdrop: train-control-room-front
place_id: highlander_control
entry_minutes: 2
connections:
  - to: highlander_crew_quarters
    ways:
      - by: walk
        minutes: 2
  - to: highlander_lecture_wing
    ways:
      - by: walk
        minutes: 2
  - to: highlander_rail_yard
    ways:
      - by: walk
        minutes: 2
  - to: highlander_supervisory_office
    ways:
      - by: walk
        minutes: 2
map: { x: 2.734, y: 2.2925 }
---

# Central Control Center Operations Floor

A dim, tiered room facing a wall-sized map of every Highlander line, each train
a moving light. Dispatchers of the [[highlander_control_center]] sit at curved
desks of radios and screens; the officers' paperwork piles up beside them and
the snack drawer empties first. It never closes.
