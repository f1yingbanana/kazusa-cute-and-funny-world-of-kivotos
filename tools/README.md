# Tools that built Kivotos

These scripts built this world's art, voices and lore from
[bluearchive.wiki](https://bluearchive.wiki) (CC BY-SA 4.0). They are written
for that wiki's pages and for this cast, so they live with the world and not in
Kazusa. Kazusa never reads this folder; a player can ignore it.

What a world needs (sticker, portrait, backdrop and voice files) and how to
build them from any source is Kazusa's guide: the `kazusa` skill's
`references/importing.md`. This file is how Kivotos did it.

| Folder    | What it builds                                    | Working material it keeps         |
| --------- | ------------------------------------------------- | --------------------------------- |
| `art/`    | Stickers, portraits, backdrops                    | `art-sources/portraits/`, `art-sources/backdrops/` |
| `voices/` | Each character's recording and ElevenLabs voice   | `art-sources/voices/`             |
| `story/`  | The lore update (World Wiki and character wikis) | `story-sources/` (read its README) |
| `vectors/` | The World Wiki's shipped search vectors         | none                              |

`art-sources/` and `story-sources/` are git-ignored: plans, labels and picks by
hand live there, on the machine that made them. Downloads are cached outside
git too, so a re-run fetches only what is missing:

- `.cache/art/`: backdrop originals (`backdrops.mjs`'s default).
- `~/.cache/kazusa-art/`: portrait and sticker originals, about 7 GB (pass
  `--cache ~/.cache/kazusa-art`).
- `.cache/voices/`: voice clips, ElevenLabs tries, the speaker models and the
  Python venv.
- `~/.cache/kazusa-wiki/`: the wiki's 8,881 articles and the lore update's
  working folder.

## Setup

Run every command from the world folder.

```sh
npm --prefix tools install          # sharp and vitest
npm --prefix tools test             # the art tools and the voice-line parser
python3 -m venv .cache/voices/venv
.cache/voices/venv/bin/pip install -r tools/voices/requirements.txt
```

The voice tools also need `ffmpeg` and `ffprobe`. The two speaker models go in
`.cache/voices/models/`, from sherpa-onnx's `speaker-recongition-models`
release: `3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx` and
`3dspeaker_speech_eres2netv2_sv_zh-cn_16k-common.onnx`.

Every tool reads the wiki through its API (`https://bluearchive.wiki/w`).
Fandom's file host answers scripts with a bot check (403): don't get around it.
Put a file you need from Fandom into the cache by hand and re-run.

## Stickers and portraits

One plan per character, `art-sources/portraits/<id>.json`:
`{ id, wiki, crop: "face", height, source, sets: [{ id, outfit, series, files, box? }] }`.
A set is one outfit's expression series on the wiki (`Airi_00.png`, `Airi_01.png`, ...);
`height` (cm) comes from the character's page and sizes their portraits.

1. **Stickers**: `node tools/art/stickers.mjs stage <plan> <dir>` crops one
   face square per set from where the expressions differ and writes a numbered
   contact sheet. Name the stickers by eye, then
   `node tools/art/stickers.mjs place <labels.json>`.
2. **Portraits**: `node tools/art/portraits.mjs stage <plan> workspaces/<id> <dir> --cache ~/.cache/kazusa-art`
   cuts each picture the way its sticker was cut and names it by the match.
   Look at every set it flags (pictures far from their stickers outside the
   face: often another outfit's series), then
   `node tools/art/portraits.mjs place <dir>/stage.json`.
3. **Pack** them (below).

Picks by hand, kept for re-runs:

- `_exceptions.json`: wiki names that differ from the id (Aris is `Arisu`).
- `_names-by-hand.json`: pictures named by eye where measure can't match them
  (Otogi, Iroha, Misaki).
- `_placement-by-hand.json`: scales for figures that aren't standing and floors
  where something reaches below the shoes. `place` keeps them.
- `_without-portrait.json`: stickers with no portrait, and why.

Check each outfit's clothes against its sticker before placing: the match
looks at the face only, so a series of other clothes can pass.

**The 2026-11 run.** 4,642 of 4,769 stickers have a portrait (97.3%), every
character in their usual clothes, about 0.9 GB before packing. Every portrait is scaled
0.8 × 1920 ÷ its canvas height, keeps the canvas bottom, and is drawn as tall as
the character is (8.11 px/cm × height ÷ floor-to-eyes). Twenty seated,
kneeling or crouched outfits have a scale set by hand, three a floor. Missing:
pictures the wiki lacks in that outfit's series, looks too alike to tell apart,
and two outfits whose stickers were cut from other art.

### Packing

`place` writes whole pictures. The looks of an outfit differ only in the face,
so Kazusa keeps one of them whole and a patch for each other, and cuts the
stickers from those. From a checkout of Kazusa:

```sh
node scripts/picture.mjs pack <this folder>/workspaces/<id>
```

It took the portraits and stickers from 1,040 MB to 109 on 2026-12-25. A sticker
that isn't the same as its cut keeps its file: 220 do, for a painted background,
a prop, or no portrait. Run `pack` before each release; packing what is packed
changes nothing.

`stage` names portraits by their sticker files, so to stage a packed character
again, `place` their stickers first.

## Backdrops

From the wiki's `Category:Background_images`:

```sh
node tools/art/backdrops.mjs stage <dir> --wiki https://bluearchive.wiki/w --category Category:Background_images
node tools/art/backdrops.mjs place art-sources/backdrops/labels.json <dir>/index.json .
node tools/art/backdrops.mjs assign art-sources/backdrops/places.json .
node tools/art/backdrops.mjs check .
```

`labels.json` groups pictures into sets named by eye from the contact sheets
(`day`, `night`, a state); `places.json` gives each place its set, with why.
1,363 files in the category, 1,042 used, in 528 sets (361 with more than one
time of day, 75 with states), about 130 MB. `check` lists places naming a set
that doesn't exist; fix the place or add the set.

## Voices

Two steps: a recording of each character from the wiki, then an ElevenLabs
library voice that sounds like it.

**Recordings.** `node tools/voices/voices.mjs fetch .` takes each character's
`Gachaget` line (the self-introduction: long and in their usual voice) from
their `<Name>/audio` page and writes `art-sources/voices/voices.json` with the
words in Japanese and English. `node tools/voices/voices.mjs lines . <id>`
lists a page's lines, longest first. `_by-hand.json` overrides the wiki:

- `{ line, why }`: another line. Used when the Gachaget is under 5 s, or isn't
  how they talk (Tsurugi's is a cackle: `Lobby_1` swings from manic to
  flustered, which is her).
- `{ wiki, file, why }`: a file from elsewhere.
- `{ none: why }`: nobody voices them (25 NPCs and Sensei).

Pick a longer line in a natural voice: judge by the subtitles, and skip sung,
flustered, sound-effect and bracketed-thought lines. Then
`node tools/voices/voices.mjs place art-sources/voices/voices.json .` writes
`workspaces/<id>/voice/reference.wav` (mono 16-bit) and `voice.json`'s
`recording`. 151 of 180 characters have one. Aoi, Ayumu and Momoka have clips
only on Fandom.

**ElevenLabs voices.** `.cache/voices/venv/bin/python -I tools/voices/voice-match.py`
with the key in `~/.config/kazusa/elevenlabs.key`:

1. `library`, then `embed .`: the library's free Japanese young and
   middle-aged female voices, and an embedding of every preview and recording.
2. Describe every clip by ear: give `voices/describe-prompt.md` to an agent that
   can hear audio (Gemini did, through Antigravity). It writes
   `art-sources/voices/descriptions.json`: a description, a short English cue,
   age and pitch per character. Its pitch labels agreed with measured pitch
   (rank correlation 0.85).
3. `auto .`: per character, a shortlist by speaker similarity and by fit, each
   saying their own line, then the heard cue on the best two. Tries go to
   `elevenlabs-runs.json`, the pick to `elevenlabs.json`.
4. `steer .`: library voices sit lower than game voices, so a pick a semitone
   or more off gets pitch words before its cue ("very high-pitched voice, much
   higher than normal" moved pitch most). Then `rescore .`.
5. `page . <out>`: a listening page with the clip, the pick, the pick without
   its cue, the heard cue and the next best. Mark each and copy the verdicts.
6. Write the chosen option into `elevenlabs.json` with `"by": "ear"`, then
   `assign art-sources/voices/elevenlabs.json .` writes each `voice.json`.

`auto`, `steer` and `rescore` change only picks marked `"by": "auto"`, so a pick
chosen by ear stays. Fit is speaker similarity less 0.05 × the gaps in pitch
(semitones), range and brightness. It is measured from the mean of everything
embedded, so after adding voices or clips, `rescore` before comparing old and
new numbers. As of 2026-12-15 all 151 picks were chosen by ear.

## Story

The lore update of 2026-11 and 12: wiki pages to transcript bundles, digests,
writers' tasks, and the checks run on what they wrote (`lint.mjs`, `kept.py`,
`dashes.py`, `notation.py`). How they fit together, and the decisions, are in
`story-sources/README.md`. `lint.mjs` and `footprint.mjs` load Kazusa's own
code: from `$KAZUSA`, else a `kazusa` checkout beside this world's folder.

## Search vectors

`shared/memory-vectors.sqlite` holds every World Wiki passage's vector from
Kazusa's default memory search model (`openai/text-embedding-3-small`, whichever
provider serves it), so a new world searches its wiki by meaning from the
first turn. Kazusa reads it beneath a world's own vectors and never writes it;
passages a world adds or edits are embedded as usual. Characters' own wikis
are left out: about 40,000 passages, 250 MB.

Before each release, check how much of the wiki it covers:

```sh
node --experimental-transform-types tools/vectors/vectors.mjs --check
```

It fails below 95% (`--min <percent>` to change that). It doesn't need to be
rebuilt for every edit: vectors are keyed by a passage's text, so the file
keeps covering every passage that didn't change, and a world embeds the few
that did in the background. A rebuild adds a new 51 MB copy to the repo's
history, so rebuild only when the check fails, as after a big lore update:

```sh
node --experimental-transform-types tools/vectors/vectors.mjs \
  --from <a world>/.state/kazusa/memory-vectors.sqlite ...
```

A rebuild reuses the file's own vectors, and `--from` adds any played world's
cache. Passages none has are embedded with `EMBEDDINGS_API_KEY` (an OpenAI key,
or another OpenAI-compatible host's with `EMBEDDINGS_BASE_URL`); without one
they are left out and each world embeds them itself. Both commands load
Kazusa's own code: from `--kazusa <checkout>`, else `$KAZUSA`, else a `kazusa`
checkout beside this world's folder. The file uses 64 KB pages (6.6 KB a
passage, about 51 MB for 8,162), and is written whole with its rows in hash
order, so a rebuild of unchanged pages gives the same bytes.
