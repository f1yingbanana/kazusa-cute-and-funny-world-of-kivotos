---
name: Gehenna Central Station
aliases:
  - Zone 32-1 Station
summary: "Southern Line and Trans-Desert station in Zone 32-1: Trinity and D.U. every 10 minutes 05:00–00:30, Abydos every 90 minutes until 21:00."
known:
  gehenna_school: knows
parent: gehenna_district
backdrop: train-station
place_id: gehenna_station
entry_minutes: 5
connections:
  - to: abydos_station
    ways:
      - by: train
        minutes: 50
    note: Trans-Desert Railway. Few trains, so riders plan around the posted timetable; the time assumes they do.
  - to: gehenna_main_gate
    ways:
      - by: subway
        minutes: 6
    note: "Gehenna's short subway from Central Station to the academy forecourt, every six minutes."
map:
  x: 1.6661
  y: 3.188
---

# Gehenna Central Station

A big, grimy, baroque station in Zone 32-1 of [[gehenna_district|Gehenna]]. Its
walls are scarred from past shootouts, and its platforms see everyone from
day-trippers to delinquents. Southern Line trains leave for Trinity and D.U.
Central every ten minutes; the Trans-Desert Railway leaves for
[[abydos_station|Abydos]] from the far platform every 90 minutes, the last at
21:00, and riders plan around the posted timetable.
