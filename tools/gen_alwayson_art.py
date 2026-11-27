#!/usr/bin/env python3
"""Generate Book 4 artwork locally with SDXL-Turbo on the GB10 GPU.

Deterministic: fixed seeds. No network beyond the one-time model download.
Outputs: design/alwayson-hero.png, design/alwayson-loop.png,
         design/alwayson-control.png (1024px PNGs).
"""
import torch
from diffusers import AutoPipelineForText2Image
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "design"
MODEL = "stabilityai/sdxl-turbo"

STYLE = "dark navy tech illustration, cinematic rim light, clean vector-like shapes, no text, no words, no letters, no watermark"

JOBS = [
    ("alwayson-hero.png",
     f"book cover art: a luminous 24-hour clock face drawn as a circuit loop, "
     f"a small robot agent walking along the glowing loop, a large gentle human hand "
     f"reaching in approving one bright node on the loop, server racks faint in background, {STYLE}",
     7),
    ("alwayson-loop.png",
     "circular day-night cycle, sun and moon gears orbiting a glowing core, "
     "tiny robot fixing gears along the circle, recursion arrows, deep blue "
     "background, cyan and gold, flat vector style, no text, no letters",
     99),
    ("alwayson-control.png",
     f"control room art: human operator silhouette at a desk facing a wall of monitors showing "
     f"agent activity graphs and a big red kill-switch button glowing, one robot assistant "
     f"beside the desk, warm desk lamp against dark blue room, {STYLE}",
     42),
]

def main():
    pipe = AutoPipelineForText2Image.from_pretrained(
        MODEL, torch_dtype=torch.float16, variant="fp16").to("cuda")
    for name, prompt, seed in JOBS:
        img = pipe(prompt=prompt, num_inference_steps=4, guidance_scale=0.0,
                   height=1024, width=1024,
                   generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        p = OUT / name
        img.save(p)
        print(f"wrote {p} {img.size}")

if __name__ == "__main__":
    main()
