## Describe the voice in each character's clip

The game world is the folder this file sits two levels under (`tools/voices/` in it). All paths below are relative to the world folder.

### The clips
- There are 151 characters. Each has one Japanese voice clip from the game at `workspaces/<id>/voice/reference.wav`.
- Each clip is 3 to 15 seconds long and is one person speaking.
- `art-sources/voices/voices.json` has an entry for each clip under `voices.<id>`:
  - `ja` is what is said, in Japanese.
  - `en` is the wiki's English translation.

### What to write
Listen to each clip and describe how the voice sounds. The description will be used for two things:
- choosing the closest stock voice from a text-to-speech library;
- steering that voice, as a short cue spoken before the line (for example `[slightly low voice with a raspy texture] ...`).

So describe the sound itself, not who the character is:
- pitch and how much it moves;
- age impression (child, young teen, older teen, young adult, adult);
- texture (clear, breathy, husky, raspy, nasal, thin, full, smoky);
- energy and pace;
- register (polite, blunt, sleepy, bratty, cool, motherly).

**Listen, don't recall.** You may know these characters from Blue Archive. Do not describe them from what you know of their personality, and do not describe them from the transcript. Describe only what the audio sounds like. If two clips sound alike, say so, even if the characters are very different.

**If you can't hear audio:** if you cannot actually listen to audio files in this environment, stop and say so. Do not write descriptions from spectrograms, file names, lore or the text.

### Calibration
A person has already matched three of these by ear. These are the style cues that worked:
- **kazusa-kyouyama:** "slightly low voice with a raspy texture". In their own words: 声音稍微低沉且沙沙的质感.
- **hina-sorasaki:** "calm, low, flat".
- **momoi-saiba:** "very high, bright anime girl voice".

Start with these three clips, plus these five:
- `rin-nanagami`
- `kisaki-ryuuge`
- `seia-yurizono`
- `tsurugi-kenzaki`
- `aris-tendou`

Check that your descriptions of the three agree with the cues above. Then go on to all 151.

### Output
Write `art-sources/voices/descriptions.json` as one JSON object with one entry per id, sorted by id:

```json
{
  "kazusa-kyouyama": {
    "description": "Two or three plain sentences on how the voice sounds.",
    "cue": "a short English style cue, at most 10 words, like the calibration ones",
    "age": "child | young teen | older teen | young adult | adult",
    "pitch": "very low | low | slightly low | middle | slightly high | high | very high",
    "texture": ["one to three words"],
    "unsure": "empty, or why the clip is hard to judge (music, effects, whispering, very short)"
  }
}
```

Writing rules:
- Make each cue specific to that voice. A cue that would fit half the cast, such as "cute anime girl", says nothing. Say what sets this voice apart.
- Plain words only.
- Write the file as you go, so the work survives an interruption.
- Change nothing else in the folder, and do not commit.

When you are done, report:
- how many clips you described;
- which ones are marked `unsure`;
- any clips that sound so alike you couldn't tell them apart.
