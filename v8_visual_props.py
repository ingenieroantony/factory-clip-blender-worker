"""Motor v8.0 — 4x Supersampled 1:1 Visual Icons, 3D Evidence Inserts (Newspaper/Contract/Phone) & Micro-Reactions.

Brings 10/10 info-visual precision directly inside our 3D Poly Haven Blender worlds:
- 16 crisp illustrated icons (house_rent, money_bag, brain_ai, contract, chart_up, chart_down, lock,
  magnifying_glass, clock, globe, warning, phone_alert, gold_bar, briefcase, server_chip, gavel)
- Dynamic 3D Evidence Inserts: Newspaper ('THE DAILY CHRONICLE'), Red-Stamped Contract ('SOLD'/'DENIED'/'CLASSIFIED'),
  or Glowing Smartphone Alert Card
- Character Micro-Reactions: idea_bulb, sweat_drops, anger_vein, money_aura
"""

import math
import os
import tempfile
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

from puppet_2d_rig import _make_2d_plane


def _load_font(size: int):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make_icon_prop_plane(scene, name: str, icon_type: str, loc=(1.15, 1.4, 1.85), scale: float = 1.05):
    """Spawn a crisp 4x supersampled floating 1:1 visual icon with pop-in bounce!"""
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (15, 23, 42, 255)
    white = (248, 250, 252, 255)
    gold = (250, 204, 21, 255)
    green = (34, 197, 94, 255)
    red = (239, 68, 68, 255)
    cyan = (56, 189, 248, 255)
    amber = (245, 158, 11, 255)

    # Soft glowing badge backing circle so every icon pops against dark OR bright 3D worlds!
    d.ellipse([28, 28, S - 28, S - 28], fill=(15, 23, 42, 220), outline=gold, width=16)

    it = (icon_type or "money_bag").strip().lower()
    if it == "house_rent":
        d.polygon([(256, 105), (405, 235), (107, 235)], fill=red, outline=ink, width=12)
        d.rectangle([142, 230, 370, 395], fill=white, outline=ink, width=12)
        d.rectangle([222, 295, 290, 395], fill=amber, outline=ink, width=10)
        fnt = _load_font(44)
        d.text((166, 242), "RENT", fill=red, font=fnt)
    elif it == "money_bag":
        d.ellipse([128, 185, 384, 415], fill=green, outline=ink, width=14)
        d.polygon([(190, 120), (322, 120), (288, 195), (224, 195)], fill=green, outline=ink, width=12)
        d.rectangle([196, 175, 316, 205], fill=gold, outline=ink, width=8)
        d.text((212, 225), "$", fill=gold, font=_load_font(145))
    elif it == "brain_ai":
        d.ellipse([115, 145, 275, 345], fill=(236, 72, 153, 255), outline=ink, width=12)
        d.ellipse([235, 145, 395, 345], fill=(236, 72, 153, 255), outline=ink, width=12)
        for nx, ny in ((185, 210), (325, 210), (256, 270), (210, 300), (305, 300)):
            d.ellipse([nx - 18, ny - 18, nx + 18, ny + 18], fill=cyan, outline=white, width=5)
    elif it == "chart_up":
        d.rectangle([120, 310, 175, 385], fill=green, outline=ink, width=8)
        d.rectangle([200, 245, 255, 385], fill=green, outline=ink, width=8)
        d.rectangle([280, 175, 335, 385], fill=green, outline=ink, width=8)
        d.line([(125, 275), (225, 210), (355, 118)], fill=gold, width=18)
        d.polygon([(385, 102), (320, 108), (358, 165)], fill=gold)
    elif it == "chart_down":
        d.rectangle([120, 155, 175, 385], fill=red, outline=ink, width=8)
        d.rectangle([200, 225, 255, 385], fill=red, outline=ink, width=8)
        d.rectangle([280, 295, 335, 385], fill=red, outline=ink, width=8)
        d.line([(125, 130), (235, 205), (365, 330)], fill=red, width=18)
        d.polygon([(392, 355), (376, 288), (325, 338)], fill=red)
    elif it == "lock":
        d.arc([168, 105, 344, 285], start=180, end=360, fill=white, width=28)
        d.rounded_rectangle([140, 215, 372, 400], radius=28, fill=gold, outline=ink, width=14)
        d.ellipse([232, 275, 280, 323], fill=ink)
        d.rectangle([246, 315, 266, 362], fill=ink)
    elif it == "warning":
        d.polygon([(256, 98), (412, 388), (100, 388)], fill=gold, outline=ink, width=16)
        d.rectangle([238, 190, 274, 305], fill=ink)
        d.ellipse([236, 324, 276, 364], fill=ink)
    elif it == "clock":
        d.ellipse([110, 110, 402, 402], fill=white, outline=ink, width=16)
        d.line([(256, 256), (256, 155)], fill=ink, width=18)
        d.line([(256, 256), (340, 285)], fill=red, width=14)
        d.ellipse([240, 240, 272, 272], fill=ink)
    elif it == "server_chip":
        d.rounded_rectangle([155, 155, 357, 357], radius=24, fill=cyan, outline=ink, width=14)
        d.text((206, 210), "AI", fill=ink, font=_load_font(96))
        for k in range(4):
            off = 185 + k * 46
            d.rectangle([105, off, 155, off + 18], fill=gold)
            d.rectangle([357, off, 407, off + 18], fill=gold)
    elif it == "contract":
        d.rounded_rectangle([145, 105, 367, 405], radius=18, fill=white, outline=ink, width=12)
        for ly in (165, 210, 255, 300):
            d.rectangle([180, ly, 332, ly + 14], fill=(100, 116, 139, 255))
        d.ellipse([268, 312, 348, 392], fill=red, outline=ink, width=8)
    elif it == "magnifying_glass":
        d.ellipse([125, 120, 325, 320], fill=cyan, outline=ink, width=18)
        d.line([(295, 295), (395, 395)], fill=amber, width=30)
    elif it == "gold_bar":
        d.polygon([(130, 335), (382, 335), (342, 200), (170, 200)], fill=gold, outline=ink, width=14)
        d.text((196, 236), "24K", fill=ink, font=_load_font(68))
    elif it == "gavel":
        d.rounded_rectangle([135, 130, 310, 225], radius=18, fill=amber, outline=ink, width=12)
        d.line([(235, 225), (365, 375)], fill=amber, width=28)
        d.rectangle([120, 355, 310, 395], fill=red, outline=ink, width=10)
    elif it == "phone_alert":
        d.rounded_rectangle([168, 95, 344, 415], radius=32, fill=ink, outline=white, width=10)
        d.rounded_rectangle([186, 125, 326, 375], radius=14, fill=cyan)
        d.ellipse([268, 90, 365, 187], fill=red, outline=white, width=8)
        d.text((302, 108), "!", fill=white, font=_load_font(68))
    else:  # globe / briefcase
        d.ellipse([115, 115, 397, 397], fill=cyan, outline=ink, width=14)
        d.ellipse([185, 115, 327, 397], outline=ink, width=10)
        d.line([(115, 256), (397, 256)], fill=ink, width=10)

    tmp = os.path.join(tempfile.gettempdir(), f"v8_icon_{name}_{it}.png")
    im.resize((256, 256), Image.Resampling.LANCZOS).save(tmp)
    obj = _make_2d_plane(scene, f"Icon_{name}", tmp, w=scale, h=scale, pivot_y_frac=0.5, loc=loc, emission=0.45)
    return obj


