---
name: "Gehenna Cup Circuit"
summary: "A motor-racing circuit on the edge of Gehenna with a grandstand and pit lane, home of the annual Gehenna Cup race."
known:
  everyone: heard of
  gehenna_school: knows
  vroom_vroom_race_association: knows
parent: gehenna_district
backdrop: gehenna-cup-start
place_id: gehenna_cup_circuit
entry_minutes: 12
connections:
  - to: gehenna_station
    ways:
      - by: bus
        minutes: 12
    note: "Race-day shuttle buses run every few minutes."
  - to: gehenna_shopping_district
    ways:
      - by: walk
        minutes: 2
  - to: hinnom_volcano
    ways:
      - by: walk
        minutes: 3
map:
  x: 1.6568
  y: 3.1885
---

# Gehenna Cup Circuit

A full motor-racing circuit on the edge of the
[[gehenna_district|Gehenna District]], with a long grandstand, a pit lane and a
start gantry painted in the academy's colours. Once a year it hosts the
Gehenna Cup, a race open to any team in Kivotos, and the stands fill with
students from every district. The rest of the year the track is rented out for
practice, driving lessons and the occasional illegal night race; the
[[vroom_vroom_race_association|Vroom Vroom Race Association]] is a regular
there, welcome or not.
