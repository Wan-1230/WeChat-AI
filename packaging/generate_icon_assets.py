from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(
    r"C:\Users\lzh\.codex\generated_images\01a2c506-ba0c-7f71-a9e4-e7d28b4ac2e8\exec-47b39d24-a4b6-4e52-9bb7-48cc95ba50ff.png"
)
ASSET_DIR = ROOT / "frontend" / "src" / "assets"
PUBLIC_DIR = ROOT / "frontend" / "public"


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

    image = Image.open(SOURCE).convert("RGBA")
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()
    if bbox is None:
        raise RuntimeError("图标源文件没有可见像素")

    image = image.crop(bbox)
    side = max(image.size)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.alpha_composite(image, ((side - image.width) // 2, (side - image.height) // 2))

    padding = int(side * 0.06)
    canvas = canvas.crop((padding, padding, side - padding, side - padding))
    canvas = canvas.resize((512, 512), Image.Resampling.LANCZOS)

    canvas.save(ASSET_DIR / "wechat-ai-mark.png", optimize=True)
    canvas.resize((64, 64), Image.Resampling.LANCZOS).save(
        PUBLIC_DIR / "wechat-ai-mark.png", optimize=True
    )
    canvas.save(
        ROOT / "wechat_ai_auto_reply.ico",
        sizes=[(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print("Generated wechat-ai-mark.png and wechat_ai_auto_reply.ico")


if __name__ == "__main__":
    main()