def make_evidence_card_plane(scene, name: str, card_type: str = "newspaper", headline: str = "BREAKING NEWS", stamp: str = "CLASSIFIED", loc=(0.0, 1.6, 2.05)):
    """Dynamic 3D Evidence Insert (MagnatesMedia / Brew style): Newspaper, Stamped Contract, or Phone Alert!"""
    W, H = 768, 512
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (15, 23, 42, 255)
    red = (220, 38, 38, 255)
    paper = (245, 240, 225, 255)
    white = (248, 250, 252, 255)
    hl = (headline or "BREAKING NEWS").upper()[:28].strip()
    st = (stamp or "CLASSIFIED").upper()[:14].strip()

    ct = (card_type or "newspaper").strip().lower()
    if ct == "contract":
        d.rounded_rectangle([32, 24, W - 32, H - 24], radius=20, fill=white, outline=ink, width=14)
        d.text((76, 56), "CONFIDENTIAL FILE", fill=ink, font=_load_font(44))
        d.line([(72, 118), (W - 72, 118)], fill=ink, width=6)
        d.text((76, 148), hl[:22], fill=ink, font=_load_font(46))
        for ly in (230, 275, 320, 365):
            d.rectangle([76, ly, W - 110, ly + 16], fill=(148, 163, 184, 255))
        # Dramatic red stamp box!
        d.rounded_rectangle([240, 260, W - 64, 380], radius=16, fill=(254, 226, 226, 235), outline=red, width=14)
        d.text((268, 286), st, fill=red, font=_load_font(58))
    elif ct == "phone":
        d.rounded_rectangle([140, 20, W - 140, H - 20], radius=44, fill=ink, outline=(148, 163, 184, 255), width=12)
        d.rounded_rectangle([168, 58, W - 168, H - 58], radius=24, fill=(30, 41, 59, 255))
        d.rounded_rectangle([196, 120, W - 196, 340], radius=22, fill=red)
        d.text((222, 145), "ALERT", fill=(254, 240, 138, 255), font=_load_font(44))
        d.text((222, 212), hl[:16], fill=white, font=_load_font(42))
        d.text((222, 272), st, fill=white, font=_load_font(38))
    else:  # newspaper
        d.rounded_rectangle([20, 20, W - 20, H - 20], radius=14, fill=paper, outline=ink, width=14)
        d.rectangle([42, 42, W - 42, 118], fill=ink)
        d.text((135, 58), "THE DAILY CHRONICLE", fill=paper, font=_load_font(44))
        d.text((54, 150), hl[:20], fill=red, font=_load_font(52))
        d.line([(48, 226), (W - 48, 226)], fill=ink, width=6)
        for ly in (254, 294, 334, 374, 414):
            d.rectangle([54, ly, 430, ly + 16], fill=(71, 85, 105, 255))
        d.rounded_rectangle([464, 250, W - 54, 435], radius=12, fill=(30, 41, 59, 255), outline=ink, width=8)
        d.text((494, 315), st[:10], fill=(250, 204, 21, 255), font=_load_font(46))

    tmp = os.path.join(tempfile.gettempdir(), f"v8_evid_{name}.png")
    im.resize((512, 340), Image.Resampling.LANCZOS).save(tmp)
    obj = _make_2d_plane(scene, f"Evid_{name}", tmp, w=2.15, h=1.42, pivot_y_frac=0.5, loc=loc, emission=0.40)
    obj.rotation_euler = (0.0, math.radians(-5.0), 0.0)
    return obj


