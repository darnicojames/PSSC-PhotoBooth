"""Regenerate the Christmas booth voiceovers with ElevenLabs.

    set ELEVENLABS_API_KEY=sk_...
    python tools/generate_voiceovers.py [--force]

Writes mp3s to static/audio/ with the filenames app.js expects. Existing clips
are skipped unless --force is passed. Voice/model/settings match the shipped set
(Jessica, eleven_v3 for prompts, eleven_multilingual_v2 for the short countdown).
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

import imageio_ffmpeg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "static", "audio")
VOICE_ID = "cgSgspJ2msm6clMCkdW9"  # Jessica
PROMPT_MODEL = "eleven_v3"
COUNTDOWN_MODEL = "eleven_multilingual_v2"
VOICE_SETTINGS = {
    "stability": 0.3,
    "similarity_boost": 0.75,
    "style": 0.68,
    "use_speaker_boost": True,
}

LINES = {
    "xmas_welcome_1.mp3": ("Ho ho ho! Merry Christmas! Come on in and let's make some holiday magic!", PROMPT_MODEL),
    "xmas_welcome_2.mp3": ("Season's greetings! Welcome to the Christmas booth! Big smiles and lots of sparkle!", PROMPT_MODEL),
    "xmas_welcome_3.mp3": ("Jingle all the way in! Grab your friends and let's capture merry memories!", PROMPT_MODEL),
    "xmas_photo2_1.mp3": ("Beautiful! Picture two! Bring on the Christmas cheer and your brightest smile!", PROMPT_MODEL),
    "xmas_photo2_2.mp3": ("Lovely shot! Next one coming up! Grab a prop and shine like a Christmas star!", PROMPT_MODEL),
    "xmas_photo2_3.mp3": ("Picture two, coming up! Laugh big, pose bold, and let the magic do the rest!", PROMPT_MODEL),
    "xmas_photo3_1.mp3": ("Last shot! Make it magical! Big smiles and a whole lot of Christmas spirit!", PROMPT_MODEL),
    "xmas_photo3_2.mp3": ("Final picture! Shine brighter than the tree and strike your merriest pose!", PROMPT_MODEL),
    "xmas_photo3_3.mp3": ("One last one! Don't be shy! Bring the holiday drama and your favorite pose!", PROMPT_MODEL),
    "xmas_countdown_1.mp3": ("Three, two, one — Merry Christmas!", COUNTDOWN_MODEL),
    "xmas_countdown_2.mp3": ("In three, two, one — say Christmas!", COUNTDOWN_MODEL),
    "xmas_complete_1.mp3": ("Sensational! Your Christmas keepsake is ready!", PROMPT_MODEL),
    "xmas_complete_2.mp3": ("Ho ho ho, picture perfect! Your holiday strip is ready to take home!", PROMPT_MODEL),
    "xmas_complete_3.mp3": ("Wonderful! Your Christmas photos are ready! Go make someone's day!", PROMPT_MODEL),
    "xmas_cancelled_1.mp3": ("Oops, that session wrapped up early. No worries, let's start again whenever you're ready!", PROMPT_MODEL),
    "xmas_cancelled_2.mp3": ("Session cancelled! But the holiday magic isn't going anywhere. Come back and try again!", PROMPT_MODEL),
}

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def synthesize(text, model, api_key, out_path):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128"
    body = json.dumps({
        "text": text,
        "model_id": model,
        "voice_settings": VOICE_SETTINGS,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    })
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    if len(data) < 2000:
        raise RuntimeError(f"ElevenLabs returned only {len(data)} bytes")
    with open(out_path, "wb") as f:
        f.write(data)


def normalize(src, dst):
    """Two-pass loudnorm to ~-19 LUFS without clipping the peaks."""
    probe = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", src, "-af",
         "loudnorm=I=-19:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", probe.stderr, re.S)
    if not match:
        raise RuntimeError("could not measure loudness")
    stats = json.loads(match.group(0))
    af = (
        "loudnorm=I=-19:TP=-2:LRA=11:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    subprocess.run(
        [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", src,
         "-af", af, "-ar", "44100", "-b:a", "128k", dst],
        check=True,
    )


def main():
    api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        print("ERROR: set ELEVENLABS_API_KEY first.")
        return 2

    force = "--force" in sys.argv
    os.makedirs(OUT_DIR, exist_ok=True)
    for filename, (text, model) in LINES.items():
        final_path = os.path.join(OUT_DIR, filename)
        if os.path.exists(final_path) and os.path.getsize(final_path) > 2000 and not force:
            print(f"skip {filename}")
            continue
        raw_path = os.path.join(OUT_DIR, f"_raw_{filename}")
        print(f"generate {filename}")
        synthesize(text, model, api_key, raw_path)
        normalize(raw_path, final_path)
        os.remove(raw_path)
        print(f"  saved {os.path.getsize(final_path) // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
