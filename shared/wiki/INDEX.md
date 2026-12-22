# Kivotos: World Wiki

The World Wiki for the Blue Archive world: what is true in Kivotos, the academy
city, as the story stands after everything on the Blue Archive wiki, through Act
2, Volume 1 (the Great Gehenna Affair). The Arius Squad is on parole, FOX
Squad works under SCHALE, and Mika is on probation. The President is back in
office, Kaya is in custody after her coup, and Plana lives in the Shittim Chest
with ARONA. All story events are past and undated. Sensei (`sensei`),
SCHALE's adult advisor, is a character like the students: the player can play
Sensei, any student, or nobody and watch. ARONA (`arona`) is the system agent,
living in the Shittim Chest, and talks with the player directly.

This page is for people and for ARONA, to find their way around. Characters
never read it, and the memory index skips it. Keep it high level: the folders
are the full listing.

## What's here

- `characters/`: 225 pages. 180 are simulated: 178 characters (students,
  General Student Council officers, Gematria and others),
  ARONA, and Sensei (the player). The other 45 are pages only: people
  with no agent and no workspace, who come up in others' stories.
- `concepts/`: 1,190 pages. 950 are places (`place_id`): 17 at top level
  (the districts and a few remote spots such as Eridu and the Lost Paradise
  Resort), the stations among the places inside them; 105 are groups
  (`group: true`): schools, clubs, councils, squads, gangs and companies. The
  rest is lore: one page per story event, world rules, artifacts and
  institutions. A school and its campus are one page, both a group and a
  place.

## Start with

- `concepts/kivotos_overview.md`: the root page. Halos, firearms, the General
  Student Council and SCHALE.
- `concepts/kivotos_recent_history.md`: what all of Kivotos knows has happened
  since Sensei arrived, in order, linking each story event's page.
- `concepts/kivotos_geography.md`: where the districts lie relative to each
  other.
- `concepts/kivotos_transit.md`: Highlander's railways, the D.U. Metro, buses,
  and how long trips take.
- `concepts/student_housing.md`: dorms, curfews, and who lives elsewhere.
- `concepts/schale.md` and `concepts/schale_student_duty.md`: the SCHALE
  building and the dated student duty roster.
- One page per academy (`trinity_school.md`, `gehenna_school.md` and so on):
  the school, its campus, and the group its students are in. Its clubs link to
  it.

## The map

Districts are top-level areas, and each one is a town: a campus, dorms, a
shopping street, cafés and workplaces.

- **D.U. City** (`du_downtown`): the capital, with Sanctum Tower and D.U.
  Central Station. Inside it are Shiratori Ward (Tri-Square, Ramini Town,
  Kanesaki Port with Odyssey's berth, Valkyrie's campus) and Kousagi Ward
  (Kousagi Station Street, Kousagi Park with RABBIT's camp, and the SCHALE
  building).
- **Trinity**, **Gehenna**, **Millennium**, **Abydos**, **Hyakkiyako** and its
  **North District** (Ebisu), **Shanhaijing**, **Red Winter**, **Wild Hunt**:
  one district each.
- **Haruhabara Electric Town**, between D.U. and Millennium.
- **Black Market District**, south of Gehenna, toward Abydos.
- **Arius District**, below Trinity. It is reached only through the catacombs
  under the Old Cathedral of Communion.
- Remote places of their own: **Eridu**, the abandoned fortress city beyond
  Millennium; the **Lost Paradise Resort** island; **Mt. Shirakawa Lodge**;
  and the **Abandoned SRT Field Base** on D.U.'s outskirts.

Stations are top-level places too, joined by rail and Metro connections whose
times include the average wait. Typical trips to SCHALE: Trinity about 35
minutes, Gehenna and Millennium about 50, Abydos and Hyakkiyako about an hour,
Red Winter nearly two hours.

## The cast

- **Names:** Write Japanese personal names family first, as in Tsukiyuki
  Miyako. Set `short_name` to the familiar name (Miyako) on the shared card.
  Keep existing ids and alternate spellings, including given-name-first aliases.
  Leave mononyms, titles and codenames in their usual form.

- **Schools:**
  - Millennium 27, Trinity 25, Gehenna 24, Hyakkiyako 18, Red Winter 13
  - Shanhaijing 9, SRT 8, Wild Hunt 8, Abydos 6, Arius 6, Valkyrie 4, Highlander
    4, Odyssey 2, Kronos 2
  - Rabu, a Trinity dropout
- **Outside the academies:** 7 General Student Council officers (the President
  among them), Plana, and 18 others: Kaiser's executives, Gematria, Decagrammaton,
  thieves, townsfolk and the like.
- **Homes:** every student has a private home, usually `room_<given name>` under
  her dorm. Canon exceptions: shared rooms at Wild Hunt, RABBIT's tents, Aris
  and Yuzu in the Game Development club room, Koyuki in the Self-Reflection
  Room, and hideouts for Rio, Kasumi and Wakamo.
- **Groups:** each student's page lists the groups she is in (`in`), with how
  involved she is: her school, her club or committee, her squad.
- **Workspaces:** each student's knowledge of places is her cards in
  `workspaces/<id>/wiki/concepts/`. Her weekly routine is the `## My usual week`
  section of her `MEMORY.md`.

## Conventions to keep

- Place names and aliases are unique across the world, and never equal a
  concept's title. Use "Gehenna Dining Hall", never "Dining Hall".
- Homes and hideouts have no `known`, and are never on a route between two other
  places.
- Who knows a page is said by groups (`known`); pages relate by `[[links]]` in
  their text, never by a `parent` outside the map.
- Summaries carry hours, locks and curfews, and never name a simulated student:
  the model would think she is there.
- A routine names at most five places by their exact world names. Places named
  in `MEMORY.md` take a character's "Places you know" slots first.
- Secrets live in the knowers' own wikis, never on a World Wiki page others can
  read. A few world pages (`false_president_accounts`, `millennium_expo_incident`,
  `staff_of_shaqed`) have no `known` at all: only characters with their own
  page of the same id know them.
- Canon wherever the game says something. Most dorm names, the rail line names,
  the D.U. Metro's operator and the overall layout of the map are invented to
  fill gaps. In-world pages state them plainly, without flags.
