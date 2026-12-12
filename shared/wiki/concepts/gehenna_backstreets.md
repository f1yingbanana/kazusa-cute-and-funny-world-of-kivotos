---
name: Gehenna Zone 32 Backstreets
summary: "Gehenna's shabby south end: cheap rentals, pawnshops and the bus to the Black Market District; rough after dark."
known:
  gehenna_school: knows
parent: gehenna_district
backdrop: building-back-street
place_id: gehenna_backstreets
entry_minutes: 8
connections:
  - to: black_market_district
    ways:
      - by: bus
        minutes: 15
      - by: walk
        minutes: 35
    note: South out of Gehenna into the unauthorized district.
  - to: gehenna_station
    ways:
      - by: walk
        minutes: 7
    note: Up Zone 32 past the pawnshops to the station.
  - to: gehenna_shopping_district
    ways:
      - by: walk
        minutes: 5
map:
  x: 1.6188
  y: 3.2571
---

# Gehenna Zone 32 Backstreets

The last zone before [[gehenna_district|Gehenna]] runs out, down past
[[gehenna_station|Central Station]]: narrow streets of cheap rentals, pawnshops,
laundromats and a bus stop where the bus to the
[[black_market_district|Black Market]] leaves every fifteen minutes. Rent is low
and nobody asks questions.
