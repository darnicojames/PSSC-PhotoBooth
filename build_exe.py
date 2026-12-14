import json
import os
import shutil
import sqlite3
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_ASSETS_DIR = os.path.join(ROOT_DIR, "build_assets")
STATIC_STAGE_DIR = os.path.join(BUILD_ASSETS_DIR, "static_stage")
DB_PATH = os.path.join(ROOT_DIR, "database", "photobooth.db")


def generate_icon_and_splash():
    logo_path = os.path.join(ROOT_DIR, "static", "img", "pssc_logo.png")
    ico_path = os.path.join(BUILD_ASSETS_DIR, "pssc_icon.ico")
    splash_path = os.path.join(BUILD_ASSETS_DIR, "splash.png")

    logo = Image.open(logo_path).convert("RGBA")
    logo.save(
        ico_path,
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )

    w, h = 560, 290
    splash = Image.new("RGBA", (w, h), (7, 22, 16, 255))
    draw = ImageDraw.Draw(splash)
    draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=16, outline=(212, 175, 55, 190), width=2)
    draw.rectangle([28, 18, w - 28, 21], fill=(212, 175, 55, 220))

    logo_thumb = logo.resize((104, 104), Image.Resampling.LANCZOS)
    splash.paste(logo_thumb, ((w - 104) // 2, 36), logo_thumb)

    try:
        font_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 24)
        font_sub = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 14)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    title = "PSSC PhotoBooth · Christmas Edition"
    sub = "Preparing templates, voice guides, and music library..."
    tb = draw.textbbox((0, 0), title, font=font_title)
    sb = draw.textbbox((0, 0), sub, font=font_sub)
    draw.text(((w - (tb[2] - tb[0])) // 2, 162), title, font=font_title, fill=(248, 250, 252, 255))
    draw.text(((w - (sb[2] - sb[0])) // 2, 206), sub, font=font_sub, fill=(253, 230, 138, 240))

    splash.convert("RGB").save(splash_path, "PNG")
    print(f"Generated {ico_path} and {splash_path}")


def export_seed_and_stage_assets():
    if os.path.exists(STATIC_STAGE_DIR):
        shutil.rmtree(STATIC_STAGE_DIR)
    os.makedirs(STATIC_STAGE_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    templates_rows = cur.execute(
        "SELECT name, filename, psd_path, preview_path, overlay_path, width, height, slots_json, created_at FROM templates ORDER BY id ASC"
    ).fetchall()
    templates_seed = []
    preview_files_needed = set()
    for r in templates_rows:
        prev_fn = r["preview_path"]
        over_fn = r["overlay_path"]
        if prev_fn:
            preview_files_needed.add(prev_fn)
        if over_fn:
            preview_files_needed.add(over_fn)
        templates_seed.append({
            "name": r["name"],
            "filename": r["filename"],
            "psd_path": r["psd_path"],
            "preview_path": prev_fn,
            "overlay_path": over_fn,
            "width": r["width"],
            "height": r["height"],
            "slots": json.loads(r["slots_json"]),
            "created_at": r["created_at"],
        })

    music_rows = cur.execute(
        "SELECT title, filename, source_url, source, playlist_name, is_active, created_at FROM music_library ORDER BY id ASC"
    ).fetchall()
    music_lib_src = os.path.join(ROOT_DIR, "audio", "music_library")
    music_seed = []
    for r in music_rows:
        fp = os.path.join(music_lib_src, r["filename"])
        if os.path.isfile(fp) and os.path.getsize(fp) >= 10000:
            music_seed.append({
                "title": r["title"],
                "filename": r["filename"],
                "source_url": r["source_url"],
                "source": r["source"],
                "playlist_name": r["playlist_name"],
                "is_active": int(r["is_active"] or 0),
                "created_at": r["created_at"],
            })

    if music_seed and not any(t["is_active"] for t in music_seed):
        music_seed[0]["is_active"] = 1

    cfg_rows = dict(cur.execute("SELECT key, value FROM config").fetchall())
    conn.close()

    seed_payload = {
        "selected_template_name": "Christmas - Red",
        "config": {
            "google_sheets_url": cfg_rows.get(
                "google_sheets_url",
                "https://script.google.com/macros/s/AKfycby96gUakyWyua2z7ItwOWDYBgNzvx6FHu9HthAN_O47yOTxMqFCQy2aWOyIZlZjtaz7/exec",
            ),
            "google_drive_url": cfg_rows.get(
                "google_drive_url",
                "https://drive.google.com/drive/folders/1hj7zImiRqLTjNGvHfk5N4EL5bkhk4Yvv",
            ),
            "autosave_enabled": "1",
            "cloud_enabled": "1",
            "queue_counter": "1",
            "volume_voice": cfg_rows.get("volume_voice", "2.0"),
            "volume_music": cfg_rows.get("volume_music", "0.7"),
            "volume_sfx": cfg_rows.get("volume_sfx", "1.75"),
        },
        "templates": templates_seed,
        "music_library": music_seed,
    }

    seed_file = os.path.join(BUILD_ASSETS_DIR, "bundle_seed.json")
    with open(seed_file, "w", encoding="utf-8") as f:
        json.dump(seed_payload, f, ensure_ascii=False, indent=2)

    # Copy core web UI
    for html_name in ("index.html", "viewfinder.html"):
        shutil.copy2(os.path.join(ROOT_DIR, "static", html_name), os.path.join(STATIC_STAGE_DIR, html_name))
    for sub in ("css", "js", "img"):
        shutil.copytree(os.path.join(ROOT_DIR, "static", sub), os.path.join(STATIC_STAGE_DIR, sub))

    # Copy voiceovers & SFX (excluding duplicate static/audio/music.mp3)
    stage_audio_dir = os.path.join(STATIC_STAGE_DIR, "audio")
    os.makedirs(stage_audio_dir, exist_ok=True)
    src_audio_dir = os.path.join(ROOT_DIR, "static", "audio")
    for fn in os.listdir(src_audio_dir):
        if fn.lower() == "music.mp3":
            continue
        src_fp = os.path.join(src_audio_dir, fn)
        if os.path.isfile(src_fp):
            shutil.copy2(src_fp, os.path.join(stage_audio_dir, fn))

    # Copy ONLY referenced template previews/overlays (skip orphaned PNGs, PSDs, sessions)
    stage_prev_dir = os.path.join(STATIC_STAGE_DIR, "previews")
    os.makedirs(stage_prev_dir, exist_ok=True)
    src_prev_dir = os.path.join(ROOT_DIR, "static", "previews")
    copied_prev = 0
    for fn in sorted(preview_files_needed):
        src_fp = os.path.join(src_prev_dir, fn)
        if os.path.isfile(src_fp):
            shutil.copy2(src_fp, os.path.join(stage_prev_dir, fn))
            copied_prev += 1

    print(
        f"Staged seed: {len(templates_seed)} templates ({copied_prev} preview/overlay PNGs), "
        f"{len(music_seed)} Christmas songs, {len(os.listdir(stage_audio_dir))} voice/SFX files"
    )


def main():
    os.makedirs(BUILD_ASSETS_DIR, exist_ok=True)
    generate_icon_and_splash()
    export_seed_and_stage_assets()
    spec_path = os.path.join(ROOT_DIR, "PSSC-PhotoBooth.spec")
    print("Running PyInstaller build...")
    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", spec_path],
        cwd=ROOT_DIR,
        check=True,
    )
    exe_path = os.path.join(ROOT_DIR, "dist", "PSSC-PhotoBooth.exe")
    if not os.path.isfile(exe_path):
        raise FileNotFoundError(f"Expected EXE not found at {exe_path}")
    size_mb = round(os.path.getsize(exe_path) / (1024 * 1024), 2)
    print(f"SUCCESS: Built {exe_path} ({size_mb} MB)")


if __name__ == "__main__":
    main()
