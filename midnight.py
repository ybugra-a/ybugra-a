import base64
import io
import math
import random
import re

from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path("assets/svg")
random.seed(86)

# ==========================================
# SILVER RAIN V4 — MIDNIGHT INK
# ==========================================

COLORS = {
    "#10141a": "#060912",
    "#596675": "#293652",
    "#edf1f6": "#E8EAF0",
    "#bdc9d8": "#A7BBDC",
    "#8895a5": "#8795AD",
    "#242c35": "#101A30",
    "#53606e": "#263B61",
    "#899bad": "#5275A3",
    "#bccada": "#91ADD7",
    "#eef4ff": "#E8EAF0",
}

RED = "#A51D38"
DARK_RED = "#591323"
SILVER = "#A7BBDC"

CSS = """
<style>

.avatar-ascii {
    opacity: 0;
    animation: asciiMode 18s infinite;
}

.avatar-original {
    animation: originalMode 18s infinite;
}

@keyframes asciiMode {
    0%, 72%, 94%, 100% { opacity: 0; }
    74%, 91% { opacity: 1; }
}

@keyframes originalMode {
    0%, 72%, 94%, 100% { opacity: 1; }
    74%, 91% { opacity: 0; }
}

.flower {
    transform-box: fill-box;
    transform-origin: bottom center;
    animation: sway 8s ease-in-out infinite;
}

@keyframes sway {
    0%, 100% { transform: rotate(-1.5deg); }
    50% { transform: rotate(2deg); }
}

.stitch {
    stroke-dasharray: 55;
    stroke-dashoffset: 55;
    animation: sew 1.2s ease forwards;
}

@keyframes sew {
    to { stroke-dashoffset: 0; }
}

.halo {
    transform-box: fill-box;
    transform-origin: center;
    animation: haloFloat 9s ease-in-out infinite;
}

@keyframes haloFloat {
    0%,100% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
}

.wave {
    transform-box: fill-box;
    transform-origin: center;
    animation: waveform 2.4s ease-in-out infinite;
}

@keyframes waveform {
    0%,100% { transform: scaleY(.3); }
    50% { transform: scaleY(1); }
}

@media (prefers-reduced-motion: reduce) {
    * { animation: none !important; }
    .avatar-ascii { opacity: 0; }
    .avatar-original { opacity: 1; }
    .stitch { stroke-dashoffset: 0; }
}

</style>
"""


def read(name):
    return (ROOT / f"{name}.svg").read_text(
        encoding="utf-8"
    )


def write(name, svg):
    (ROOT / f"{name}.svg").write_text(
        svg, encoding="utf-8"
    )


def append(svg, content):
    before, after = svg.rsplit("</svg>", 1)
    return before + content + "</svg>" + after


def png_data(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)

    return (
        "data:image/png;base64,"
        + base64.b64encode(
            buffer.getvalue()
        ).decode()
    )


# ==========================================
# THEME
# ==========================================

for file in ROOT.glob("*.svg"):
    svg = file.read_text(encoding="utf-8")

    for old, new in COLORS.items():
        svg = svg.replace(old, new)

    svg = append(svg, CSS)

    file.write_text(svg, encoding="utf-8")


# ==========================================
# ASCII AVATAR
# ==========================================

def ascii_avatar(avatar):
    avatar = ImageOps.fit(
        avatar.convert("L"),
        (48, 30)
    )

    avatar = ImageOps.autocontrast(avatar)

    characters = " .:-=+*#%@"

    output = [
        '<g class="avatar-ascii">',
        '<rect x="0" y="0" width="300" '
        'height="300" fill="#020308"/>'
    ]

    for y in range(30):
        row = ""

        for x in range(48):
            value = avatar.getpixel((x, y))
            index = int(value / 255 * 9)
            row += characters[index]

        output.append(
            f'<text x="3" y="{y*9.8+10}" '
            'xml:space="preserve" '
            'textLength="294" '
            'lengthAdjust="spacingAndGlyphs" '
            'style="font-family:monospace;'
            'font-size:10px;fill:#A7BBDC">'
            f'{row}</text>'
        )

    output.append("</g>")

    return "".join(output)


