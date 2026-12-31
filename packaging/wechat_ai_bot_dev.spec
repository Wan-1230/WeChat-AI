from pathlib import Path

from PyInstaller.utils.hooks import collect_all


ROOT = Path(SPEC).resolve().parents[1]
icon = ROOT / "wechat_ai_auto_reply.ico"

rapid_datas, rapid_binaries, rapid_hidden = collect_all("rapidocr_onnxruntime")
onnx_datas, onnx_binaries, onnx_hidden = collect_all("onnxruntime")

analysis = Analysis(
    [str(ROOT / "wechat_ai_bot_dev.py")],
    pathex=[str(ROOT)],
    binaries=rapid_binaries + onnx_binaries,
    datas=rapid_datas + onnx_datas,
    hiddenimports=rapid_hidden + onnx_hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    [],
    name="wechat_ai_bot_dev",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(icon),
)