def make_micro_reaction_plane(scene, name: str, reaction: str = "idea_bulb", loc=(0.0, 0.8, 2.35)):
    """Comic micro-reaction floating above a character's head (idea_bulb, sweat_drops, anger_vein, money_eyes)."""
    S = 256
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (15, 23, 42, 255)
    r = (reaction or "idea_bulb").strip().lower()
    if r == "idea_bulb":
        d.ellipse([64, 36, 192, 164], fill=(250, 204, 21, 255), outline=ink, width=10)
        d.rectangle([98, 160, 158, 204], fill=(148, 163, 184, 255), outline=ink, width=8)
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            d.line([(128 + math.cos(rad) * 80, 100 + math.sin(rad) * 80), (128 + math.cos(rad) * 112, 100 + math.sin(rad) * 112)], fill=(250, 204, 21, 255), width=9)
    elif r == "sweat_drops":
        for ox, oy, sc in ((76, 60, 1.0), (156, 110, 0.85)):
            d.ellipse([ox - 24 * sc, oy, ox + 24 * sc, oy + 54 * sc], fill=(56, 189, 248, 255), outline=ink, width=8)
    elif r == "anger_vein":
        red = (239, 68, 68, 255)
        d.arc([40, 40, 120, 120], start=0, end=90, fill=red, width=14)
        d.arc([136, 40, 216, 120], start=90, end=180, fill=red, width=14)
        d.arc([40, 136, 120, 216], start=270, end=360, fill=red, width=14)
        d.arc([136, 136, 216, 216], start=180, end=270, fill=red, width=14)
    else:  # money_eyes / $$$
        d.text((38, 48), "$$$", fill=(34, 197, 94, 255), font=_load_font(104))

    tmp = os.path.join(tempfile.gettempdir(), f"v8_react_{name}_{r}.png")
    im.save(tmp)
    return _make_2d_plane(scene, f"React_{name}", tmp, w=0.58, h=0.58, pivot_y_frac=0.5, loc=loc, emission=0.55)
