---
name: "Sanctum Tower Staff Residence"
summary: "Council staff residence one block behind Sanctum Tower; front desk staffed 07:00–23:00, curfew 24:00 on weekdays."
known:
  general_student_council: knows
parent: du_downtown
backdrop: residence
place_id: gsc_staff_residence
entry_minutes: 3
connections:
  - to: gsc_headquarters
    ways:
      - by: walk
        minutes: 5
    note: "One block across the plaza to the staff entrance of Sanctum Tower."
  - to: du_central_station
    ways:
      - by: walk
        minutes: 8
    note: "Down the avenue to the central concourse."
map: { x: 2.8061, y: 2.408 }
---

# Sanctum Tower Staff Residence

A plain mid-rise residence a block behind [[gsc_headquarters|Sanctum Tower]], where the [[general_student_council]] houses the officers who cannot afford the commute home. Rooms are small and identical; the lights on the top floors stay on later than anywhere else in D.U.
