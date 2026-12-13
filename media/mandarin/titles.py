"""Traditional Chinese lettering for the locked LINE-07 edit."""
from functools import lru_cache
from pathlib import Path

from PIL import ImageDraw, ImageFont
from design import DARK, GOLD, WHITE, ease, font, gradient

# start (inclusive), end (exclusive), running label, finding
TITLES = [
    (0, 2.5, "LINE-07   /   封裝產線預算該簽嗎？  ·  模擬提案", ""),
    (3.64, 6.45, "臺灣   /   LINE-07", ""),
    (7.6, 9.23, "材料   /   製程", ""),
    (9.23, 10.6, "電力   /   人員", ""),
    (10.6, 12.2, "交付海外客戶", ""),
    (12.2, 14.23, "LINE-07   /   客戶同意哪一版？", ""),
    (14.23, 16.4, "合規缺口   /   製程版本", "尚無客戶同意 C 版的佐證"),
    (16.4, 19, "水回收   /   原期限 1 月 31 日", "2 月 4 日測試，須展延期限"),
    (19, 21.57, "LINE-07   /   單位：新臺幣百萬元", "預估成本上限"),
    (21.57, 24.5, "成本上限   /   單位：新臺幣百萬元", "估價降低，仍缺同意佐證"),
    (24.5, 28.52, "XBRL   /   申報數據", "申報主體、基準日、幣別"),
    (28.52, 31.5, "規劃假設   /   合併資產的 0.01%", "成本設上限，資金另審"),
    (31.5, 35.88, "Lean   /   規則模型", "先看資格，再比成本與速度"),
    (35.88, 37.21, "12 月 14 日   /   客戶新回覆", ""),
    (37.21, 39.8, "客戶同意 C 版   /   模型檢核結果", "只有協力方案符合條件"),
    (39.8, 42.04, "12 月 20 日   /   水回收測試", "展延紀錄：2 月 10 日"),
    (42.04, 45.95, "2 月 4 日測試   /   展延佐證已撤回", "期限須重審，客戶同意仍有據"),
    (45.95, 48.4, "LINE-07   /   審查歷程", "保留 12 月 14 日的審查紀錄"),
    (48.4, 52.58, "LINE-07   /   目前無符合條件的方案", "暫緩簽核，待補展延佐證"),
    (52.58, 55, "最終決定權在人手上", ""),
]


@lru_cache(48)
def typeface(px, face):
    path = Path("/usr/share/fonts/opentype/noto") / (face + ".ttc")
    return ImageFont.truetype(path, px, index=3)  # Traditional Chinese


def overlay(im, t):
    w, h = im.size
    tall = h > w
    draw = ImageDraw.Draw(im)

    def line(text, x, y, px, color=WHITE, face="NotoSansCJK-Bold", center=False):
        face_at = font if face == "NotoSerif-Bold" else typeface
        scale = min(1, .89*w/face_at(px, face).getlength(text))
        f = face_at(int(px*scale), face)
        pos = round(w*x), round(h*y)
        anchor = "mm" if center else "lm"
        a, b, c, d = draw.textbbox(pos, text, font=f, anchor=anchor)
        if a < w*.035 or c > w*.965 or b < 0 or d > .78*h:
            raise ValueError((text, a, b, c, d))
        draw.text(pos, text, fill=color, font=f, anchor=anchor)

    for start, end, label, finding in TITLES:
        if start <= t < end:
            progress = ease((t-start)/.33)
            depth = (.265 if tall else .209) if finding else (.158 if tall else .132)
            band = round(h*depth)
            im.paste(DARK, (0, 0, w, band), gradient(w, band))
            x = .057 - (1-progress)*.01
            if finding:
                line(label, x, .062 if tall else .04, 45 if tall else 37, GOLD)
                line(finding, x, (.125 if tall else .104)+.015*(1-progress),
                     69 if tall else 58, WHITE, "NotoSerifCJK-Bold")
            else:
                line(label, x, .076 if tall else .057, 50 if tall else 45)
            return im
    if t >= 55:
        line("World Standards Engine", .5, .473+.015*(1-ease((t-55.32)/.59)),
             90, WHITE, "NotoSerif-Bold", True)
    if t > 55.53:
        lift = .014*(1-ease((t-55.53)/.55))
        for text, y in ([("承諾之前，先確認", .559), ("哪些條件缺一不可。", .610)]
                        if tall else [("承諾之前，先確認哪些條件缺一不可。", .605)]):
            line(text, .5, y+lift, 66 if tall else 56, GOLD, "NotoSansCJK-Regular", True)
    return im
