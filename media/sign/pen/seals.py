"""Make the two fictional LINE-07 seal impressions for the return camera."""
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont

# Unused control slots in the local atlas. No issued seal or signature data.
def impression(letters, inverse):
    tile = Image.new('L', (192, 160))
    stamp = ImageDraw.Draw(tile)
    edge = (18, 2, 173, 157)
    stamp.rounded_rectangle(edge, 6, outline=255, width=7, fill=255 if inverse else 0)
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 68, index=3)
    # Read down the right column, then the left.
    for i, letter in enumerate(letters):
        x, y = 131 - 70 * (i // 2), 45 + 70 * (i % 2)
        a,b,c,d = stamp.textbbox((0,0), letter, font=font)
        stamp.text((x-(a+c)//2, y-(b+d)//2), letter, font=font,
                   fill=0 if inverse else 255, stroke_width=1)
    # Paper tooth leaves a few pinholes in the red ink. Constant in paper space.
    rng = Random(7)
    for _ in range(315):
        stamp.point((rng.randrange(18,174), rng.randrange(2,158)), 0)
    return tile.tobytes()


if __name__ == '__main__':
    atlas = Path('fonts/atlas.bin')
    if atlas.stat().st_size != 256*8 + 128*192*160:
        raise ValueError('Check the atlas dimensions before placing the seals.')
    with atlas.open('r+b') as file:
        file.seek(256*8 + 192*160)
        file.write(impression('七號產線', False))
        file.write(impression('莫里斯印', True))
