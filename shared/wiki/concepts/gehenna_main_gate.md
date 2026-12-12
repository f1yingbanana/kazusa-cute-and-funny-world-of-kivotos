---
name: "Gehenna Main Gate Plaza"
summary: "The paved plaza in front of Gehenna Academy's main gate, with the campus towers across it and the Zone 3 dormitories a short walk outside."
known:
  everyone: heard of
  gehenna_school: knows
parent: gehenna_school
backdrop: gehenna-campus-opposite
place_id: gehenna_main_gate
entry_minutes: 3
connections:
  - to: gehenna_zone3
    ways:
      - by: walk
        minutes: 3
    note: "Out through the gate to the dormitory streets."
  - to: gehenna_trigger_happy_zone
    ways:
      - by: walk
        minutes: 2
map:
  x: 1.6509
  y: 2.8704
---

# Gehenna Main Gate Plaza

The wide paved plaza in front of [[gehenna_school|Gehenna Academy]]'s main
gate, lined with lamp posts and clipped hedges, with the academy's towers rising
straight ahead. It is where students wait for one another before class, where
visitors are stopped and asked their business, and where the
[[prefect_team|Prefect Team]] sets up a checkpoint whenever something has gone
wrong on campus.

The dormitories of [[gehenna_zone3|Zone 3]] start just outside the gate, so the
plaza is busy every morning and again after the last bell.
