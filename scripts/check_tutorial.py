#!/usr/bin/env python3
"""Local regression check for the hosted tutorial page.

Confirms both locales have 11 steps, the old placeholder notes are gone,
every tutorial image loads, and Korean step 6 shows the lossless lens-menu
crop. Requires Pillow and NumPy. Pass --source for original pixel comparison. Exits 1 when a check fails.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from html.parser import HTMLParser
from pathlib import Path

import numpy as np
from PIL import Image

# Inclusive source bounds of the four lens buttons, then converted to a slice.
CROP_X0, CROP_Y0 = 690, 156
CROP_X1, CROP_Y1 = 2106, 522
KO_LENS = "../assets/tutorial/ko-lens-menu.png"
ASSET_SHA256 = "81e66da26d5a2c0e37f595e5e597aa5009764ddc66830e1c100d38b512f98f55"
PLACEHOLDER_NOTES = (
    "pending-note",
    "step-image",
    "Screenshots pending",
    "스크린샷 준비 중",
    "스크린샷이 추가됩니다",
    "Screenshot:",
    "스크린샷:",
)
# Opaque ink inside 광각, 일반, 줌, 셀피 on the cropped asset.
LABEL_PIXELS = {
    "광각": (152, 285, (0, 0, 0)),
    "일반": (553, 288, (25, 141, 250)),
    "줌": (877, 287, (0, 0, 0)),
    "셀피": (1247, 285, (0, 0, 0)),
}


class TutorialParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.lang: str | None = None
        self.lang_depth: int | None = None
        self.step: dict | None = None
        self.step_depth: int | None = None
        self.number_depth: int | None = None
        self.steps = {"en": [], "ko": []}
        self.images: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.depth += 1
        ad = {key: value or "" for key, value in attrs}
        classes = set(ad.get("class", "").split())
        element_id = ad.get("id", "")
        if tag == "div" and element_id in ("lang-en", "lang-ko"):
            self.lang = element_id.removeprefix("lang-")
            self.lang_depth = self.depth
        if tag == "div" and "tutorial-step" in classes and self.lang:
            self.step = {"number": "", "imgs": []}
            self.step_depth = self.depth
            self.steps[self.lang].append(self.step)
        if tag == "div" and "step-number" in classes and self.step is not None:
            self.number_depth = self.depth
        if tag == "img":
            src = ad.get("src", "")
            self.images.append(src)
            if self.step is not None:
                self.step["imgs"].append(src)

    def handle_endtag(self, tag: str) -> None:
        if self.number_depth == self.depth:
            self.number_depth = None
        if self.step_depth == self.depth:
            self.step = None
            self.step_depth = None
        if self.lang_depth == self.depth:
            self.lang = None
            self.lang_depth = None
        self.depth -= 1

    def handle_data(self, data: str) -> None:
        if self.number_depth is not None and self.step is not None:
            self.step["number"] += data.strip()


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def check(root: Path, source_png: Path | None) -> list[str]:
    errors: list[str] = []
    html_path = root / "html" / "tutorial.html"
    if not html_path.is_file():
        return [f"missing {html_path}"]
    text = html_path.read_text(encoding="utf-8")
    for note in PLACEHOLDER_NOTES:
        if note in text:
            fail(errors, f"placeholder note still present: {note}")

    parser = TutorialParser()
    parser.feed(text)
    for lang in ("en", "ko"):
        numbers = [step["number"] for step in parser.steps[lang]]
        if numbers != [str(n) for n in range(1, 12)]:
            fail(errors, f"{lang} steps are {numbers}, expected 1..11")

    en_step6 = next((s for s in parser.steps["en"] if s["number"] == "6"), None)
    ko_step6 = next((s for s in parser.steps["ko"] if s["number"] == "6"), None)
    if en_step6 is None:
        fail(errors, "English step 6 is missing")
    elif en_step6["imgs"]:
        fail(errors, f"English step 6 has an image with no real capture: {en_step6['imgs']}")
    if ko_step6 is None:
        fail(errors, "Korean step 6 is missing")
    elif ko_step6["imgs"] != [KO_LENS]:
        fail(errors, f"Korean step 6 image is {ko_step6['imgs']}, expected {[KO_LENS]}")

    html_dir = html_path.parent
    seen: set[str] = set()
    for src in parser.images:
        if src in seen:
            continue
        seen.add(src)
        path = (html_dir / src).resolve()
        if not path.is_file():
            fail(errors, f"image missing: {src}")
            continue
        try:
            with Image.open(path) as image:
                image.load()
                if image.size[0] < 1 or image.size[1] < 1:
                    fail(errors, f"image has no pixels: {src}")
        except Exception as exc:  # noqa: BLE001 — report any decoder failure
            fail(errors, f"image does not load: {src} ({exc})")

    asset = (html_dir / KO_LENS).resolve()
    if asset.is_file():
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()
        if digest != ASSET_SHA256:
            fail(errors, f"ko-lens-menu.png sha256 is {digest}")
        with Image.open(asset) as image:
            if image.format != "PNG" or image.mode != "RGBA":
                fail(errors, f"Korean lens menu is {image.format} {image.mode}, expected PNG RGBA")
            if image.size != (CROP_X1 - CROP_X0, CROP_Y1 - CROP_Y0):
                fail(errors, f"Korean lens menu size is {image.size}")
            asset_px = np.asarray(image)
        for name, (x, y, rgb) in LABEL_PIXELS.items():
            pixel = tuple(int(v) for v in asset_px[y, x])
            if pixel != (*rgb, 255):
                fail(errors, f"Korean label {name} pixel at {(x, y)} is {pixel}")
        width = asset_px.shape[1]
        height = asset_px.shape[0]
        for corner in ((0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1)):
            if int(asset_px[corner[1], corner[0], 3]) != 0:
                fail(errors, f"corner {corner} is not transparent")
        if source_png is not None and not source_png.is_file():
            fail(errors, f"source capture missing: {source_png}")
        elif source_png is not None:
            with Image.open(source_png) as source:
                source_px = np.asarray(source.convert("RGB"))
            crop = source_px[CROP_Y0:CROP_Y1, CROP_X0:CROP_X1]
            opaque = asset_px[:, :, 3] == 255
            changed = int(np.any(asset_px[:, :, :3][opaque] != crop[opaque], axis=1).sum()) if opaque.any() else 0
            if changed:
                fail(errors, f"Korean lens menu changed {changed} original pixels")
    elif ko_step6 and ko_step6["imgs"] == [KO_LENS]:
        fail(errors, f"Korean lens menu file missing: {asset}")

    return errors


def main() -> int:
    script_root = Path(__file__).resolve().parents[1]
    argp = argparse.ArgumentParser()
    argp.add_argument("--root", type=Path, default=script_root)
    argp.add_argument("--source", type=Path, help="Optional original screenshot for pixel comparison")
    args = argp.parse_args()
    errors = check(args.root.resolve(), args.source)
    if errors:
        for message in errors:
            print(f"FAIL {message}")
        return 1
    print(
        "PASS 11 steps in en and ko, no placeholder notes, "
        "images load, Korean lens menu matches the verified asset"
        + (" and original capture" if args.source else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
