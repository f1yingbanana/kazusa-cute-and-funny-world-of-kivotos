---
name: Hyakkiyako Station
summary: "Southeastern Line station with a temple-gate roof: D.U. every 15 minutes, and the hourly tunnel train north; 05:30–23:30."
known:
  hyakkiyako_school: knows
parent: hyakkiyako_district
backdrop: train-station
place_id: hyakkiyako_station
entry_minutes: 5
connections:
  - to: ebisu_station
    ways:
      - by: train
        minutes: 45
    note: Hyakkiyako North Line, through the long tunnel, hourly. Times include the average wait.
  - to: hyakkiyako_temple_square
    ways:
      - by: walk
        minutes: 2
  - to: hyakkiyako_torii_beach
    ways:
      - by: walk
        minutes: 2
  - to: kadenokouji_estate
    ways:
      - by: walk
        minutes: 2
map:
  x: 3.5439
  y: 3.2477
---

# Hyakkiyako Station

A station dressed as a temple gate, with lanterns hung over the platforms and
tour guides waving flags at the exit, which leads out into
[[hyakkiyako_district|Hyakkiyako]]'s streets. Southeastern Line trains run to
D.U. Central every 15 minutes; once an hour the North
Line train leaves through the long tunnel for [[ebisu_station|Ebisu]].
