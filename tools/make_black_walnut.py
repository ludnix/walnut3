#!/usr/bin/env python3
"""Generate the Black Walnut variant (dark, eastern black walnut tones) from the Walnut3 sources.

Reads  theme/ and userchrome/   (the light, honey-walnut theme)
Writes black-walnut/theme/ and black-walnut/userchrome/

Run from the repo root:  python3 tools/make_black_walnut.py
"""
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "black-walnut"

# Palette sampled from eastern black walnut: mid ~#5a3e31, darkest streaks ~#412b24,
# warm figure ~#785742. Surfaces are kept darker than the wood for readable text.
MAP = {
    # text
    "#2b1a05": "#efe2cf", "#1c1002": "#f6ecda", "#6b4a12": "#bfa58c", "#a8864a": "#8d7360",
    # accents
    "#e1991c": "#cf8528", "#c9770a": "#e39a3d", "#ffffff": "#ffffff",
    # lines / borders
    "#8a5a12": "#7a5846", "#b98a3e": "#5e4234", "#a67a30": "#6a4a3a", "#cfae6c": "#5c4333",
    # surfaces: list/base/subtle/raised
    "#f4e8c6": "#2f211a", "#f6ebcb": "#36261e", "#f9f0d8": "#3a2a22", "#eddcae": "#382820",
    "#f7edcf": "#2f211a", "#efe0b4": "#382820", "#eedcaa": "#34251d", "#f2dea8": "#4a3226",
    "#e8d095": "#55392c", "#e8cf92": "#5a3d2e",
    # sidebars / panels
    "#e6cf93": "#392922", "#ebd7a2": "#3a2a22", "#e9d7a6": "#3a2b22", "#f1e2b8": "#36261e",
    "#dcc386": "#3d2b22", "#d9bd80": "#44312a", "#c9a05a": "#2b1d16",
    # layout steps
    "#e6d09a": "#3a2a22", "#ddc27f": "#45322a", "#e9d6a3": "#3f2e25", "#cfa95c": "#4d382e",
    # frame / toolbar / tabs
    "#c79f59": "#35241b", "#c59b51": "#3f2b21", "#d3b37b": "#3b2a21", "#e8cf94": "#5a3d2e",
    # fields / hover / active
    "#fffaf0": "#4a362c", "#fbf3dc": "#4a362c", "#e1b968": "#5d4234", "#d9a13c": "#6d4a30",
}


def recolor(text):
    return re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: MAP.get(m.group(0).lower(), m.group(0)), text)


def main():
    (OUT / "theme" / "images").mkdir(parents=True, exist_ok=True)
    (OUT / "userchrome").mkdir(parents=True, exist_ok=True)

    # --- wood texture + icons
    wood = OUT / "theme" / "images" / "wood.png"
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/make_wood.py"), str(wood),
                    "--style", "walnut", "--light", "7E5740", "--mid", "4C3328",
                    "--dark", "1A100B", "--contrast", "0.9", "--seed", "11"], check=True)
    (OUT / "userchrome" / "black-walnut-wood.png").write_bytes(wood.read_bytes())
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/make_icon.py"), str(OUT / "theme/icon.png"),
                    "--wood", str(wood), "--frame", "2A1A10", "--letter", "E39A3D", "--shadow", "120A05"],
                   check=True, cwd=ROOT)

    # --- manifest
    m = json.loads((ROOT / "theme/manifest.json").read_text())
    m["name"] = "Black Walnut"
    m["description"] = "Dark eastern black walnut take on the Walnut3 theme."
    m["browser_specific_settings"]["gecko"]["id"] = "black-walnut@ludnix.local"
    m["theme"]["properties"]["color_scheme"] = "dark"
    m["theme"]["colors"] = {k: recolor(v) for k, v in m["theme"]["colors"].items()}
    (OUT / "theme" / "manifest.json").write_text(json.dumps(m, indent=2) + "\n")

    # --- userChrome
    css = recolor((ROOT / "userchrome/userChrome.css").read_text())
    css = css.replace("walnut3-wood.png", "black-walnut-wood.png")
    css = css.replace("Walnut3 userChrome.css — warm walnut/amber styling",
                      "Black Walnut userChrome.css — dark eastern black walnut styling")
    css = css.replace("copy this file and black-walnut-wood.png", "copy this file and black-walnut-wood.png")
    # Force Thunderbird's own dark tokens for anything we don't override explicitly.
    css = css.replace(":root, :host {", ":root, :host {\n  color-scheme: dark !important;", 1)
    # Gradients were white-on-light; make them subtle light-on-dark.
    css = re.sub(r"linear-gradient\(to bottom, rgba\(255,255,255,0\.55\)[^;]*\);",
                 "linear-gradient(to bottom, rgba(255,255,255,0.14), rgba(255,255,255,0.02) 55%, rgba(0,0,0,0.25));", css)
    css = re.sub(r"linear-gradient\(to bottom, rgba\(255,240,200,0\.8\)[^;]*\);",
                 "linear-gradient(to bottom, rgba(255,220,170,0.22), rgba(207,133,40,0.28));", css)
    css = css.replace("rgba(255,255,255,0.6)", "rgba(255,255,255,0.12)")
    css = css.replace("linear-gradient(to bottom, #d9bd80, #a67a30)", "linear-gradient(to bottom, #5e4234, #2b1d16)")
    css = css.replace("linear-gradient(to right, #d9bd80, #a67a30)", "linear-gradient(to right, #5e4234, #2b1d16)")
    css = css.replace("linear-gradient(to bottom, #44312a, #6a4a3a)", "linear-gradient(to bottom, #5e4234, #2b1d16)")
    css = css.replace("linear-gradient(to right, #44312a, #6a4a3a)", "linear-gradient(to right, #5e4234, #2b1d16)")
    (OUT / "userchrome" / "userChrome.css").write_text(css)

    # --- package
    xpi = OUT / "black-walnut.xpi"
    xpi.unlink(missing_ok=True)
    subprocess.run(["zip", "-qr", str(xpi), "."], cwd=OUT / "theme", check=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
