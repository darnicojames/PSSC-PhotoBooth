# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [
    ("build_assets/bundle_seed.json", "."),
    ("build_assets/pssc_icon.ico", "."),
    ("build_assets/static_stage", "static"),
    ("audio/music_library", "audio/music_library"),
]
binaries = []
hiddenimports = [
    "flask",
    "jinja2",
    "werkzeug",
    "PIL",
    "PIL.Image",
    "PIL.ImageDraw",
    "PIL.ImageEnhance",
    "PIL.ImageOps",
    "PIL.ImageFilter",
    "qrcode",
    "psd_tools",
    "aggdraw",
    "screeninfo",
    "database",
    "psd_parser",
    "app",
]

for pkg in ("webview", "pythonnet", "clr_loader"):
    p_datas, p_bins, p_hidden = collect_all(pkg)
    datas += p_datas
    binaries += p_bins
    hiddenimports += p_hidden

excludes = [
    "cv2",
    "scipy",
    "pandas",
    "matplotlib",
    "sklearn",
    "torch",
    "IPython",
    "jupyter",
    "notebook",
    "PyQt5",
    "PyQt6",
    "PySide6",
    "playwright",
    "selenium",
    "openpyxl",
    "docx",
    "pptx",
    "lxml",
    "spotdl",
    "yt_dlp",
    "edge_tts",
    "pymongo",
    "redis",
    "fastapi",
    "uvicorn",
    "starlette",
    "sounddevice",
    "pyvirtualcam",
    "mutagen",
    "pytest",
]

a = Analysis(
    ["desktop_app.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

splash = Splash(
    "build_assets/splash.png",
    binaries=a.binaries,
    datas=a.datas,
    text_pos=None,
    text_size=12,
    minify_script=True,
    always_on_top=True,
)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    splash,
    splash.binaries,
    [],
    name="PSSC-PhotoBooth",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=["build_assets/pssc_icon.ico"],
)
