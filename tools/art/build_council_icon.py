"""Rebuild the EU4-scale council button with resvg-py and Pillow."""
import io
import os
from pathlib import Path

import resvg_py
from PIL import Image

art = Path(__file__).resolve().parent
mod = art.parents[1] / 'kogi_shogunate'
steam_game = Path.home() / 'Library/Application Support/Steam/steamapps/common/Europa Universalis IV'
game = Path(os.environ.get('EU4_GAME_DIR', steam_game)).expanduser()
with Image.open(game / 'gfx/interface/menubar_floating_strip.dds') as atlas:
    width, height = atlas.width // 10, atlas.height
    assert (width, height) == (41, 40)
    button = atlas.crop((2 * width, 0, 3 * width, height)).convert('RGBA')

png = resvg_py.svg_to_bytes(svg_string=(art / 'kgi_council.svg').read_text(),
                            width=8 * width, height=8 * height)
with Image.open(io.BytesIO(png)) as face:
    button.alpha_composite(face.convert('RGBA').resize(button.size, Image.Resampling.LANCZOS))
button.save(mod / 'gfx/interface/kgi_council.dds')