# ==========================================
# PIXEL ART HIGANBANA
# ==========================================

def spider_lily():
    im = Image.new(
        "RGBA", (100, 82),
        (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(im)

    palette = [
        "#501127",
        "#78162D",
        "#A51D38",
        "#CB2B44",
        "#E34755",
        "#FF7880"
    ]

    # Stem

    draw.line(
        [(51, 80), (49, 62), (50, 43)],
        fill="#344A45",
        width=2
    )

    draw.line(
        [(49, 70), (48, 57), (49, 44)],
        fill="#537060"
    )

    # Petals

    for i in range(15):
        angle = i * math.tau / 15
        points = []

        for j in range(24):
            t = j / 23
            radius = 4 + 29 * t

            a = angle + 1.45 * math.sin(t * 2.3)

            x = 50 + math.cos(a) * radius
            y = (
                36
                + math.sin(a) * radius * 0.67
                - 9 * t
            )

            points.append((round(x), round(y)))

        draw.line(
            points,
            fill=palette[1 + i % 3],
            width=3
        )

        draw.line(
            points[5:],
            fill=palette[3 + i % 2],
            width=1
        )

    # Fine filaments

    for i in range(30):
        angle = i * math.tau / 30

        radius = random.randint(31, 45)

        points = []

        for j in range(21):
            t = j / 20

            a = angle + 0.45 * t

            x = 50 + math.cos(a) * radius * t

            y = (
                36
                + math.sin(a) * radius * t * 0.58
                - 8 * t
            )

            points.append((round(x), round(y)))

        draw.line(
            points,
            fill=palette[2 + i % 3]
        )

        draw.point(points[-1], fill=palette[5])

    # Center

    draw.ellipse(
        (46, 32, 54, 40),
        fill="#8B1730"
    )

    draw.point((50, 35), fill="#FF7880")

    return png_data(im)


hero = read("hero")

avatar_match = re.search(
    r'<image\b[^>]*xlink:href="'
    r'(data:image/[^;]+;base64,[^"]+)"[^>]*/>',
    hero,
    re.DOTALL
)

if not avatar_match:
    raise ValueError("Avatar missing from hero.svg")

avatar_uri = avatar_match.group(1)

avatar_bytes = base64.b64decode(
    avatar_uri.split(",", 1)[1]
)

avatar_image = Image.open(io.BytesIO(avatar_bytes))

ascii_layer = ascii_avatar(avatar_image)

hero = hero.replace(
    avatar_match.group(0),
    '<g class="avatar-original">'
    + avatar_match.group(0)
    + '</g>'
    + ascii_layer,
    1
)

# Replace V3 ASCII rain with Higanbana

flower = f"""
<g class="flower">
    <image
        x="945"
        y="4"
        width="213"
        height="175"
        style="image-rendering:pixelated"
        xlink:href="{spider_lily()}"
    />
</g>

<text
    x="35"
    y="307"
    style="font-family:monospace;
           font-weight:bold;
           font-size:20px;
           fill:#E34755;
           stroke:#020308;
           stroke-width:3;
           paint-order:stroke">
    XIII
</text>
"""

hero, replaced = re.subn(
    r'<svg x="930".*?</svg>',
    lambda match: flower,
    hero,
    count=1,
    flags=re.DOTALL
)

if not replaced:
    raise ValueError("V3 hero structure has changed")

write("hero", hero)


# ==========================================
# XIII STITCHES
# ==========================================

profile = read("profile")

stitches = [
    '<g opacity=".9">'
]

for i in range(13):
    x = 956 + i * 15
    y = 74 + i * 6

    offset = random.randint(-3, 3)

    stitches.append(
        f'<path d="M{x-5} {y+9} '
        f'Q{x} {y+offset} {x+7} {y-10}" '
        f'stroke="{RED}" '
        'stroke-width="3" '
        'stroke-linecap="round" '
        'fill="none" '
        'class="stitch" '
        f'style="animation-delay:{i*0.1}s"/>'
    )

stitches.append("</g>")

profile = append(profile, "".join(stitches))

write("profile", profile)


# ==========================================
# THE FOOL
# ==========================================

education = read("education")

tarot = """
<g transform="translate(1070 58)"
   opacity=".7">

    <rect
        x="0" y="0"
        width="78" height="104"
        rx="4"
        stroke="#50688D"
        stroke-width="1.5"
        fill="none"
    />

    <rect
        x="5" y="5"
        width="68" height="94"
        stroke="#293652"
        fill="none"
    />

    <text x="34" y="23"
          style="font-size:15px;
                 font-family:serif;
                 fill:#A7BBDC">0</text>

    <path
        d="M39 29 L44 48 L62 54
           L44 59 L39 79 L34 59
           L16 54 L34 48 Z"
        fill="none"
        stroke="#A7BBDC"
        stroke-width="1.2"
    />

    <circle
        cx="39" cy="54"
        r="14"
        fill="none"
        stroke="#50688D"
    />

    <circle
        cx="39" cy="54"
        r="3"
        fill="#A7BBDC"
    />

</g>
"""

write("education", append(education, tarot))


# ==========================================
# BROKEN HALO / IV
# ==========================================

activity = read("activity")

halo = """
<g class="halo" opacity=".45">

    <ellipse
        cx="1085"
        cy="55"
        rx="43"
        ry="12"
        fill="none"
        stroke="#A7BBDC"
        stroke-width="2"
        stroke-dasharray="115 16 61 14"
        transform="rotate(-14 1085 55)"
    />

    <text x="1077" y="84"
          style="font-family:serif;
                 font-size:19px;
                 fill:#A7BBDC">IV</text>

</g>
"""

write("activity", append(activity, halo))


# ==========================================
# TK / WAVEFORM
# ==========================================

languages = read("languages")

wave = []

for i in range(35):
    height = random.randint(5, 29)
    x = 777 + i * 7

    wave.append(
        f'<rect x="{x}" '
        f'y="{35-height/2}" '
        f'width="3" height="{height}" '
        f'fill="{SILVER}" opacity=".65" '
        'class="wave" '
        f'style="animation-delay:-{i*0.11}s"/>'
    )

write(
    "languages",
    append(languages, "".join(wave))
)


# ==========================================
# PIXEL CITY
# ==========================================

def city():
    W, H = 600, 200

    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)

    # Midnight sky

    for y in range(H):
        t = min(y / 160, 1)

        color = (
            int(3 + 18*t),
            int(6 + 27*t),
            int(18 + 42*t)
        )

        d.line((0, y, W, y), fill=color)

    # Crescent moon

    d.ellipse(
        (407, 15, 439, 47),
        fill="#A7BBDC"
    )

    d.ellipse(
        (414, 10, 445, 42),
        fill="#080F24"
    )

    # Clouds

    for _ in range(65):
        x = random.randint(-50, W)
        y = random.randint(8, 78)

        length = random.randint(18, 110)

        d.rectangle(
            (x, y, x+length, y+2),
            fill=random.choice([
                "#0B152D",
                "#0D1933",
                "#101D37"
            ])
        )

    # Building layers

    layers = [
        (70, 123, 9, 25, "#142340"),
        (93, 150, 18, 40, "#0C172E"),
        (122, 184, 27, 67, "#060D20")
    ]

    for low, high, min_w, max_w, color in layers:
        x = -8

        while x < W:
            width = random.randint(min_w, max_w)
            top = random.randint(low, high)

            d.rectangle(
                (x, top, x+width, H),
                fill=color
            )

            d.line(
                (x, top, x+width, top),
                fill="#293C60"
            )

            if random.random() < 0.65:
                d.rectangle(
                    (x+3, top-5, x+9, top),
                    fill=color
                )

            for wy in range(top+5, H, 8):
                for wx in range(x+3, x+width-3, 6):
                    if random.random() < 0.24:
                        d.rectangle(
                            (wx, wy, wx+2, wy+3),
                            fill=random.choice([
                                "#344D72",
                                "#536E96",
                                "#7390B6",
                                "#B0BDD0",
                                "#B5AF96"
                            ])
                        )

            x += width + random.randint(1, 4)

    # Foreground rooftops

    d.polygon(
        [(0, 155), (90, 148), (175, 162),
         (250, 154), (360, 180),
         (600, 160), (600, 200), (0, 200)],
        fill="#030611"
    )

    # Power poles

    for px, py in [
        (56, 53),
        (236, 79),
        (509, 23)
    ]:
        d.rectangle(
            (px, py, px+4, H),
            fill="#02040B"
        )

        for offset in [8, 19, 27]:
            d.rectangle(
                (px-18, py+offset,
                 px+20, py+offset+2),
                fill="#02040B"
            )

        d.line(
            (px, py, px, H),
            fill="#213451"
        )

    # Hanging electricity wires

    for offset in [0, 5, 13]:
        for x1, y1, x2, y2 in [
            (-10, 45, 57, 62),
            (57, 62, 237, 87),
            (237, 87, 510, 31),
            (510, 31, 610, 45)
        ]:
            points = []

            for x in range(x1, x2+1):
                t = (x-x1)/(x2-x1)

                y = (
                    y1 + (y2-y1)*t
                    + math.sin(math.pi*t)*17
                    + offset
                )

                points.append((x, round(y)))

            d.line(points, fill="#02040B")

    # Red sign

    d.rectangle(
        (143, 120, 151, 148),
        fill="#591323"
    )

    for y in range(124, 146, 6):
        d.line(
            (145, y, 149, y),
            fill="#BA2940"
        )

    # Rooftop machinery

    for x in [7, 24, 82, 289]:
        d.rectangle(
            (x, 154, x+13, 165),
            fill="#0A1223",
            outline="#253653"
        )

        d.ellipse(
            (x+3, 156, x+10, 163),
            outline="#304567"
        )

    # Raven silhouette

    d.ellipse(
        (84, 68, 91, 73),
        fill="#020308"
    )

    d.ellipse(
        (89, 65, 93, 69),
        fill="#020308"
    )

    d.polygon(
        [(92, 66), (96, 68), (92, 68)],
        fill="#020308"
    )

    d.line(
        (87, 72, 85, 75),
        fill="#020308"
    )

    return png_data(im)


# ==========================================
# ANIMATED PIXEL RAIN
# ==========================================

rain_layers = []

for layer, count, duration, opacity in [
    (0, 150, 1.8, 0.13),
    (1, 95, 1.2, 0.25),
    (2, 55, 0.7, 0.42)
]:
    for i in range(count):
        x = random.randint(0, 1250)
        y = random.randint(-120, 400)
        length = 4 + layer*4
        delay = random.random()*duration

        rain_layers.append(
            f'<path d="M{x} {y} '
            f'l-{2+layer} {length}" '
            'stroke="#8FA8CE" '
            f'stroke-width="{1+layer*0.5}" '
            f'opacity="{opacity}" '
            'class="city-rain" '
            f'style="animation-duration:{duration}s;'
            f'animation-delay:-{delay}s"/>'
        )

footer = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     width="1200" height="400"
     viewBox="0 0 1200 400">

<title>It's only the rain, devils never cry.</title>

<style>

.city-rain {{
    animation: rainfall linear infinite;
}}

@keyframes rainfall {{
    from {{ transform: translate(0,0); }}
    to {{ transform: translate(-28px,120px); }}
}}

.sign {{
    animation: flicker 13s infinite;
}}

@keyframes flicker {{
    0%, 81%, 85%, 100% {{ opacity: .45; }}
    82%, 84% {{ opacity: .08; }}
}}

@media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
}}

</style>

<image
    width="1200"
    height="400"
    xlink:href="{city()}"
    style="image-rendering:pixelated"
/>

<rect
    x="286" y="240"
    width="16" height="56"
    fill="#A51D38"
    opacity=".4"
    class="sign"
/>

{''.join(rain_layers)}

<rect
    x="1" y="1"
    width="1198" height="398"
    stroke="#293652"
    fill="none"
    stroke-width="2"
/>

<g
    text-anchor="end"
    font-family="monospace"
    font-size="20"
    fill="#E8EAF0"
    stroke="#020308"
    stroke-width="3"
    paint-order="stroke">

    <text x="1170" y="348">It's only the rain,</text>
    <text x="1170" y="376">devils never cry.</text>

</g>

</svg>
"""

write("footer", footer.strip())

print("Silver Rain V4 — Midnight Ink generated.")
