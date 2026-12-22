#!/usr/bin/env python3
"""The world's scene music, `shared/music/`: original tracks made with ElevenLabs.

  python3 tools/music/music.py            make what is missing, then master it
  python3 tools/music/music.py cozy/2     only these, by <folder>/<number>

Raw takes stay in `.cache/music/`, so mastering again costs nothing; delete one
to have it made again (a paid request). Key: ~/.config/kazusa/elevenlabs.key.
When each folder fits is `shared/music/music.json`, edited by hand.
"""
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, OUT = os.path.join(ROOT, ".cache/music"), os.path.join(ROOT, "shared/music")

STYLE = "Instrumental background music for a bright Japanese school-life visual novel game. No vocals. Even dynamics that sit under dialogue, with a clear short intro and a natural ending. "
MOODS = {
 "everyday": ["Light bouncy daytime tune, soft synth plucks, clean electric guitar, claps and a round bass, 112 BPM, sunny and unhurried.",
              "Cheerful city-morning tune, marimba, muted guitar and light breakbeat, 118 BPM, optimistic and airy.",
              "Easygoing after-school tune, electric piano, warm bass, brushed drums and a whistle-like synth lead, 100 BPM."],
 "banter": ["Playful bouncy tune, slap bass, toy piano, cheeky clarinet and finger snaps, 124 BPM, friendly teasing.",
            "Quirky chiptune-tinged funk, square-wave lead answering a wah guitar, 116 BPM, dry humour.",
            "Light swing with vibraphone, upright bass, brushes and a cheeky muted trumpet, 132 BPM, bickering for fun."],
 "mischief": ["Sneaky comedy tune, pizzicato strings, bassoon and woodblock, tiptoeing, 104 BPM, someone up to no good.",
              "Smug villainess comedy waltz, harpsichord, tuba and plucked strings, 140 BPM, a plan that will surely fail."],
 "chaos": ["Frantic slapstick tune, racing xylophone, galloping snare, squealing synths and brass stabs, 172 BPM, everything going wrong at once."],
 "cozy": ["Warm slow lo-fi tune, felt piano, nylon guitar and soft vinyl drums, 78 BPM, tea and cake with friends.",
          "Relaxed bossa nova, nylon guitar, soft flute and shaker, 88 BPM, lazy afternoon."],
 "tender": ["Soft heartfelt piano with light strings, 70 BPM, a sincere quiet confession of trust."],
 "sad": ["Melancholy solo piano joined by cello, 62 BPM, loneliness after someone leaves."],
 "tense": ["Low uneasy pulse, muted synth bass, ticking percussion and thin high strings, 96 BPM, something is about to go wrong."],
 "battle": ["Fast driving electronic rock action track, distorted guitar, breakbeats and heroic synth lead, 160 BPM."],
 "mystery": ["Curious eerie tune, celesta, bass clarinet, soft clock ticks and reverbed plucks, 90 BPM, investigating something strange."],
 "triumph": ["Bright swelling celebration tune, brass, strings, snare rolls and sparkling synths, 128 BPM, a real win."],
 "night": ["Quiet sparse late-night tune, distant electric piano, soft pads and slow deep bass, 66 BPM, empty streets and sleepiness."],
}
HOOK = "Instrumental. No intro and no fade-in: the full, instantly recognisable hook hits at the very first moment, at full volume. Wildly over-serious, for comic effect. "
JOKES = {
 "boss-battle": "Final boss battle: screaming Latin-style choir on ah vowels, blast beats, church organ and shredding guitar in D minor, 180 BPM.",
 "horror": "Horror film stab: shrieking dissonant violins stabbing repeatedly, then low growling drones.",
 "funeral": "Gothic funeral dirge: enormous slow minor-key pipe organ chords and a tolling church bell.",
 "love-theme": "Sultry 1980s romance: passionate wailing saxophone solo over slow electric piano and gated drums.",
 "wedding": "Grand original wedding processional: blazing church organ and trumpets in C major with pealing bells.",
 "spy-thriller": "1960s spy film: slinky surf guitar riff, bongos and stabbing brass in E minor.",
 "war-epic": "War epic: thunderous taiko and marching snares with full brass and roaring low strings in C minor.",
 "victory": "Blaring victory fanfare: trumpets, timpani, cymbal crashes and a cheering crowd.",
 "tragedy": "Operatic tragedy: a sobbing solo violin over a huge swelling minor-key string orchestra.",
}
LENGTH, JOKE_LENGTH = 90_000, 12_000
# A joke is a little louder than the music it cuts into.
LOUDNESS, JOKE_LOUDNESS = -16, -13


def make(prompt, ms, raw):
    with open(os.path.expanduser("~/.config/kazusa/elevenlabs.key")) as f:
        key = f.read().strip()
    body = {"prompt": prompt, "music_length_ms": ms, "model_id": "music_v1"}
    request = urllib.request.Request(
        "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128",
        data=json.dumps(body).encode(),
        headers={"xi-api-key": key, "content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            data = response.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code}: {e.read()[:300].decode('utf8', 'replace')}")
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    with open(raw, "wb") as f:
        f.write(data)


# The silence a take opens with would be heard as the music being late.
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB"


def master(raw, out, loudness):
    run = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", raw]
    heard = subprocess.run(
        [*run, "-af", f"{TRIM},ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    ).stderr
    gain = loudness - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", heard)[-1])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(
        [*run, "-af", f"{TRIM},volume={gain:.1f}dB,alimiter=limit=0.9:level=0",
         "-map_metadata", "-1", "-vn", "-b:a", "128k", out],
        capture_output=True, check=True,
    )


def track(name, prompt, ms, loudness):
    raw, out = f"{RAW}/{name}.mp3", f"{OUT}/{name}.mp3"
    if not os.path.exists(raw):
        make(prompt, ms, raw)
    master(raw, out, loudness)
    print(name, f"{os.path.getsize(out) / 1e6:.2f} MB", flush=True)


jobs = [
    (f"{mood}/{i}", STYLE + prompt, LENGTH, LOUDNESS)
    for mood, prompts in MOODS.items()
    for i, prompt in enumerate(prompts, 1)
] + [(f"{name}/1", HOOK + prompt, JOKE_LENGTH, JOKE_LOUDNESS) for name, prompt in JOKES.items()]
only = set(sys.argv[1:])
with cf.ThreadPoolExecutor(3) as pool:
    list(pool.map(lambda job: track(*job), [j for j in jobs if not only or j[0] in only]))
