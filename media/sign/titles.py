"""One picture clock for both editions, with readable titles above the action."""
from functools import lru_cache
from pathlib import Path
from PIL import ImageDraw, ImageFont
from alarm import alarm, release
from deadline import ruler
from design import DARK, GOLD, WHITE, ease, font, gradient

# start, cut, English label and finding, Traditional Chinese label and finding
TITLES = [
    (0, 2.5, "LINE-07    /    BUDGET ON HOLD    ·    SIMULATION", "",
     "LINE-07   /   封裝產線預算暫緩   ·   模擬提案", ""),
    (3.64, 6.45, "TAIWAN    /    FIRST LOT DUE 5 FEB", "", "臺灣   /   首批交期 2 月 5 日", ""),
    (7.6, 9.23, "PROCESS REVISION C", "", "製程 C 版", ""),
    (9.23, 10.6, "POWER    /    SHIFT LIMITS", "", "電力   /   工時上限", ""),
    (10.6, 12.2, "DELIVERY DUE 5 FEB", "", "2 月 5 日交付", ""),
    (12.2, 14.23, "BUYER CONSENT    /    PROCESS REVISION", "", "客戶同意哪一版製程？", ""),
    (14.23, 16.4, "COMPLIANCE GAP    /    BUYER TERMS", "No approval on file for C.",
     "合規缺口   /   客戶條款", "尚無客戶同意 C 版的佐證"),
    (16.4, 19, "WATER TEST    /    ORIGINAL DEADLINE 31 JAN", "4 Feb needs an extension.",
     "水回收測試   /   原期限 1 月 31 日", "2 月 4 日測試須展延"),
    (19, 21.57, "LINE-07    /    TWD MILLIONS", "Upper cost estimate",
     "LINE-07   /   單位：新臺幣百萬元", "預估成本上限"),
    (21.57, 24.5, "COST ESTIMATE    /    TWD MILLIONS", "NT$50m lower. Same gap.",
     "成本上限   /   單位：新臺幣百萬元", "下修五千萬，仍缺同意佐證"),
    (24.5, 28.52, "XBRL    /    REPORTED FACT", "Entity. Date. Currency.",
     "XBRL   /   申報數據", "申報主體、基準日、幣別"),
    (28.52, 31.5, "ASSUMPTION    /    0.01% OF GROUP ASSETS", "NT$710m fits. Check funding.",
     "規劃假設   /   合併資產的 0.01%", "7.1 億在上限內，資金另審"),
    (31.5, 35.88, "LEAN    /    ELIGIBILITY BEFORE COST", "Two blocked. One pending.",
     "Lean   /   先看資格，再比成本", "兩案受阻，一案待確認"),
    (35.88, 37.21, "14 DEC    /    NEW BUYER RECORD", "", "12 月 14 日   /   客戶新回覆", ""),
    (37.21, 39.8, "REV C ACCEPTED    /    MODELED CHECKS", "Only the partner qualifies.",
     "客戶同意 C 版   /   模型檢核結果", "只有協力方案符合條件"),
    (39.8, 42.04, "WATER TEST    /    PLANNED FOR 4 FEB", "Deadline extended to 10 Feb",
     "水回收測試   /   預計 2 月 4 日", "期限展延至 2 月 10 日"),
    (42.04, 44.04, "20 DEC    /    EXTENSION EVIDENCE WITHDRAWN", "Recheck one date. 71 stand.",
     "12 月 20 日   /   展延佐證已撤回", "重審期限，另 71 項不變"),
    (44.04, 46.84, "WATER TEST    /    NEW EVIDENCE", "Recheck 10 Feb.",
     "水回收測試   /   取得新佐證", "重新核對 2 月 10 日的期限"),
    (46.84, 48.4, "AUDIT TRAIL    /    21 DEC    /    NEW EVIDENCE", "10 Feb confirmed. Consent stands.",
     "稽核紀錄   /   12 月 21 日新佐證", "確認 2 月 10 日，同意仍有效"),
    (48.4, 52.58, "DECISION    /    PARTNER BUDGET ONLY", "",
     "決定   /   核准協力方案預算", ""),
    (52.58, 55, "STARTING WORK NEEDS SEPARATE APPROVAL", "", "開工仍須另行核准", ""),
]


@lru_cache(80)
def typeface(px, face):
    if "CJK" not in face:
        return font(px, face)
    path = Path("/usr/share/fonts/opentype/noto") / (face + ".ttc")
    return ImageFont.truetype(path, px, index=3)


def overlay(im, t, zh=False):
    im = release(alarm(im, t, zh), t)
    w, h = im.size
    tall = h > w
    draw = ImageDraw.Draw(im)
    sans = "NotoSansCJK-Bold" if zh else "NotoSans-Bold"
    serif = "NotoSerifCJK-Bold" if zh else "NotoSerif-Bold"

    def line(text, x, y, px, color=WHITE, face=sans, center=False):
        scale = min(1, .885*w/typeface(px, face).getlength(text))
        f = typeface(int(px*scale), face)
        pos = round(w*x), round(h*y)
        anchor = "mm" if center else "lm"
        a, b, c, d = draw.textbbox(pos, text, font=f, anchor=anchor)
        if a < w*.035 or c > w*.965 or b < 0 or d > .78*h:
            raise ValueError((text, a, b, c, d))
        draw.text(pos, text, fill=color, font=f, anchor=anchor)

    for start, end, *pair in TITLES:
        if start <= t < end:
            label, finding = pair[2:] if zh else pair[:2]
            progress = ease((t-start)/.33)
            depth = (.265 if tall else .209) if finding else (.158 if tall else .132)
            band = round(h*depth)
            im.paste(DARK, (0, 0, w, band), gradient(w, band))
            x = .057 - (1-progress)*.01
            if finding:
                line(label, x, .062 if tall else .04, 46 if tall else 40, GOLD)
                line(finding, x, (.125 if tall else .104)+.015*(1-progress),
                     71 if tall else 61, WHITE, serif)
            else:
                line(label, x, .076 if tall else .057, 50 if tall else 45)
            ruler(im, t, zh, lambda px: typeface(px, sans))
            return im
    if t >= 55:
        line("World Standards Engine", .5, .473+.015*(1-ease((t-55.32)/.59)),
             90, WHITE, "NotoSerif-Bold", True)
    if t > 55.45:
        lift = .014*(1-ease((t-55.45)/.55))
        if zh:
            line("合規有憑據，決策有底氣。", .5, (.568 if tall else .608)+lift,
                 72 if tall else 67, GOLD, "NotoSansCJK-Bold", True)
        else:
            for text, y in ([("Compliance you can trace.", .56), ("Decisions you can defend.", .614)]
                            if tall else [("Compliance you can trace. Decisions you can defend.", .607)]):
                line(text, .5, y+lift, 68 if tall else 59, GOLD, "NotoSans-Regular", True)
    return im
