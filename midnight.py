import base64
import io
import math
import random
import re
import xml.etree.ElementTree as ET

from pathlib import Path
from PIL import Image, ImageDraw, ImageOps


# ============================================================
# SILVER RAIN V4.1
# MIDNIGHT INK
# ============================================================

ROOT = Path("assets/svg")

random.seed(86)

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
WHITE = "#E8EAF0"
MIDNIGHT = "#020308"


# ============================================================
# SVG UTILITIES
# ============================================================

def read(name):
    return (ROOT / f"{name}.svg").read_text(
        encoding="utf-8"
    )


def write(name, svg):
    ET.fromstring(svg)

    (ROOT / f"{name}.svg").write_text(
        svg,
        encoding="utf-8"
    )

    print(f"Generated: {name}.svg")


def append(svg, content):
    before, after = svg.rsplit("</svg>", 1)

    return before + content + "</svg>" + after


# ============================================================
# NATIVE SVG PIXEL ART RENDERER
# ============================================================

def pixel_svg(image, scale=1, x=0, y=0):
    """
    Converts raster pixels into optimized SVG paths.

    Adjacent pixels of the same color are merged into
    horizontal runs to reduce SVG complexity.
    """

    image = image.convert("RGBA")

    width, height = image.size

    paths = {}

    for py in range(height):
        px = 0

        while px < width:
            color = image.getpixel((px, py))

            start = px
            px += 1

            while (
                px < width
                and image.getpixel((px, py)) == color
            ):
                px += 1

            r, g, b, alpha = color

            if alpha == 0:
                continue

            key = (
                f"#{r:02x}{g:02x}{b:02x}",
                round(alpha / 255, 3)
            )

            if key not in paths:
                paths[key] = []

            paths[key].append(
                f"M{start} {py}"
                f"h{px-start}v1H{start}Z"
            )

    output = [
        f'<g transform="translate({x} {y}) '
        f'scale({scale})" '
        'shape-rendering="crispEdges">'
    ]

    for (color, opacity), commands in paths.items():
        path_data = "".join(commands)

        output.append(
            f'<path fill="{color}" '
            f'fill-opacity="{opacity}" '
            f'd="{path_data}"/>'
        )

    output.append("</g>")

    return "".join(output)


# ============================================================
# ANIMATION ENGINE
# ============================================================

CSS = """
<style>

.avatar-ascii {
    opacity: 0;
    animation: asciiMode 18s infinite;
}

.avatar-original {
    opacity: 1;
    animation: originalMode 18s infinite;
}

@keyframes asciiMode {
    0%, 72%, 94%, 100% {
        opacity: 0;
    }

    74%, 91% {
        opacity: 1;
    }
}

@keyframes originalMode {
    0%, 72%, 94%, 100% {
        opacity: 1;
    }

    74%, 91% {
        opacity: 0;
    }
}

.flower {
    transform-box: fill-box;
    transform-origin: bottom center;
    animation: sway 8s ease-in-out infinite;
}

@keyframes sway {
    0%, 100% {
        transform: rotate(-1.5deg);
    }

    50% {
        transform: rotate(2deg);
    }
}

.stitch {
    stroke-dasharray: 55;
    stroke-dashoffset: 55;
    animation: sew 1.2s ease forwards;
}

@keyframes sew {
    to {
        stroke-dashoffset: 0;
    }
}

.halo {
    transform-box: fill-box;
    transform-origin: center;
    animation: haloFloat 9s ease-in-out infinite;
}

@keyframes haloFloat {
    0%, 100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-5px);
    }
}

.wave {
    transform-box: fill-box;
    transform-origin: center;
    animation: waveform 2.4s ease-in-out infinite;
}

@keyframes waveform {
    0%, 100% {
        transform: scaleY(.3);
    }

    50% {
        transform: scaleY(1);
    }
}

.star-pulse {
    animation: starPulse 5s ease-in-out infinite;
}

@keyframes starPulse {
    0%, 100% {
        opacity: .3;
    }

    50% {
        opacity: .85;
    }
}

.petal {
    animation: petalFall 9s linear infinite;
}

@keyframes petalFall {
    0% {
        opacity: 0;
        transform: translate(0, 0);
    }

    20% {
        opacity: .8;
    }

    100% {
        opacity: 0;
        transform: translate(-35px, 65px);
    }
}

@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
    }

    .avatar-ascii {
        opacity: 0;
    }

    .avatar-original {
        opacity: 1;
    }

    .stitch {
        stroke-dashoffset: 0;
    }
}

</style>
"""


# ============================================================
# APPLY MIDNIGHT INK THEME
# ============================================================

for file in ROOT.glob("*.svg"):
    svg = file.read_text(encoding="utf-8")

    for old, new in COLORS.items():
        svg = svg.replace(old, new)

    svg = append(svg, CSS)

    file.write_text(svg, encoding="utf-8")


# ============================================================
# ASCII AVATAR GENERATOR
# ============================================================

def ascii_avatar(avatar):
    avatar = ImageOps.fit(
        avatar.convert("L"),
        (48, 30)
    )

    avatar = ImageOps.autocontrast(avatar)

    characters = " .:-=+*#%@"

    output = [
        '<g class="avatar-ascii">',
        '<rect x="0" y="0" '
        'width="300" height="300" '
        'fill="#020308"/>'
    ]

    for y in range(30):
        row = ""

        for x in range(48):
            value = avatar.getpixel((x, y))

            index = int(
                value / 255 * (len(characters)-1)
            )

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


# ============================================================
# RED SPIDER LILY
# HIGANBANA
# ============================================================

def spider_lily():
    rng = random.Random(13)

    image = Image.new(
        "RGBA",
        (100, 82),
        (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(image)

    palette = [
        "#440C1C",
        "#591323",
        "#78162D",
        "#A51D38",
        "#CB2B44",
        "#E34755",
        "#FF7880"
    ]

    # Stem

    draw.line(
        [(51, 81), (49, 62), (50, 43)],
        fill="#263C36",
        width=3
    )

    draw.line(
        [(49, 81), (48, 57), (49, 44)],
        fill="#537060",
        width=1
    )

    # Base branches

    draw.line(
        [(50, 51), (38, 37)],
        fill="#354D43",
        width=2
    )

    draw.line(
        [(50, 51), (63, 35)],
        fill="#354D43",
        width=2
    )

    # Curved petals

    for i in range(18):
        angle = i * math.tau / 18

        points = []

        for j in range(28):
            t = j / 27

            radius = 4 + 28 * t

            a = (
                angle
                + 1.35 * math.sin(t * 2.4)
            )

            x = 50 + math.cos(a) * radius

            y = (
                38
                + math.sin(a) * radius * 0.67
                - 10 * t
            )

            points.append(
                (round(x), round(y))
            )

        draw.line(
            points,
            fill=palette[1 + i % 3],
            width=3
        )

        draw.line(
            points[5:],
            fill=palette[3 + i % 3],
            width=1
        )

    # Thin filaments

    for i in range(34):
        angle = i * math.tau / 34

        radius = rng.randint(31, 45)

        points = []

        for j in range(23):
            t = j / 22

            a = angle + 0.45 * t

            x = (
                50
                + math.cos(a) * radius * t
            )

            y = (
                38
                + math.sin(a) * radius * t * 0.58
                - 9 * t
            )

            points.append(
                (round(x), round(y))
            )

        draw.line(
            points,
            fill=palette[2 + i % 4],
            width=1
        )

        draw.point(
            points[-1],
            fill=palette[6]
        )

    # Flower center

    draw.ellipse(
        (46, 34, 54, 42),
        fill="#8B1730"
    )

    draw.point(
        (50, 37),
        fill="#FF7880"
    )

    return pixel_svg(image, scale=2)


# ============================================================
# HERO
# ============================================================

hero = read("hero")

avatar_match = re.search(
    r'<image\b[^>]*xlink:href="'
    r'(data:image/[^;]+;base64,[^"]+)"[^>]*/>',
    hero,
    re.DOTALL
)

if not avatar_match:
    raise ValueError(
        "Avatar missing from hero.svg"
    )

avatar_uri = avatar_match.group(1)

avatar_bytes = base64.b64decode(
    avatar_uri.split(",", 1)[1]
)

avatar_image = Image.open(
    io.BytesIO(avatar_bytes)
)

ascii_layer = ascii_avatar(avatar_image)

hero = hero.replace(
    avatar_match.group(0),
    '<g class="avatar-original">'
    + avatar_match.group(0)
    + '</g>'
    + ascii_layer,
    1
)

flower = f"""
<g transform="translate(950 7)">
    <g class="flower">
        {spider_lily()}
    </g>
</g>

<g class="petal">
    <rect x="1022" y="92"
          width="4" height="3"
          fill="#A51D38"/>
</g>

<g class="petal"
   style="animation-delay:-4s">
    <rect x="1090" y="72"
          width="3" height="5"
          fill="#CB2B44"/>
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
    raise ValueError(
        "V3 hero structure has changed"
    )

write("hero", hero)


# ============================================================
# XIII — STITCHES
# ============================================================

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

    stitches.append(
        f'<circle cx="{x-5}" cy="{y+9}" '
        f'r="1.8" fill="{DARK_RED}"/>'
    )

    stitches.append(
        f'<circle cx="{x+7}" cy="{y-10}" '
        f'r="1.8" fill="{DARK_RED}"/>'
    )

stitches.append("</g>")

profile = append(
    profile,
    "".join(stitches)
)

write("profile", profile)


# ============================================================
# THE FOOL — TAROT
# ============================================================

education = read("education")

tarot = """
<g transform="translate(1070 58)"
   opacity=".8">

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

    <text
        x="34" y="23"
        style="font-size:15px;
               font-family:serif;
               fill:#A7BBDC">
        0
    </text>

    <path
        class="star-pulse"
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

    <path
        d="M12 12h6 M12 12v6
           M66 12h-6 M66 12v6
           M12 92h6 M12 92v-6
           M66 92h-6 M66 92v-6"
        stroke="#A7BBDC"
        stroke-width="1"
        fill="none"
    />

</g>
"""

write(
    "education",
    append(education, tarot)
)


# ============================================================
# BROKEN HALO — IV
# ============================================================

activity = read("activity")

halo = """
<g class="halo" opacity=".55">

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

    <text
        x="1077"
        y="84"
        style="font-family:serif;
               font-size:19px;
               fill:#A7BBDC">
        IV
    </text>

</g>
"""

write(
    "activity",
    append(activity, halo)
)


# ============================================================
# TK — WAVEFORM
# ============================================================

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


# ============================================================
# MIDNIGHT CITY
# NATIVE SVG PIXEL ART
# ============================================================

def city():
    rng = random.Random(8613)

    W = 600
    H = 200

    im = Image.new(
        "RGB",
        (W, H),
        "#030612"
    )

    d = ImageDraw.Draw(im)

    # --------------------------------------------------------
    # SKY
    # --------------------------------------------------------

    for y in range(H):
        t = min(y / 160, 1)

        color = (
            int(3 + 18*t),
            int(6 + 27*t),
            int(18 + 42*t)
        )

        d.line(
            (0, y, W-1, y),
            fill=color
        )

    # --------------------------------------------------------
    # STARS
    # --------------------------------------------------------

    for _ in range(65):
        x = rng.randint(0, W-1)
        y = rng.randint(0, 85)

        d.point(
            (x, y),
            fill=rng.choice([
                "#243658",
                "#30456A",
                "#425982"
            ])
        )

    # --------------------------------------------------------
    # CRESCENT MOON
    # --------------------------------------------------------

    for radius, color in [
        (25, "#101D39"),
        (22, "#162748"),
        (19, "#21365C")
    ]:
        d.ellipse(
            (
                423-radius,
                31-radius,
                423+radius,
                31+radius
            ),
            fill=color
        )

    d.ellipse(
        (407, 15, 439, 47),
        fill="#A7BBDC"
    )

    d.ellipse(
        (414, 10, 445, 42),
        fill="#12213F"
    )

    # --------------------------------------------------------
    # DISTANT CLOUDS
    # --------------------------------------------------------

    for _ in range(42):
        x = rng.randint(-50, W)
        y = rng.randint(12, 78)

        length = rng.randint(18, 110)

        d.rectangle(
            (x, y, x+length, y+1),
            fill=rng.choice([
                "#0B152D",
                "#0D1933",
                "#101D37"
            ])
        )

    # --------------------------------------------------------
    # BUILDINGS
    # --------------------------------------------------------

    layers = [
        (70, 123, 9, 25, "#142340"),
        (93, 150, 18, 40, "#0C172E"),
        (122, 184, 27, 67, "#060D20")
    ]

    for low, high, min_w, max_w, color in layers:
        x = -8

        while x < W:
            width = rng.randint(min_w, max_w)

            top = rng.randint(low, high)

            d.rectangle(
                (x, top, x+width, H),
                fill=color
            )

            d.line(
                (x, top, x+width, top),
                fill="#293C60"
            )

            d.line(
                (x, top, x, H),
                fill="#1A2945"
            )

            if rng.random() < 0.65:
                d.rectangle(
                    (x+3, top-5, x+9, top),
                    fill=color
                )

            if rng.random() < 0.35:
                d.line(
                    (x+5, top-13, x+5, top),
                    fill="#0B1223"
                )

                d.point(
                    (x+5, top-13),
                    fill="#8B2035"
                )

            for wy in range(top+5, H, 8):
                for wx in range(
                    x+3,
                    x+width-3,
                    6
                ):
                    if rng.random() < 0.24:
                        d.rectangle(
                            (wx, wy, wx+2, wy+3),
                            fill=rng.choice([
                                "#344D72",
                                "#536E96",
                                "#7390B6",
                                "#B0BDD0",
                                "#B5AF96"
                            ])
                        )

            x += width + rng.randint(1, 4)

    # --------------------------------------------------------
    # FOREGROUND ROOFTOPS
    # --------------------------------------------------------

    roof = [
        (0, 155),
        (90, 148),
        (175, 162),
        (250, 154),
        (360, 180),
        (600, 160)
    ]

    d.polygon(
        roof + [(600, 200), (0, 200)],
        fill="#030611"
    )

    d.line(
        roof,
        fill="#26395E",
        width=2
    )

    # Roof reflections

    for _ in range(80):
        x = rng.randint(0, 590)
        y = rng.randint(180, 199)

        d.line(
            (x, y, x+rng.randint(2, 10), y),
            fill="#0F1B31"
        )

    # --------------------------------------------------------
    # POWER POLES
    # --------------------------------------------------------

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
                (
                    px-18,
                    py+offset,
                    px+20,
                    py+offset+2
                ),
                fill="#02040B"
            )

            for insulator in [-14, -5, 8, 17]:
                d.rectangle(
                    (
                        px+insulator,
                        py+offset-3,
                        px+insulator+1,
                        py+offset
                    ),
                    fill="#0A1220"
                )

        d.line(
            (px, py, px, H),
            fill="#213451"
        )

        # Transformer

        d.rectangle(
            (px+5, py+32, px+13, py+48),
            fill="#080E1D",
            outline="#263956"
        )

    # --------------------------------------------------------
    # ELECTRICITY WIRES
    # --------------------------------------------------------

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
                    y1
                    + (y2-y1)*t
                    + math.sin(math.pi*t)*17
                    + offset
                )

                points.append(
                    (x, round(y))
                )

            d.line(
                points,
                fill="#02040B"
            )

    # --------------------------------------------------------
    # RED NEON SIGN
    # --------------------------------------------------------

    d.rectangle(
        (142, 119, 152, 149),
        fill="#310F22"
    )

    d.rectangle(
        (143, 120, 151, 148),
        fill="#591323"
    )

    for y in range(124, 146, 6):
        d.line(
            (145, y, 149, y),
            fill="#BA2940"
        )

    # --------------------------------------------------------
    # ROOFTOP MACHINERY
    # --------------------------------------------------------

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

        d.line(
            (x+6, 157, x+6, 162),
            fill="#304567"
        )

    # --------------------------------------------------------
    # RAVEN
    # --------------------------------------------------------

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

    d.polygon(
        [(85, 70), (79, 72), (84, 73)],
        fill="#020308"
    )

    d.line(
        (87, 72, 85, 75),
        fill="#020308"
    )

    d.point(
        (91, 67),
        fill="#A51D38"
    )

    # Convert directly into SVG geometry

    return pixel_svg(im, scale=2)


# ============================================================
# ANIMATED RAIN
# ============================================================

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
            f'animation-delay:-{delay:.3f}s"/>'
        )


# ============================================================
# WATER DROPS
# ============================================================

water_drops = []

for x, y in [
    (113, 145),
    (478, 208),
    (1024, 116),
    (1054, 70)
]:
    delay = random.uniform(0, 5)

    water_drops.append(
        f'<rect x="{x}" y="{y}" '
        'width="2" height="5" '
        'fill="#A7BBDC" '
        'class="waterdrop" '
        f'style="animation-delay:-{delay:.2f}s"/>'
    )


# ============================================================
# FOOTER
# ============================================================

footer = f"""
<svg
    xmlns="http://www.w3.org/2000/svg"
    width="1200"
    height="400"
    viewBox="0 0 1200 400">

<title>It's only the rain, devils never cry.</title>

<style>

.city-rain {{
    animation: rainfall linear infinite;
}}

@keyframes rainfall {{
    from {{
        transform: translate(0, 0);
    }}

    to {{
        transform: translate(-28px, 120px);
    }}
}}

.sign {{
    animation: flicker 13s infinite;
}}

@keyframes flicker {{
    0%, 81%, 85%, 100% {{
        opacity: .45;
    }}

    82%, 84% {{
        opacity: .08;
    }}

    83% {{
        opacity: .8;
    }}
}}

.waterdrop {{
    animation: drip 5s ease-in infinite;
}}

@keyframes drip {{
    0%, 65% {{
        opacity: 0;
        transform: translateY(0);
    }}

    70% {{
        opacity: .75;
        transform: translateY(0);
    }}

    100% {{
        opacity: 0;
        transform: translateY(90px);
    }}
}}

.window {{
    animation: windowLight 21s infinite;
}}

@keyframes windowLight {{
    0%, 55%, 100% {{
        opacity: .15;
    }}

    57%, 93% {{
        opacity: .8;
    }}
}}

@media (prefers-reduced-motion: reduce) {{
    * {{
        animation: none !important;
    }}
}}

</style>

<!-- Midnight background -->

<rect
    width="1200"
    height="400"
    fill="#030612"
/>

<!-- Native SVG city -->

{city()}

<!-- Neon sign -->

<rect
    x="286"
    y="240"
    width="16"
    height="56"
    fill="#A51D38"
    opacity=".4"
    class="sign"
/>

<!-- Animated windows -->

<g shape-rendering="crispEdges">

    <rect
        x="385" y="255"
        width="5" height="7"
        fill="#A7BBDC"
        class="window"
    />

    <rect
        x="730" y="270"
        width="5" height="7"
        fill="#819AC4"
        class="window"
        style="animation-delay:-8s"
    />

    <rect
        x="910" y="253"
        width="5" height="7"
        fill="#C3B498"
        class="window"
        style="animation-delay:-14s"
    />

</g>

<!-- Rain layers -->

{''.join(rain_layers)}

<!-- Electricity wire drops -->

{''.join(water_drops)}

<!-- Border -->

<rect
    x="1" y="1"
    width="1198"
    height="398"
    stroke="#293652"
    fill="none"
    stroke-width="2"
/>

<!-- Devils Never Cry -->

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


# ============================================================
# FINAL VALIDATION
# ============================================================

required = [
    "hero",
    "profile",
    "education",
    "technical",
    "languages",
    "activity",
    "footer"
]

for name in required:
    file = ROOT / f"{name}.svg"

    if not file.exists():
        raise FileNotFoundError(file)

    ET.parse(file)

    print(
        f"Valid: {file.name} "
        f"({file.stat().st_size / 1024:.1f} KB)"
    )

footer_content = read("footer")

if "data:image" in footer_content:
    raise ValueError(
        "Embedded raster image detected in footer"
    )

if "city-rain" not in footer_content:
    raise ValueError(
        "Rain animation missing"
    )

print("=" * 55)
print("SILVER RAIN V4.1")
print("MIDNIGHT INK")
print("Native SVG city generated successfully.")
print("=" * 55)


# ============================================================
# SILVER RAIN V4.2
# GILDED MIDNIGHT
# ============================================================

GOLD = "#C8A45D"
GOLD_LIGHT = "#FFE4A1"
GOLD_DARK = "#72532B"

INK = "#020308"
BLUE = "#293652"
MOON = "#A7BBDC"
IVORY = "#E8EAF0"

CRIMSON = "#A51D38"
BRIGHT_RED = "#E34755"


# ============================================================
# V4.2 ANIMATION ENGINE
# ============================================================

V42_CSS = """
<style>

.edge {
    animation: none !important;
    stroke: #293652 !important;
    stroke-dasharray: none !important;
    stroke-width: 1.5 !important;
}

.corner-light {
    animation: cornerPulse 11s ease-in-out infinite;
}

@keyframes cornerPulse {
    0%, 100% {
        opacity: .25;
    }

    45% {
        opacity: .45;
    }

    50% {
        opacity: 1;
    }

    58% {
        opacity: .35;
    }
}

.dissolve {
    opacity: 0;
    animation: dissolve 9s ease-in-out infinite;
}

@keyframes dissolve {
    0%, 70% {
        opacity: 0;
        transform: translate(0, 0);
    }

    78% {
        opacity: .85;
    }

    100% {
        opacity: 0;
        transform: translate(-8px, -19px);
    }
}

.float-item {
    animation: itemFloat 6s ease-in-out infinite;
}

@keyframes itemFloat {
    0%, 100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-4px);
    }
}

.gold-pulse {
    animation: goldPulse 5s ease-in-out infinite;
}

@keyframes goldPulse {
    0%, 100% {
        opacity: .55;
    }

    50% {
        opacity: 1;
    }
}

.blink {
    animation: blink 2.2s steps(1) infinite;
}

@keyframes blink {
    0%, 49% { opacity: 1; }
    50%, 100% { opacity: .15; }
}

.rotate-item {
    transform-box: fill-box;
    transform-origin: center;
    animation: rotateItem 7s linear infinite;
}

@keyframes rotateItem {
    to {
        transform: rotate(360deg);
    }
}

.bell-shake {
    transform-box: fill-box;
    transform-origin: top center;
    animation: bellShake 14s ease infinite;
}

@keyframes bellShake {
    0%, 88%, 100% {
        transform: rotate(0);
    }

    90%, 94% {
        transform: rotate(-6deg);
    }

    92%, 96% {
        transform: rotate(6deg);
    }
}

.avatar-original {
    animation: originalPixelMode 20s infinite !important;
}

@keyframes originalPixelMode {
    0%, 40%, 84%, 100% {
        opacity: 1;
    }

    42%, 82% {
        opacity: 0;
    }
}

.pixel16 {
    animation: pixel16 20s infinite;
}

.pixel32 {
    animation: pixel32 20s infinite;
}

.pixel64 {
    animation: pixel64 20s infinite;
}

@keyframes pixel16 {
    0%, 40%, 47%, 100% {
        opacity: 0;
    }

    41%, 46% {
        opacity: 1;
    }
}

@keyframes pixel32 {
    0%, 45%, 53%, 100% {
        opacity: 0;
    }

    47%, 52% {
        opacity: 1;
    }
}

@keyframes pixel64 {
    0%, 51%, 84%, 100% {
        opacity: 0;
    }

    53%, 82% {
        opacity: 1;
    }
}

.rgb-red {
    animation: rgbRed 19s infinite;
}

.rgb-blue {
    animation: rgbBlue 19s infinite;
}

@keyframes rgbRed {
    0%, 91%, 95%, 100% {
        opacity: 0;
    }

    92% {
        opacity: .55;
        transform: translateX(5px);
    }

    94% {
        opacity: .2;
        transform: translateX(-4px);
    }
}

@keyframes rgbBlue {
    0%, 91%, 95%, 100% {
        opacity: 0;
    }

    92% {
        opacity: .5;
        transform: translateX(-5px);
    }

    94% {
        opacity: .2;
        transform: translateX(4px);
    }
}

.scanline {
    animation: scanline 4s linear infinite;
}

@keyframes scanline {
    0% {
        opacity: 0;
        transform: translateY(0);
    }

    20%, 80% {
        opacity: .35;
    }

    100% {
        opacity: 0;
        transform: translateY(20px);
    }
}

.metal-shine {
    animation: metallic 12s infinite;
}

@keyframes metallic {
    0%, 75%, 100% { opacity: 0; }
    80% { opacity: .8; }
    86% { opacity: .15; }
}

@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
    }

    .pixel16, .pixel32, .pixel64,
    .rgb-red, .rgb-blue, .dissolve {
        opacity: 0 !important;
    }

    .avatar-original {
        opacity: 1 !important;
    }
}

</style>
"""


# ============================================================
# BORDER ENGINE
# CORNER PULSE + INK BLEED + DISSOLVE
# ============================================================

def gothic_border(w, h, seed):
    rng = random.Random(seed)

    result = []

    delay = rng.uniform(0, 10)

    result.append(
        f'<g class="corner-light" '
        f'style="animation-delay:-{delay:.2f}s" '
        'stroke="#A7BBDC" '
        'stroke-width="2" fill="none">'
    )

    corners = [
        f"M12 30V12H42",
        f"M{w-42} 12H{w-27}",
        f"M12 {h-36}V{h-28}",
        f"M{w-42} {h-12}H{w-12}V{h-37}"
    ]

    for command in corners:
        result.append(
            f'<path d="{command}"/>'
        )

    result.append("</g>")

    # Ink bleed

    for i in range(26):
        x = rng.randint(16, int(w)-24)

        y = rng.choice([
            4,
            int(h)-8
        ])

        size = rng.choice([1, 2, 3])

        result.append(
            f'<rect x="{x}" y="{y}" '
            f'width="{size}" '
            f'height="{rng.randint(2, 6)}" '
            'fill="#415574" opacity=".25"/>'
        )

    # Pixel dissolution

    for i in range(8):
        x = rng.randint(int(w)-100, int(w)-15)
        y = int(h)-rng.randint(9, 22)

        size = rng.randint(2, 4)

        result.append(
            f'<rect x="{x}" y="{y}" '
            f'width="{size}" height="{size}" '
            'fill="#A7BBDC" '
            'class="dissolve" '
            f'style="animation-delay:-{rng.uniform(0,9):.2f}s"/>'
        )

    return "".join(result)


for index, file in enumerate(sorted(ROOT.glob("*.svg"))):
    if file.stem == "footer":
        continue

    svg = file.read_text(encoding="utf-8")

    dimensions = re.search(
        r'viewBox="0 0 ([\d.]+) ([\d.]+)"',
        svg
    )

    if not dimensions:
        continue

    w = int(float(dimensions.group(1)))
    h = int(float(dimensions.group(2)))

    # Remove old repetitive border hatching

    svg = re.sub(
        r'<path\s+d="M[\d.]+ 34 l10 -15"[^>]*/>',
        "",
        svg
    )

    svg = append(
        svg,
        V42_CSS + gothic_border(w, h, index + 86)
    )

    write(file.stem, svg)


# ============================================================
# PIXEL AVATAR
# ============================================================

def pixel_avatar(source, resolution):
    img = ImageOps.fit(
        source.convert("RGB"),
        (resolution, resolution),
        method=Image.Resampling.LANCZOS
    )

    # 24-color Midnight Ink palette

    palette_image = Image.new("P", (1, 1))

    palette_colors = [
        (2, 3, 8),
        (6, 9, 18),
        (11, 17, 32),
        (18, 27, 46),
        (28, 39, 61),
        (41, 54, 82),
        (52, 66, 91),
        (65, 80, 110),
        (78, 96, 125),
        (96, 115, 145),
        (115, 135, 165),
        (135, 149, 173),
        (152, 170, 198),
        (167, 187, 220),
        (184, 199, 220),
        (203, 214, 232),
        (220, 227, 240),
        (232, 234, 240),
        (245, 245, 250),
        (255, 255, 255),
        (55, 12, 26),
        (89, 19, 35),
        (139, 32, 53),
        (165, 29, 56),
    ]

    palette = []

    for color in palette_colors:
        palette.extend(color)

    palette += list(palette_colors[0]) * (
        256 - len(palette_colors)
    )

    palette_image.putpalette(palette)

    img = img.quantize(
        palette=palette_image,
        dither=Image.Dither.FLOYDSTEINBERG
    ).convert("RGB")

    return pixel_svg(
        img,
        scale=300 / resolution
    )


hero = read("hero")

# Remove previous ASCII transformation

hero = re.sub(
    r'<g class="avatar-ascii">.*?</g>',
    "",
    hero,
    flags=re.DOTALL
)

pixel_layers = []

for resolution in [16, 32, 64]:
    art = pixel_avatar(
        avatar_image,
        resolution
    )

    pixel_layers.append(
        f'<g class="pixel{resolution}" '
        f'opacity="0">{art}</g>'
    )

hero = append(
    hero,
    '<g transform="translate(24 24)">'
    + "".join(pixel_layers)
    + '</g>'
)

# RGB glitch

rgb_glitch = """
<g class="rgb-red" opacity="0">
    <text
        x="380"
        y="104"
        style="fill:#DF294E;
               font-family:Arial,sans-serif;
               font-weight:bold;
               font-size:55px">
        @ybugra-a
    </text>
</g>

<g class="rgb-blue" opacity="0">
    <text
        x="380"
        y="104"
        style="fill:#568BCE;
               font-family:Arial,sans-serif;
               font-weight:bold;
               font-size:55px">
        @ybugra-a
    </text>
</g>
"""

write(
    "hero",
    append(hero, rgb_glitch)
)


# ============================================================
# PIXEL ART ITEM ENGINE
# ============================================================

def canvas(w=48, h=48):
    image = Image.new(
        "RGBA",
        (w, h),
        (0, 0, 0, 0)
    )

    return image, ImageDraw.Draw(image)


# ============================================================
# XIII — CRIMSON REAPER
# ============================================================

def crimson_reaper():
    im, d = canvas(96, 72)

    # Handle

    d.line(
        [(18, 66), (69, 12)],
        fill="#160E1A",
        width=6
    )

    d.line(
        [(18, 66), (69, 12)],
        fill="#731A31",
        width=4
    )

    d.line(
        [(19, 64), (69, 12)],
        fill="#B72B49",
        width=1
    )

    # Handle wrapping

    for i in range(8):
        x = 22 + i*5
        y = 61 - i*5

        d.line(
            (x-2, y-2, x+3, y+2),
            fill="#293652",
            width=2
        )

    # Blade silhouette

    d.polygon(
        [
            (65, 9),
            (53, 5),
            (39, 4),
            (25, 9),
            (13, 18),
            (6, 30),
            (3, 40),
            (14, 29),
            (27, 22),
            (43, 19),
            (55, 20),
            (68, 24),
            (78, 17),
            (77, 9),
        ],
        fill="#344461"
    )

    d.polygon(
        [
            (65, 10),
            (51, 7),
            (37, 7),
            (25, 12),
            (13, 21),
            (8, 31),
            (20, 22),
            (36, 17),
            (52, 16),
            (67, 21),
            (74, 15)
        ],
        fill="#8E9FB9"
    )

    d.line(
        [(4, 39), (15, 28), (28, 21),
         (43, 18), (55, 19), (68, 23)],
        fill="#E8EAF0",
        width=2
    )

    d.line(
        [(19, 15), (34, 9), (49, 8), (63, 12)],
        fill="#ADC0DE"
    )

    # Crimson ornament

    d.ellipse(
        (61, 8, 76, 23),
        fill="#260D1A",
        outline="#A51D38"
    )

    d.ellipse(
        (65, 12, 72, 19),
        fill="#A51D38"
    )

    d.point((68, 13), fill="#FF7880")

    return pixel_svg(im, 2)


profile = read("profile")

profile = re.sub(
    r'<g opacity="\.9">.*?</g>',
    "",
    profile,
    flags=re.DOTALL
)

reaper = f"""
<g transform="translate(972 49)">

    <g class="float-item">

        {crimson_reaper()}

        <path
            d="M26 47 L54 26 L86 18"
            stroke="#FFFFFF"
            stroke-width="2"
            fill="none"
            opacity="0"
            class="metal-shine"
        />

        <text
            x="140"
            y="121"
            style="font-size:17px;
                   font-family:monospace;
                   fill:#A51D38">
            XIII
        </text>

    </g>

</g>
"""

write(
    "profile",
    append(profile, reaper)
)


# ============================================================
# THE FOOL — GOLDEN TAROT
# ============================================================

def golden_tarot():
    im, d = canvas(48, 64)

    d.rectangle(
        (2, 2, 45, 61),
        fill="#080E1C",
        outline=GOLD
    )

    d.rectangle(
        (5, 5, 42, 58),
        outline=GOLD_DARK
    )

    # Mountains

    d.polygon(
        [(6, 47), (15, 29), (25, 44),
         (32, 35), (42, 49), (42, 55), (6, 55)],
        fill="#293652"
    )

    d.polygon(
        [(11, 37), (15, 29), (19, 37),
         (15, 35)],
        fill=IVORY
    )

    # Crescent moon

    d.ellipse(
        (27, 10, 38, 21),
        fill=GOLD_LIGHT
    )

    d.ellipse(
        (30, 8, 40, 19),
        fill="#080E1C"
    )

    # Traveler

    d.ellipse(
        (22, 32, 25, 35),
        fill=GOLD
    )

    d.line(
        (23, 36, 23, 45),
        fill=GOLD_LIGHT,
        width=2
    )

    d.line((23, 45, 20, 49), fill=GOLD)
    d.line((23, 45, 26, 49), fill=GOLD)

    # Staff

    d.line(
        (28, 33, 29, 48),
        fill=GOLD_DARK
    )

    for x, y in [
        (11, 10),
        (17, 16),
        (10, 24),
        (36, 28)
    ]:
        d.point((x, y), fill=GOLD_LIGHT)

        d.line(
            (x-1, y, x+1, y),
            fill=GOLD
        )

    return pixel_svg(im, 2)


education = read("education")

education = re.sub(
    r'<g transform="translate\(1070 58\)".*?</g>',
    "",
    education,
    flags=re.DOTALL
)

education = append(
    education,
    f"""
    <g transform="translate(1081 48)">
        <g class="gold-pulse">

            {golden_tarot()}

            <text
                x="43"
                y="27"
                style="font-size:15px;
                       font-family:serif;
                       fill:#FFE4A1">
                0
            </text>

        </g>
    </g>
    """
)

write("education", education)


# ============================================================
# BROKEN HALO
# ============================================================

def broken_halo():
    im, d = canvas(96, 48)

    colors = [
        "#4F371A",
        "#72532B",
        "#A77A3B",
        "#C8A45D",
        "#FFE4A1"
    ]

    for layer in range(5):
        for degree in range(360):
            if (
                30 < degree < 49
                or 142 < degree < 162
                or 248 < degree < 260
            ):
                continue

            angle = math.radians(degree)

            x = 48 + (37-layer)*math.cos(angle)

            y = (
                23
                + (12-layer*0.55)*math.sin(angle)
                - 0.16*(x-48)
            )

            d.point(
                (round(x), round(y)+2),
                fill=colors[layer]
            )

    # Fragments

    for x, y in [
        (76, 29), (79, 27), (14, 36),
        (17, 34), (32, 10), (29, 9)
    ]:
        d.rectangle(
            (x, y, x+1, y+1),
            fill=GOLD_LIGHT
        )

    return pixel_svg(im, 1.65)


activity = read("activity")

activity = re.sub(
    r'<g class="halo".*?</g>',
    "",
    activity,
    flags=re.DOTALL
)

gold_particles = []

halo_rng = random.Random(4)

for i in range(18):
    x = halo_rng.randint(1020, 1150)
    y = halo_rng.randint(40, 80)

    size = halo_rng.randint(2, 4)

    gold_particles.append(
        f'<rect x="{x}" y="{y}" '
        f'width="{size}" height="{size}" '
        'fill="#FFE4A1" '
        'class="dissolve" '
        f'style="animation-delay:-{i*0.47}s"/>'
    )

activity = append(
    activity,
    f"""
    <defs>
        <radialGradient id="haloGlow">
            <stop offset="0%"
                  stop-color="#C8A45D"
                  stop-opacity=".22"/>

            <stop offset="100%"
                  stop-color="#C8A45D"
                  stop-opacity="0"/>
        </radialGradient>
    </defs>

    <g class="halo">

        <ellipse
            cx="1080" cy="51"
            rx="99" ry="49"
            fill="url(#haloGlow)"
            class="gold-pulse"
        />

        <g transform="translate(1000 10)">
            <g class="gold-pulse">
                {broken_halo()}
            </g>
        </g>

        <text
            x="1070"
            y="91"
            style="font-family:serif;
                   font-size:18px;
                   fill:#C8A45D">
            IV
        </text>

    </g>

    {''.join(gold_particles)}
    """
)

write("activity", activity)


# ============================================================
# PIXEL ART COLLECTION
# ============================================================

def item(name):
    im, d = canvas(32, 32)

    if name == "apple":
        d.ellipse((4, 8, 19, 27), fill="#78162D")
        d.ellipse((12, 8, 27, 27), fill=CRIMSON)

        d.rectangle(
            (10, 14, 22, 26),
            fill=CRIMSON
        )

        d.line(
            (15, 10, 17, 3),
            fill="#82512A",
            width=2
        )

        d.polygon(
            [(17, 6), (21, 2), (26, 3), (21, 7)],
            fill="#496D58"
        )

        d.line(
            (8, 13, 9, 10),
            fill="#F25E70",
            width=2
        )

    elif name == "crt":
        d.rounded_rectangle(
            (2, 3, 29, 25),
            radius=3,
            fill="#344461",
            outline=MOON
        )

        d.rectangle(
            (5, 6, 25, 21),
            fill="#0A1729"
        )

        for y in range(8, 21, 3):
            d.line(
                (6, y, 24, y),
                fill="#203554"
            )

        d.rectangle(
            (11, 26, 20, 29),
            fill=MOON
        )

        d.line(
            (8, 30, 23, 30),
            fill=MOON
        )

        d.point((27, 22), fill="#A51D38")

    elif name == "crystal":
        d.ellipse(
            (5, 2, 27, 24),
            fill="#263B61",
            outline=MOON
        )

        d.ellipse(
            (8, 5, 23, 21),
            fill="#5275A3"
        )

        d.line(
            (10, 12, 14, 7),
            fill=IVORY,
            width=2
        )

        d.rectangle(
            (9, 24, 23, 27),
            fill="#354461"
        )

        d.rectangle(
            (6, 28, 26, 30),
            fill=MOON
        )

    elif name == "book":
        d.polygon(
            [(2, 5), (14, 8), (16, 11),
             (18, 8), (29, 5), (29, 25),
             (17, 28), (15, 28), (2, 25)],
            fill="#8A9DB9",
            outline=IVORY
        )

        d.line(
            (16, 10, 16, 28),
            fill=BLUE,
            width=2
        )

        for y in [11, 15, 19, 23]:
            d.line(
                (5, y, 12, y+2),
                fill="#354461"
            )

            d.line(
                (19, y+2, 26, y),
                fill="#354461"
            )

    elif name == "switch":
        d.rectangle(
            (1, 8, 30, 23),
            fill="#263B61",
            outline=MOON
        )

        d.line((3, 10, 28, 10), fill=IVORY)

        for x in range(4, 29, 5):
            d.rectangle(
                (x, 15, x+3, 20),
                fill=INK
            )

            d.point(
                (x+1, 13),
                fill="#94CBC1"
            )

    elif name == "terminal":
        d.rectangle(
            (2, 4, 29, 27),
            fill="#080E1B",
            outline=MOON
        )

        d.rectangle(
            (3, 5, 28, 9),
            fill="#354461"
        )

        d.line(
            [(7, 13), (11, 17), (7, 21)],
            fill=IVORY,
            width=2
        )

        d.line(
            (14, 22, 21, 22),
            fill=MOON
        )

    elif name == "watch":
        d.ellipse(
            (5, 5, 27, 28),
            fill="#13213A",
            outline=MOON,
            width=2
        )

        d.rectangle(
            (13, 1, 18, 5),
            outline=MOON
        )

        for i in range(12):
            a = math.tau*i/12

            d.point(
                (
                    round(16+8*math.cos(a)),
                    round(16+8*math.sin(a))
                ),
                fill=IVORY
            )

        d.line(
            (16, 16, 12, 12),
            fill=IVORY
        )

    elif name == "calculator":
        d.rounded_rectangle(
            (6, 2, 26, 30),
            radius=2,
            fill="#354461",
            outline=MOON
        )

        d.rectangle(
            (9, 5, 23, 11),
            fill="#0B172A"
        )

        for x in [10, 15, 20]:
            for y in [14, 19, 24]:
                d.rectangle(
                    (x, y, x+2, y+2),
                    fill=IVORY
                )

        d.rectangle(
            (20, 24, 22, 26),
            fill=CRIMSON
        )

    elif name == "bell":
        d.pieslice(
            (5, 7, 27, 31),
            180, 360,
            fill="#8298B7",
            outline=IVORY
        )

        d.rectangle(
            (5, 18, 27, 22),
            fill="#8298B7"
        )

        d.rectangle(
            (3, 23, 29, 26),
            fill="#405575"
        )

        d.line(
            (14, 5, 18, 5),
            fill=IVORY,
            width=2
        )

        d.line(
            (16, 5, 16, 8),
            fill=IVORY
        )

    elif name == "cassette":
        d.rounded_rectangle(
            (1, 5, 30, 26),
            radius=2,
            fill="#263B61",
            outline=MOON
        )

        d.rectangle(
            (4, 8, 27, 19),
            fill="#0A1223"
        )

        for x in [9, 22]:
            d.ellipse(
                (x-3, 10, x+3, 16),
                outline=IVORY
            )

        d.polygon(
            [(8, 21), (23, 21),
             (26, 25), (5, 25)],
            fill="#50688D"
        )

    return pixel_svg(im, 1.6)


# ============================================================
# INSERT ARTWORK INTO CARDS
# ============================================================

items = {
    "course-1": "apple",
    "course-2": "crt",
    "course-3": "crystal",
    "course-4": "book",
    "technical": "switch",
    "project-1": "terminal",
    "project-2": "watch",
    "project-3": "calculator",
    "project-4": "bell",
    "languages": "cassette"
}

for filename, kind in items.items():
    file = ROOT / f"{filename}.svg"

    if not file.exists():
        continue

    svg = read(filename)

    x = 515 if filename.startswith(
        ("course", "project")
    ) else 1116

    y = 10

    animation = (
        "bell-shake"
        if kind == "bell"
        else "float-item"
    )

    extra = ""

    if kind == "terminal":
        extra = """
        <rect
            x="23" y="33"
            width="10" height="3"
            fill="#A7BBDC"
            class="blink"
        />
        """

    if kind == "crt":
        extra = """
        <rect x="10" y="12"
              width="28" height="2"
              fill="#A7BBDC"
              class="scanline"/>
        """

    if kind == "switch":
        extra = """
        <rect x="8" y="20"
              width="3" height="3"
              fill="#94CBC1"
              class="blink"/>

        <rect x="25" y="20"
              width="3" height="3"
              fill="#94CBC1"
              class="blink"
              style="animation-delay:-.8s"/>
        """

    if kind == "watch":
        extra = """
        <g transform="translate(25.6 25.6)">
            <g style="animation:rotateItem 60s linear infinite">
                <path
                    d="M0 0V-11"
                    stroke="#E8EAF0"
                    stroke-width="1.5"
                />
            </g>
        </g>
        """

    if kind == "calculator":
        extra = """
        <rect
            x="17" y="11"
            width="14" height="3"
            fill="#A7BBDC"
            class="blink"
        />
        """

    if kind == "crystal":
        extra = """
        <circle cx="25" cy="20" r="7"
                fill="#A7BBDC"
                class="gold-pulse"/>
        """

    if kind == "cassette":
        for cx in [14.4, 35.2]:
            extra += f"""
            <g transform="translate({cx} 20.8)">
                <g style="animation:rotateItem 5s linear infinite">
                    <path
                        d="M-4 0H4 M0 -4V4"
                        stroke="#A7BBDC"
                        stroke-width="1.5"
                    />
                </g>
            </g>
            """

    artwork = f"""
    <g transform="translate({x} {y})">
        <g class="{animation}">
            {item(kind)}
            {extra}
        </g>
    </g>
    """

    write(
        filename,
        append(svg, artwork)
    )


# ============================================================
# GOTHIC CITY EXTENSION
# ============================================================

footer = read("footer")

city_extension = """
<style>

.city-fog {
    animation: fogMove 60s ease-in-out infinite;
}

@keyframes fogMove {
    0%,100% {
        transform: translateX(-35px);
        opacity: .08;
    }

    50% {
        transform: translateX(45px);
        opacity: .18;
    }
}

.city-cloud {
    animation: cloudsMove 90s ease-in-out infinite;
}

@keyframes cloudsMove {
    0%,100% { transform: translateX(-70px); }
    50% { transform: translateX(80px); }
}

.city-train {
    animation: trainMove 38s linear infinite;
}

@keyframes trainMove {
    0%, 35% {
        transform: translateX(-350px);
    }

    80%, 100% {
        transform: translateX(1300px);
    }
}

.antenna {
    animation: antennaBlink 4s steps(1) infinite;
}

@keyframes antennaBlink {
    0%, 70% { opacity: .12; }
    71%, 85% { opacity: .9; }
    86%, 100% { opacity: .12; }
}

.reflection {
    animation: reflectionMove 7s ease-in-out infinite;
}

@keyframes reflectionMove {
    0%,100% { opacity: .08; }
    50% { opacity: .3; }
}

@media (prefers-reduced-motion: reduce) {
    * { animation: none !important; }
}

</style>

<!-- Distant clouds -->

<g class="city-cloud" opacity=".26">
    <path
        d="M-80 69H130V64H195V60H255V66H340
           V72H290V76H95V73H-80Z"
        fill="#263B61"/>

    <path
        d="M510 106H620V99H730V95H800V100H930
           V109H770V113H590V110H510Z"
        fill="#293652"/>
</g>

<!-- Gothic building details -->

<g fill="#080E1E"
   stroke="#263956"
   stroke-width="1">

    <path d="M640 242V150L651 130L662 150V242Z"/>
    <path d="M663 242V165L674 141L685 165V242Z"/>
    <path d="M686 242V150L697 130L708 150V242Z"/>

    <path d="M651 130V110"/>
    <path d="M697 130V110"/>

</g>

<g fill="#5A7195" opacity=".65">
    <rect x="647" y="159" width="5" height="19"/>
    <rect x="655" y="159" width="4" height="19"/>
    <rect x="692" y="159" width="5" height="19"/>
    <rect x="700" y="159" width="4" height="19"/>
</g>

<!-- Antenna lights -->

<g class="antenna">
    <rect x="649" y="108" width="4" height="4"
          fill="#E34755"/>
    <rect x="695" y="108" width="4" height="4"
          fill="#E34755"/>
</g>

<!-- Distant fog -->

<g class="city-fog">
    <path
        d="M-100 200Q220 179 420 205
           T850 202T1400 213V242H-100Z"
        fill="#819AC4"/>
</g>

<!-- Railway -->

<rect x="0" y="292"
      width="1200" height="3"
      fill="#101A30"/>

<g class="city-train">

    <rect x="0" y="271"
          width="250" height="19"
          fill="#182744"/>

    <rect x="0" y="286"
          width="250" height="3"
          fill="#405575"/>

    <rect x="0" y="273"
          width="250" height="2"
          fill="#591323"/>

    <rect x="245" y="278"
          width="5" height="4"
          fill="#E8EAF0"/>

</g>

<!-- Red umbrella -->

<g transform="translate(416 293)"
   shape-rendering="crispEdges">

    <path
        d="M0 10H3V6H7V3H16V6H20V10Z"
        fill="#A51D38"/>

    <path
        d="M1 10H20"
        stroke="#E34755"
        stroke-width="1"/>

    <rect x="10" y="9"
          width="1" height="14"
          fill="#8795AD"/>

    <rect x="8" y="13"
          width="5" height="5"
          fill="#020308"/>

    <rect x="7" y="18"
          width="7" height="10"
          fill="#020308"/>

    <rect x="8" y="28"
          width="2" height="5"
          fill="#020308"/>

    <rect x="12" y="28"
          width="2" height="5"
          fill="#020308"/>

</g>
"""

train_windows = []

for i in range(20):
    train_windows.append(
        f'<rect x="{7+i*12}" y="277" '
        'width="7" height="5" '
        'fill="#A7BBDC" opacity=".75"/>'
    )

city_extension = city_extension.replace(
    '<g class="city-train">',
    '<g class="city-train">'
)

city_extension = city_extension.replace(
    '<rect x="245" y="278"',
    "".join(train_windows)
    + '<rect x="245" y="278"'
)

reflections = []

rng = random.Random(913)

for i in range(40):
    x = rng.randint(10, 780)
    y = rng.randint(340, 395)

    reflections.append(
        f'<rect x="{x}" y="{y}" '
        f'width="{rng.randint(3, 24)}" '
        'height="1" fill="#5275A3" '
        'class="reflection" '
        f'style="animation-delay:-{rng.uniform(0,7):.2f}s"/>'
    )

city_extension += "".join(reflections)

if "<!-- Rain layers -->" in footer:
    footer = footer.replace(
        "<!-- Rain layers -->",
        city_extension + "\n<!-- Rain layers -->"
    )
else:
    footer = append(
        footer,
        city_extension
    )

write("footer", footer)


# ============================================================
# V4.2 FINAL VALIDATION
# ============================================================

for file in ROOT.glob("*.svg"):
    ET.parse(file)

    print(
        f"[VALID] {file.name} "
        f"{file.stat().st_size / 1024:.1f} KB"
    )

print("=" * 55)
print("SILVER RAIN V4.2")
print("GILDED MIDNIGHT")
print("Generation completed.")
print("=" * 55)


# ============================================================
# SILVER RAIN V4.3 — NOCTURNE
# ============================================================

V43_CSS = """
<style>

.v43-breathe {
    animation: v43Breathe 5s ease-in-out infinite;
}

@keyframes v43Breathe {
    0%,100% { opacity: .15; }
    50% { opacity: .85; }
}

.v43-dust {
    opacity: 0;
    animation: v43Dust 9s ease-in-out infinite;
}

@keyframes v43Dust {
    0% {
        opacity: 0;
        transform: translate(0,0);
    }

    30% {
        opacity: .65;
    }

    100% {
        opacity: 0;
        transform: translate(-14px,-32px);
    }
}

.v43-shine {
    opacity: 0;
    animation: v43Shine 9s ease-in-out infinite;
}

@keyframes v43Shine {
    0%,65% {
        opacity: 0;
        transform: translateX(-100px);
    }

    70% {
        opacity: .85;
    }

    83% {
        opacity: .1;
        transform: translateX(180px);
    }

    100% {
        opacity: 0;
        transform: translateX(180px);
    }
}

.v43-led {
    animation: v43Led 2.8s steps(1) infinite;
}

@keyframes v43Led {
    0%,12%,28%,55%,100% {
        opacity: .22;
    }

    8%,18%,42%,76% {
        opacity: 1;
    }
}

.v43-star {
    animation: v43Star 6s ease-in-out infinite;
    transform-box: fill-box;
    transform-origin: center;
}

@keyframes v43Star {
    0%,100% {
        opacity: .15;
        transform: scale(.5);
    }

    50% {
        opacity: 1;
        transform: scale(1.25);
    }
}

.v43-orbit {
    animation: v43Orbit 20s linear infinite;
}

@keyframes v43Orbit {
    to {
        transform: rotate(360deg);
    }
}

.v43-fog {
    animation: v43Fog 48s ease-in-out infinite;
}

@keyframes v43Fog {
    0%,100% {
        opacity: .06;
        transform: translateX(-65px);
    }

    50% {
        opacity: .18;
        transform: translateX(70px);
    }
}

.v43-neon {
    animation: v43Neon 12s steps(1) infinite;
}

@keyframes v43Neon {
    0%, 75%, 84%, 100% {
        opacity: .85;
    }

    77%, 81% {
        opacity: .15;
    }

    79% {
        opacity: 1;
    }
}

.v43-segment {
    animation: v43Segment 7s ease-in-out infinite;
}

@keyframes v43Segment {
    0%,100% { opacity: .1; }
    50% { opacity: .65; }
}

.v43-splash {
    opacity: 0;
    animation: v43Splash 3s ease-out infinite;
}

@keyframes v43Splash {
    0%,70% {
        opacity: 0;
        transform: translateY(0);
    }

    75% {
        opacity: .6;
    }

    100% {
        opacity: 0;
        transform: translateY(-6px);
    }
}

@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
    }

    .v43-dust, .v43-shine,
    .v43-splash, .v43-packet {
        display: none;
    }
}

</style>
"""


# ============================================================
# UNIVERSAL PARTICLE SYSTEM
# ============================================================

def nocturne_particles(
    x,
    y,
    width,
    height,
    color,
    count=10,
    seed=86
):
    rng = random.Random(seed)

    result = []

    for i in range(count):
        px = rng.randint(x, x + width)
        py = rng.randint(y, y + height)

        size = rng.choice([1, 2, 2, 3])

        duration = rng.uniform(5, 12)
        delay = rng.uniform(0, 10)

        result.append(
            f'<rect x="{px}" y="{py}" '
            f'width="{size}" height="{size}" '
            f'fill="{color}" '
            'class="v43-dust" '
            f'style="animation-duration:{duration:.2f}s;'
            f'animation-delay:-{delay:.2f}s"/>'
        )

    return "".join(result)


for file in sorted(ROOT.glob("*.svg")):
    svg = file.read_text(encoding="utf-8")

    svg = append(svg, V43_CSS)

    write(file.stem, svg)


# ============================================================
# HERO PARTICLES
# ============================================================

hero = read("hero")

hero = append(
    hero,
    nocturne_particles(
        970, 55, 180, 105,
        "#CB2B44",
        count=20,
        seed=13
    )
)

write("hero", hero)


# ============================================================
# PROFILE — CRIMSON REAPER
# ============================================================

profile = read("profile")

profile_fx = """
<defs>

    <radialGradient id="v43ReaperGlow">

        <stop
            offset="0%"
            stop-color="#FF345A"
            stop-opacity=".5"
        />

        <stop
            offset="45%"
            stop-color="#A51D38"
            stop-opacity=".25"
        />

        <stop
            offset="100%"
            stop-color="#A51D38"
            stop-opacity="0"
        />

    </radialGradient>

    <clipPath id="v43Blade">

        <path d="
            M1102 67
            L1078 59
            L1050 57
            L1022 67
            L998 85
            L984 109
            L978 129
            L1000 107
            L1026 93
            L1058 87
            L1082 89
            L1108 97
            L1128 83
            L1126 67
            Z
        "/>

    </clipPath>

    <linearGradient id="v43Metal">

        <stop offset="0%"
              stop-color="#FFFFFF"
              stop-opacity="0"/>

        <stop offset="50%"
              stop-color="#FFFFFF"
              stop-opacity=".85"/>

        <stop offset="100%"
              stop-color="#FFFFFF"
              stop-opacity="0"/>

    </linearGradient>

</defs>

<circle
    cx="1109"
    cy="80"
    r="42"
    fill="url(#v43ReaperGlow)"
    class="v43-breathe"
/>

<g clip-path="url(#v43Blade)">

    <path
        d="M970 30H996L1040 152H1014Z"
        fill="url(#v43Metal)"
        class="v43-shine"
    />

</g>

<circle
    cx="1109"
    cy="80"
    r="3"
    fill="#FF5876"
    class="v43-breathe"
/>

"""

profile_fx += nocturne_particles(
    1030, 85, 120, 85,
    "#A51D38",
    count=13,
    seed=13
)

write(
    "profile",
    append(profile, profile_fx)
)


# ============================================================
# THE FOOL — ORBITING STARS
# ============================================================

education = read("education")

tarot_stars = []

for i in range(7):
    angle = math.tau * i / 7

    x = round(math.cos(angle) * 57, 2)
    y = round(math.sin(angle) * 57, 2)

    tarot_stars.append(
        f'<g transform="translate({x} {y})">'
        '<path d="M0 -4L1 -1L4 0L1 1'
        'L0 4L-1 1L-4 0L-1 -1Z" '
        'fill="#FFE4A1" '
        'class="v43-star" '
        f'style="animation-delay:-{i*.7}s"/>'
        '</g>'
    )

tarot_orbit = (
    '<g transform="translate(1129 112)">'
    '<g class="v43-orbit">'
    + "".join(tarot_stars)
    + '</g></g>'
)

write(
    "education",
    append(education, tarot_orbit)
)


# ============================================================
# COURSEWORK AND PROJECT ATMOSPHERE
# ============================================================

card_effects = {
    "course-1": "#CB2B44",
    "course-2": "#78A5DC",
    "course-3": "#A7BBDC",
    "course-4": "#B6C9E1",
    "project-1": "#8FCAB8",
    "project-2": "#A7BBDC",
    "project-3": "#8795AD",
    "project-4": "#A7BBDC"
}

for index, (name, color) in enumerate(
    card_effects.items()
):
    if not (ROOT / f"{name}.svg").exists():
        continue

    svg = read(name)

    particles = nocturne_particles(
        505, 35, 65, 42,
        color,
        count=6,
        seed=index + 91
    )

    write(
        name,
        append(svg, particles)
    )


# ============================================================
# ACTIVITY — GOLDEN HALO PARTICLES
# ============================================================

activity = read("activity")

halo_dust = nocturne_particles(
    1000, 44, 162, 58,
    "#FFE4A1",
    count=18,
    seed=4
)

write(
    "activity",
    append(activity, halo_dust)
)


# ============================================================
# NETWORK TOPOLOGY
# ============================================================

def network_device(kind, x, y):
    parts = [
        f'<g transform="translate({x} {y})">'
    ]

    if kind == "router":
        parts.append("""
        <rect
            x="-24" y="-12"
            width="48" height="24"
            rx="3"
            fill="#101E36"
            stroke="#A7BBDC"
        />

        <path
            d="M-13 0H13
               M-8 -5L-13 0L-8 5
               M8 -5L13 0L8 5"
            fill="none"
            stroke="#A7BBDC"
            stroke-width="2"
        />

        <rect
            x="16" y="-6"
            width="3" height="3"
            fill="#85D6B4"
            class="v43-led"
        />
        """)

    elif kind == "switch":
        parts.append("""
        <rect
            x="-24" y="-9"
            width="48" height="18"
            rx="2"
            fill="#132440"
            stroke="#7995B8"
        />
        """)

        for i in range(6):
            px = -19 + i*7

            parts.append(
                f'<rect x="{px}" y="-2" '
                'width="5" height="6" '
                'fill="#030610"/>'
            )

            parts.append(
                f'<rect x="{px+1}" y="-6" '
                'width="2" height="2" '
                'fill="#85D6B4" '
                'class="v43-led" '
                f'style="animation-delay:-{i*.37}s"/>'
            )

    elif kind == "client":
        parts.append("""
        <rect
            x="-15" y="-13"
            width="30" height="21"
            rx="2"
            fill="#0B172B"
            stroke="#A7BBDC"
        />

        <rect
            x="-12" y="-10"
            width="24" height="15"
            fill="#203A5B"
        />

        <path
            d="M-5 -5L-2 -2L-5 1M0 1H6"
            stroke="#A7BBDC"
            stroke-width="1.5"
            fill="none"
        />

        <path
            d="M0 8V13M-8 13H8"
            stroke="#A7BBDC"
            stroke-width="2"
        />
        """)

    elif kind == "server":
        for i in range(3):
            py = -17 + i*11

            parts.append(
                f'<rect x="-17" y="{py}" '
                'width="34" height="9" '
                'fill="#0B172B" '
                'stroke="#A7BBDC"/>'
            )

            parts.append(
                f'<rect x="8" y="{py+3}" '
                'width="4" height="3" '
                'fill="#85D6B4" '
                'class="v43-led" '
                f'style="animation-delay:-{i*.6}s"/>'
            )

    parts.append("</g>")

    return "".join(parts)


def network_topology():
    result = []

    result.append("""
    <defs>
        <pattern
            id="v43Grid"
            width="14" height="14"
            patternUnits="userSpaceOnUse">

            <circle
                cx="1" cy="1"
                r=".9"
                fill="#33496D"
            />

        </pattern>
    </defs>

    <rect
        x="880" y="51"
        width="292" height="198"
        fill="url(#v43Grid)"
        opacity=".45"
    />
    """)

    connections = [
        "M1024 85V108H954V132",
        "M1024 85V108H1094V132",
        "M954 150V172H921V198",
        "M954 150V172H987V198",
        "M1094 150V194"
    ]

    for i, route in enumerate(connections):
        result.append(
            f'<path d="{route}" '
            'stroke="#405E83" '
            'stroke-width="1.8" '
            'fill="none"/>'
        )

        result.append(
            '<rect x="-2" y="-2" '
            'width="5" height="5" '
            'fill="#B8D5FF" '
            'class="v43-packet">'
            f'<animateMotion path="{route}" '
            f'dur="{3.1+i*.32}s" '
            f'begin="-{i*.8}s" '
            'repeatCount="indefinite"/>'
            '</rect>'
        )

    result.append(
        network_device("router", 1024, 73)
    )

    result.append(
        network_device("switch", 954, 141)
    )

    result.append(
        network_device("switch", 1094, 141)
    )

    result.append(
        network_device("client", 921, 211)
    )

    result.append(
        network_device("client", 987, 211)
    )

    result.append(
        network_device("server", 1094, 211)
    )

    result.append("""
    <text x="901" y="244"
          style="font-size:12px;
                 font-family:monospace;
                 fill:#627DA3">
        LAN
    </text>

    <text x="1069" y="244"
          style="font-size:12px;
                 font-family:monospace;
                 fill:#627DA3">
        SERVER
    </text>
    """)

    return "".join(result)


technical = read("technical")

# Remove the previous switch icon

technical = re.sub(
    r'<g transform="translate\(1116 10\)">.*'
    r'(?=</svg>)',
    "",
    technical,
    count=1,
    flags=re.DOTALL
)

# Prevent long text from overlapping the topology

technical = re.sub(
    r'(<text\s+x="30"\s+y="(?:143|187|231)"'
    r'\s+font-size=")[\d.]+(")',
    r'\g<1>21\2',
    technical
)

technical = append(
    technical,
    V43_CSS + network_topology()
)

write("technical", technical)


# ============================================================
# SEGMENTED LANGUAGE BARS
# ============================================================

languages = read("languages")

segments = []

for match in re.finditer(
    r'<rect\s+x="300"\s+y="([\d.]+)"'
    r'\s+width="720"\s+height="16"',
    languages
):
    y = float(match.group(1))

    for i in range(1, 40):
        x = 300 + i*18

        segments.append(
            f'<rect x="{x}" y="{y}" '
            'width="3" height="17" '
            'fill="#060912"/>'
        )

write(
    "languages",
    append(languages, "".join(segments))
)


# ============================================================
# NOCTURNE CITY
# CCG HEADQUARTERS
# ============================================================

def ccg_tower():
    im, d = canvas(90, 175)

    # Main structure

    d.polygon(
        [
            (13, 174),
            (13, 43),
            (23, 43),
            (23, 24),
            (34, 24),
            (34, 12),
            (56, 12),
            (56, 24),
            (67, 24),
            (67, 43),
            (77, 43),
            (77, 174)
        ],
        fill="#080F20",
        outline="#243658"
    )

    # Central tower

    d.rectangle(
        (31, 24, 59, 174),
        fill="#101C31"
    )

    d.rectangle(
        (37, 13, 53, 174),
        fill="#0B1427"
    )

    # Facade

    for x in [15, 21, 29, 36, 53, 60, 68, 74]:
        d.line(
            (x, 45, x, 174),
            fill="#293B58"
        )

    rng = random.Random(13)

    for y in range(48, 170, 6):
        for x in range(17, 74, 6):
            color = rng.choice([
                "#162747",
                "#1C2F50",
                "#273F60",
                "#57739A",
                "#101D35"
            ])

            d.rectangle(
                (x, y, x+2, y+2),
                fill=color
            )

    # Vertical antennae

    d.line(
        (39, 12, 39, 0),
        fill="#425A7D"
    )

    d.line(
        (51, 12, 51, 4),
        fill="#425A7D"
    )

    # Entrance

    d.rectangle(
        (36, 146, 54, 174),
        fill="#172844"
    )

    d.rectangle(
        (41, 150, 49, 174),
        fill="#536B90"
    )

    return pixel_svg(im, scale=1.2)


footer = read("footer")

nocturne_city = f"""
<defs>

    <radialGradient id="v43MoonGlow">

        <stop offset="0%"
              stop-color="#A51D38"
              stop-opacity=".35"/>

        <stop offset="100%"
              stop-color="#A51D38"
              stop-opacity="0"/>

    </radialGradient>

    <linearGradient
        id="v43NightSky"
        x1="0" y1="0"
        x2="0" y2="1">

        <stop offset="0%"
              stop-color="#030612"/>

        <stop offset="100%"
              stop-color="#0D162B"/>

    </linearGradient>

</defs>

<!-- Cover previous moon -->

<ellipse
    cx="846" cy="62"
    rx="58" ry="57"
    fill="url(#v43NightSky)"
/>

<!-- Crimson crescent -->

<circle
    cx="846" cy="62"
    r="55"
    fill="url(#v43MoonGlow)"
    class="v43-breathe"
/>

<path
    d="M854 27
       A36 36 0 1 0 875 87
       A34 34 0 0 1 854 27Z"
    fill="#B51E3A"
/>

<!-- Headquarters -->

<g transform="translate(747 75)">

    {ccg_tower()}

    <text
        x="54" y="50"
        text-anchor="middle"
        style="font-family:monospace;
               font-size:12px;
               letter-spacing:2px;
               font-weight:bold;
               fill:#B8CCEB">
        CCG
    </text>

    <rect
        x="45" y="0"
        width="3" height="3"
        fill="#E34755"
        class="v43-led"
    />

    <rect
        x="60" y="4"
        width="3" height="3"
        fill="#E34755"
        class="v43-led"
        style="animation-delay:-1.5s"
    />

</g>

<!-- Mist -->

<g class="v43-fog">

    <path
        d="M-100 184
           Q120 160 300 183
           T700 175
           T1300 181
           V208H-100Z"
        fill="#5878A3"
    />

    <path
        d="M-100 248
           Q190 218 410 244
           T810 234
           T1400 247
           V269H-100Z"
        fill="#354F7B"
    />

</g>

<!-- Neon sign -->

<g class="v43-neon">

    <rect
        x="342" y="204"
        width="19" height="66"
        fill="#300B1C"
        stroke="#8B2035"
    />

    <text
        x="351" y="222"
        text-anchor="middle"
        style="font-size:13px;
               fill:#E34755">
        東
    </text>

    <text
        x="351" y="240"
        text-anchor="middle"
        style="font-size:13px;
               fill:#E34755">
        京
    </text>

    <text
        x="351" y="258"
        text-anchor="middle"
        style="font-size:13px;
               fill:#E34755">
        夜
    </text>

</g>
"""

# Rooftop rain splashes

splashes = []

rng = random.Random(430)

for i in range(44):
    x = rng.randint(5, 860)
    y = rng.randint(342, 395)

    splashes.append(
        f'<path d="M{x} {y}l-3 -3'
        f'M{x+2} {y}l3 -2" '
        'stroke="#7899C6" '
        'stroke-width="1.5" '
        'fill="none" '
        'class="v43-splash" '
        f'style="animation-delay:-{rng.uniform(0,3):.2f}s"/>'
    )

if "<!-- Distant clouds -->" in footer:
    footer = footer.replace(
        "<!-- Distant clouds -->",
        nocturne_city + "\n<!-- Distant clouds -->",
        1
    )
else:
    footer = append(
        footer,
        nocturne_city
    )

footer = append(
    footer,
    "".join(splashes)
)

write("footer", footer)


# ============================================================
# CHAPTER DIVIDERS
# ============================================================

def divider(name, kind):
    svg = read(name)

    match = re.search(
        r'viewBox="0 0 ([\d.]+) ([\d.]+)"',
        svg
    )

    if not match:
        return

    w = int(float(match.group(1)))
    h = int(float(match.group(2)))

    new_height = h + 38

    svg = svg.replace(
        f'viewBox="0 0 {w} {h}"',
        f'viewBox="0 0 {w} {new_height}"',
        1
    )

    svg = svg.replace(
        f'height="{h}"',
        f'height="{new_height}"',
        1
    )

    mid = w / 2
    y = h + 19

    result = [
        f'<path d="M40 {y}H{mid-49}'
        f'M{mid+49} {y}H{w-40}" '
        'stroke="#293652" '
        'stroke-width="1" '
        'opacity=".65"/>'
    ]

    if kind == "chain":
        for offset in [-31, -17, 17, 31]:
            result.append(
                f'<ellipse cx="{mid+offset}" '
                f'cy="{y}" '
                'rx="9" ry="4" '
                'stroke="#61799D" '
                'stroke-width="1.7" '
                'fill="none"/>'
            )

        result.append(
            f'<path d="M{mid+3} {y-8}'
            'l-7 8h6l-6 8" '
            'fill="none" stroke="#A51D38" '
            'stroke-width="2"/>'
        )

    elif kind == "network":
        result.append(
            f'<path d="M{mid-45} {y}'
            'h18l7 -7l8 14l8 -20'
            'l9 21l8 -8h32" '
            'fill="none" stroke="#7899C6" '
            'stroke-width="2" '
            'class="v43-breathe"/>'
        )

    elif kind == "petals":
        for i in range(7):
            px = mid - 31 + i*10

            result.append(
                f'<path d="M{px} {y}'
                'l4 -4l3 2l-5 5Z" '
                'fill="#A51D38" '
                'class="v43-star" '
                f'style="animation-delay:-{i*.6}s"/>'
            )

    elif kind == "stars":
        for i in range(5):
            px = mid - 30 + i*15

            result.append(
                f'<path d="M{px} {y-4}'
                'l1 3l3 1l-3 1l-1 3'
                'l-1 -3l-3 -1l3 -1Z" '
                'fill="#A7BBDC" '
                'class="v43-star" '
                f'style="animation-delay:-{i}s"/>'
            )

    write(
        name,
        append(svg, "".join(result))
    )


divider("profile", "chain")
divider("education", "stars")
divider("technical", "network")
divider("activity", "petals")


# ============================================================
# NOCTURNE VALIDATION
# ============================================================

for file in sorted(ROOT.glob("*.svg")):
    ET.parse(file)

    print(
        f"[NOCTURNE] {file.name} "
        f"{file.stat().st_size / 1024:.1f} KB"
    )

print("=" * 60)
print("SILVER RAIN V4.3")
print("NOCTURNE")
print("Midnight animation layer generated.")
print("=" * 60)


# ============================================================
# SILVER RAIN V4.4
# OBSIDIAN
# ============================================================

import html

V44_CSS = """
<style>

.v44-scan {
    animation: obsidianScan 14s linear infinite;
}

@keyframes obsidianScan {
    0% {
        transform: translateY(-30px);
        opacity: 0;
    }
    8% {
        opacity: .09;
    }
    60% {
        opacity: .04;
    }
    100% {
        transform: translateY(430px);
        opacity: 0;
    }
}

.v44-glitch {
    animation: obsidianGlitch 17s infinite;
}

@keyframes obsidianGlitch {
    0%, 89%, 94%, 100% {
        transform: translate(0,0);
    }
    90% {
        transform: translate(-4px,1px);
    }
    91% {
        transform: translate(5px,-1px);
    }
    92% {
        transform: translate(-2px,0);
    }
}

.v44-glitch-red {
    animation: obsidianRed 17s infinite;
    opacity: 0;
}

@keyframes obsidianRed {
    0%,89%,94%,100% {
        opacity: 0;
    }
    90% {
        opacity: .6;
        transform: translateX(6px);
    }
    92% {
        opacity: .25;
        transform: translateX(-5px);
    }
}

.v44-glitch-blue {
    animation: obsidianBlue 17s infinite;
    opacity: 0;
}

@keyframes obsidianBlue {
    0%,89%,94%,100% {
        opacity: 0;
    }
    90% {
        opacity: .65;
        transform: translateX(-6px);
    }
    92% {
        opacity: .3;
        transform: translateX(5px);
    }
}

.v44-spark {
    animation: obsidianSpark 7s ease-in-out infinite;
    transform-box: fill-box;
    transform-origin: center;
}

@keyframes obsidianSpark {
    0%,70%,100% {
        opacity: 0;
        transform: scale(.2);
    }
    78% {
        opacity: 1;
        transform: scale(1.2);
    }
    88% {
        opacity: .2;
        transform: scale(.6);
    }
}

.v44-signal {
    animation: signalPulse 4s ease-in-out infinite;
}

@keyframes signalPulse {
    0%,100% {
        opacity: .1;
    }
    50% {
        opacity: .85;
    }
}

.v44-raven {
    transform-box: fill-box;
    transform-origin: bottom center;
    animation: ravenIdle 13s ease-in-out infinite;
}

@keyframes ravenIdle {
    0%,65%,100% {
        transform: rotate(0deg);
    }
    70% {
        transform: rotate(7deg);
    }
    76% {
        transform: rotate(-5deg);
    }
    83% {
        transform: rotate(0deg);
    }
}

.v44-wing {
    transform-box: fill-box;
    transform-origin: right center;
    animation: wingMove 16s ease-in-out infinite;
}

@keyframes wingMove {
    0%,77%,89%,100% {
        transform: rotate(0deg);
    }
    80%,85% {
        transform: rotate(22deg);
    }
    82%,87% {
        transform: rotate(-9deg);
    }
}

.v44-haze {
    animation: hazeMove 70s ease-in-out infinite;
}

@keyframes hazeMove {
    0%,100% {
        transform: translateX(-80px);
        opacity: .04;
    }
    50% {
        transform: translateX(100px);
        opacity: .15;
    }
}

.v44-link {
    animation: linkLight 8s ease-in-out infinite;
}

@keyframes linkLight {
    0%,100% {
        opacity: .4;
    }
    50% {
        opacity: 1;
    }
}

.v44-petal {
    animation: crimsonFall 12s linear infinite;
}

@keyframes crimsonFall {
    0% {
        opacity: 0;
        transform: translate(0,0);
    }
    15% {
        opacity: .9;
    }
    55% {
        transform: translate(-18px,40px);
    }
    100% {
        opacity: 0;
        transform: translate(-45px,95px);
    }
}

@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
    }

    .v44-glitch-red,
    .v44-glitch-blue,
    .v44-scan,
    .v44-petal {
        display: none;
    }
}

</style>
"""


# ============================================================
# PIXEL TYPOGRAPHY
# ============================================================

PIXEL_FONT = {
    "@": [
        "0111110",
        "1100011",
        "1001101",
        "1010101",
        "1011111",
        "1000000",
        "0111110"
    ],

    "y": [
        "1100011",
        "1100011",
        "1100011",
        "0111111",
        "0000011",
        "1100011",
        "0111110"
    ],

    "b": [
        "1100000",
        "1100000",
        "1111110",
        "1100011",
        "1100011",
        "1100011",
        "1111110"
    ],

    "u": [
        "0000000",
        "1100011",
        "1100011",
        "1100011",
        "1100011",
        "1100011",
        "0111111"
    ],

    "g": [
        "0111111",
        "1100011",
        "1100011",
        "0111111",
        "0000011",
        "1100011",
        "0111110"
    ],

    "r": [
        "0000000",
        "1111110",
        "1100011",
        "1100000",
        "1100000",
        "1100000",
        "1100000"
    ],

    "a": [
        "0000000",
        "0111110",
        "0000011",
        "0111111",
        "1100011",
        "1100011",
        "0111111"
    ],

    "-": [
        "00000",
        "00000",
        "00000",
        "11111",
        "11111",
        "00000",
        "00000"
    ]
}


def pixel_lettering(
    value,
    x,
    y,
    scale,
    color
):
    paths = []

    cursor = 0

    for ch in value:
        glyph = PIXEL_FONT.get(ch)

        if glyph is None:
            cursor += 5
            continue

        for row_index, row in enumerate(glyph):
            for col_index, bit in enumerate(row):
                if bit == "1":
                    px = cursor + col_index

                    paths.append(
                        f"M{px} {row_index}h1v1h-1Z"
                    )

        cursor += len(glyph[0]) + 1

    return (
        f'<g transform="translate({x} {y}) '
        f'scale({scale})" '
        'shape-rendering="crispEdges">'
        f'<path d="{"".join(paths)}" '
        f'fill="{color}"/>'
        '</g>'
    )


# ============================================================
# CRT TEXTURE
# ============================================================

def crt_texture(width, height, number):
    return f"""
    <defs>
        <pattern
            id="obsidianCRT{number}"
            width="4"
            height="4"
            patternUnits="userSpaceOnUse">

            <rect
                x="0" y="0"
                width="4" height="1"
                fill="#020308"
                opacity=".13"
            />

        </pattern>
    </defs>

    <rect
        x="8" y="8"
        width="{width-16}"
        height="{height-16}"
        fill="url(#obsidianCRT{number})"
        pointer-events="none"
    />
    """


for index, file in enumerate(
    sorted(ROOT.glob("*.svg"))
):
    if file.stem in ["linkedin", "email"]:
        continue

    svg = file.read_text(encoding="utf-8")

    dimensions = re.search(
        r'viewBox="0 0 ([\d.]+) ([\d.]+)"',
        svg
    )

    if not dimensions:
        continue

    w = float(dimensions.group(1))
    h = float(dimensions.group(2))

    svg = append(svg, V44_CSS)

    if file.stem != "footer":
        svg = append(
            svg,
            crt_texture(w, h, index)
        )

    write(file.stem, svg)


# ============================================================
# HERO TYPOGRAPHY REMASTER
# ============================================================

hero = read("hero")

# Remove previous username text layers

hero = re.sub(
    r'<text\b[^>]*>\s*@ybugra-a\s*</text>',
    "",
    hero,
    flags=re.DOTALL
)

username = "@ybugra-a"

username_art = (
    '<g class="v44-glitch-red">'
    + pixel_lettering(
        username, 380, 54, 6, "#D52B4D"
    )
    + '</g>'

    + '<g class="v44-glitch-blue">'
    + pixel_lettering(
        username, 380, 54, 6, "#507ED0"
    )
    + '</g>'

    + '<g class="v44-glitch">'
    + pixel_lettering(
        username, 380, 58, 6, "#293652"
    )
    + pixel_lettering(
        username, 380, 54, 6, "#E8EAF0"
    )
    + '</g>'
)

hero = append(hero, username_art)

hero = append(
    hero,
    """
    <svg x="24" y="24" width="300" height="300">
        <rect
            x="0" y="0"
            width="300" height="8"
            fill="#A7BBDC"
            class="v44-scan"
            opacity="0"
        />
    </svg>
    """
)

write("hero", hero)


# ============================================================
# HIGANBANA REMASTER
# ============================================================

def higanbana_v44():
    rng = random.Random(4413)

    im, d = canvas(112, 88)

    reds = [
        "#4A0D20",
        "#73152A",
        "#981A34",
        "#BC2541",
        "#DC3851",
        "#FF6375"
    ]

    # Curved stem

    d.line(
        [(56,87), (55,72), (54,61),
         (55,51), (56,44)],
        fill="#31413B",
        width=3
    )

    d.line(
        [(55,87), (54,71), (53,62),
         (54,50), (55,44)],
        fill="#52695B",
        width=1
    )

    # Individual flower clusters

    clusters = [
        (38,36),
        (55,27),
        (72,36),
        (48,45),
        (65,44)
    ]

    for cx, cy in clusters:
        d.line(
            [(56,56), (cx,cy)],
            fill="#3A5146",
            width=1
        )

    for ci, (cx, cy) in enumerate(clusters):

        for i in range(6):
            angle = math.tau*i/6 + ci*.65

            points = []

            for j in range(22):
                t = j/21

                radius = 3 + 15*t

                a = (
                    angle
                    + 1.8*t
                    - .45*math.sin(t*math.pi)
                )

                px = (
                    cx
                    + math.cos(a)*radius
                )

                py = (
                    cy
                    + math.sin(a)*radius*.8
                    - 7*t
                )

                points.append(
                    (round(px),round(py))
                )

            d.line(
                points,
                fill=reds[1+i%3],
                width=3
            )

            d.line(
                points[5:],
                fill=reds[3+i%2],
                width=1
            )

        # Fine outward stamens

        for i in range(10):
            a = math.tau*i/10 + ci*.3

            reach = rng.randint(19,30)

            points = []

            for j in range(24):
                t = j/23

                px = (
                    cx
                    + math.cos(a)*reach*t
                    + math.sin(a)*4*t*t
                )

                py = (
                    cy
                    + math.sin(a)*reach*t*.7
                    - math.sin(math.pi*t)*9
                )

                points.append(
                    (round(px),round(py))
                )

            d.line(
                points,
                fill=reds[2+i%3],
                width=1
            )

            d.point(
                points[-1],
                fill=reds[5]
            )

        d.ellipse(
            (cx-2, cy-2, cx+2, cy+2),
            fill="#981A34"
        )

        d.point(
            (cx,cy),
            fill="#FF7983"
        )

    return pixel_svg(im, 1.85)


hero = read("hero")

new_flower = f"""
<g transform="translate(944 8)">
    <g class="flower">
        {higanbana_v44()}
    </g>
</g>
"""

hero, amount = re.subn(
    r'<g transform="translate\(950 7\)">'
    r'.*?</g>\s*</g>\s*</g>',
    lambda match: new_flower,
    hero,
    count=1,
    flags=re.DOTALL
)

if amount != 1:
    print("Higanbana replacement skipped")

rng = random.Random(444)

petals = []

for i in range(7):
    px = rng.randint(987,1120)
    py = rng.randint(36,76)

    petals.append(
        f'<g transform="translate({px} {py})">'
        f'<path d="M0 0h4v2h-2v2h-3Z" '
        'fill="#BC2541" '
        'class="v44-petal" '
        f'style="animation-delay:-{i*1.6}s"/>'
        '</g>'
    )

hero = append(hero, "".join(petals))

write("hero", hero)


# ============================================================
# Y2K CONTACT BUTTONS
# ============================================================

def social_button(name, title, icon):
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg"
         width="234" height="52"
         viewBox="0 0 234 52">

        <title>{title}</title>

        {V44_CSS}

        <path
            d="M1 1H221L233 13V51H13L1 39Z"
            fill="#060912"
            stroke="#34496B"
            stroke-width="2"
        />

        <path
            d="M10 17V9H32
               M202 43H224V34"
            stroke="#A7BBDC"
            stroke-width="1.5"
            fill="none"
            class="v44-link"
        />

        {icon}

        <text
            x="65" y="33"
            font-family="monospace"
            font-weight="bold"
            font-size="18"
            letter-spacing="2"
            fill="#D7E1F2">
            {title}
        </text>

    </svg>
    """

    write(name, svg.strip())


social_button(
    "linkedin",
    "LINKEDIN",
    """
    <g fill="#A7BBDC"
       shape-rendering="crispEdges">

        <rect x="23" y="16"
              width="5" height="5"/>

        <rect x="23" y="24"
              width="5" height="14"/>

        <path d="M32 24H37V26
                 H39V24H46V26
                 H49V38H44V29
                 H37V38H32Z"/>

    </g>
    """
)

social_button(
    "email",
    "E-MAIL",
    """
    <g stroke="#A7BBDC"
       stroke-width="2"
       fill="none">

        <rect x="21" y="17"
              width="29" height="20"/>

        <path d="M21 17L35 28L50 17
                 M21 37L31 25
                 M50 37L40 25"/>

    </g>
    """
)


# ============================================================
# REPLACE CONTACT LINKS IN README
# ============================================================

readme_file = Path("README.md")

v44_readme = readme_file.read_text(
    encoding="utf-8"
)

buttons = """<p align="center">
<a href="https://www.linkedin.com/in/yusuf-bu%C4%9Fra-ayaz-b5266038a"><img src="./assets/svg/linkedin.svg" width="145" alt="LinkedIn"></a>
&nbsp;&nbsp;
<a href="mailto:y.bugrayz33@gmail.com"><img src="./assets/svg/email.svg" width="145" alt="Email"></a>
</p>"""

v44_readme = re.sub(
    r'<p align="center">.*?</p>',
    lambda match: buttons,
    v44_readme,
    count=1,
    flags=re.DOTALL
)

readme_file.write_text(
    v44_readme,
    encoding="utf-8"
)


# ============================================================
# GOLDEN HALO — STAR BURST
# ============================================================

activity = read("activity")

gold_sparks = []

rng = random.Random(4444)

for i in range(11):
    x = rng.randint(1008,1154)
    y = rng.randint(24,80)

    gold_sparks.append(
        f'<g transform="translate({x} {y})">'
        '<path d="M0 -5L1 -1L5 0'
        'L1 1L0 5L-1 1L-5 0L-1 -1Z" '
        'fill="#FFE4A1" '
        'class="v44-spark" '
        f'style="animation-delay:-{i*.63}s"/>'
        '</g>'
    )

write(
    "activity",
    append(activity, "".join(gold_sparks))
)


# ============================================================
# NETWORK — SIGNAL RESPONSE
# ============================================================

technical = read("technical")

signal_fx = []

for i, (x,y) in enumerate([
    (1024,73),
    (954,141),
    (1094,141),
    (1094,211)
]):
    signal_fx.append(
        f'<circle cx="{x}" cy="{y}" '
        'r="2.6" '
        'fill="#95C8FF" '
        'class="v44-signal" '
        f'style="animation-delay:-{i*.8}s"/>'
    )

write(
    "technical",
    append(technical, "".join(signal_fx))
)


# ============================================================
# LANGUAGE BARS — SIGNAL LIGHTS
# ============================================================

languages = read("languages")

lights = []

for index, match in enumerate(
    re.finditer(
        r'<rect\s+x="300"\s+y="([\d.]+)"'
        r'\s+width="([\d.]+)"\s+height="16"'
        r'[^>]*class="bar"',
        languages
    )
):
    y = float(match.group(1))
    width = float(match.group(2))

    if width < 9:
        continue

    lights.append(
        f'<rect x="{300+width-5}" '
        f'y="{y}" width="4" height="16" '
        'fill="#E8EAF0" '
        'class="v44-signal" '
        f'style="animation-delay:-{index*.5}s"/>'
    )

write(
    "languages",
    append(languages, "".join(lights))
)


# ============================================================
# MIDNIGHT CITY — RAVEN
# ============================================================

footer = read("footer")

raven = """
<g transform="translate(166 124)">

    <g class="v44-raven"
       shape-rendering="crispEdges">

        <path
            d="M1 18H5V14H8V10H14V6
               H20V8H24V12H22V16
               H18V21H12V23H6V21H1Z"
            fill="#020308"
        />

        <path
            d="M22 9H27V11H22Z"
            fill="#172034"
        />

        <path
            d="M12 12H7V15H2V19H9V17H14Z"
            fill="#10192B"
            class="v44-wing"
        />

        <rect
            x="19" y="8"
            width="2" height="2"
            fill="#A51D38"
            class="v44-signal"
        />

        <path
            d="M10 21V26M15 21V26"
            stroke="#020308"
            stroke-width="2"
        />

    </g>

</g>
"""


# ============================================================
# Y2K CITY ATMOSPHERE
# ============================================================

city_fx = """
<defs>

    <radialGradient id="obsidianNeon">

        <stop
            offset="0%"
            stop-color="#A51D38"
            stop-opacity=".30"
        />

        <stop
            offset="100%"
            stop-color="#A51D38"
            stop-opacity="0"
        />

    </radialGradient>

</defs>

<ellipse
    cx="294" cy="264"
    rx="34" ry="59"
    fill="url(#obsidianNeon)"
    class="v44-signal"
/>

<ellipse
    cx="351" cy="232"
    rx="34" ry="55"
    fill="url(#obsidianNeon)"
    class="v44-signal"
    style="animation-delay:-2s"
/>

<g class="v44-haze">

    <path
        d="M-120 267
           Q120 242 360 263
           T800 260
           T1350 252
           V284H-120Z"
        fill="#789AC8"
    />

    <path
        d="M-120 313
           Q180 290 470 315
           T930 305
           T1350 319
           V337H-120Z"
        fill="#344C76"
    />

</g>
"""

# Distant building lights

distant_lights = []

rng = random.Random(441)

for i in range(26):
    x = rng.randint(25,1170)
    y = rng.randint(175,280)

    color = rng.choice([
        "#5275A3",
        "#789AC8",
        "#A7BBDC"
    ])

    distant_lights.append(
        f'<rect x="{x}" y="{y}" '
        'width="2" height="2" '
        f'fill="{color}" '
        'class="v44-signal" '
        f'style="animation-delay:-{rng.uniform(0,4):.2f}s;'
        f'animation-duration:{rng.uniform(7,22):.2f}s"/>'
    )

city_fx += "".join(distant_lights)

# Insert before the rain so the rain remains in front.

if "<!-- Rain layers -->" in footer:
    footer = footer.replace(
        "<!-- Rain layers -->",
        raven
        + city_fx
        + "\n<!-- Rain layers -->",
        1
    )
else:
    footer = append(
        footer,
        raven + city_fx
    )

write("footer", footer)


# ============================================================
# OBSIDIAN VALIDATION
# ============================================================

required_v44 = [
    "hero",
    "profile",
    "education",
    "technical",
    "languages",
    "activity",
    "footer",
    "linkedin",
    "email"
]

for component in required_v44:
    filename = ROOT / f"{component}.svg"

    if not filename.exists():
        raise FileNotFoundError(filename)

    ET.parse(filename)

    print(
        f"[OBSIDIAN] {filename.name} "
        f"{filename.stat().st_size / 1024:.1f} KB"
    )

assert "v44-glitch" in read("hero")
assert "v44-raven" in read("footer")
assert "linkedin.svg" in readme_file.read_text(
    encoding="utf-8"
)

print("=" * 55)
print("SILVER RAIN V4.4")
print("OBSIDIAN")
print("Typography and atmosphere layer generated.")
print("=" * 55)


# ============================================================
# SILVER RAIN — CONTENT BASED CACHE BUSTING
# ============================================================

import hashlib
import shutil

readme_path = Path("README.md")
readme = readme_path.read_text(encoding="utf-8")

cache_directory = ROOT / "rendered"
cache_directory.mkdir(exist_ok=True)

active_files = set()

for file in sorted(ROOT.glob("*.svg")):
    content = file.read_bytes()

    fingerprint = hashlib.sha256(
        content
    ).hexdigest()[:12]

    filename = f"{file.stem}-{fingerprint}.svg"

    destination = cache_directory / filename

    shutil.copyfile(file, destination)

    active_files.add(filename)

    pattern = (
        re.escape(f"./assets/svg/{file.name}")
        + r'(?:\?[^"\s]*)?'
    )

    readme = re.sub(
        pattern,
        f"./assets/svg/rendered/{filename}",
        readme
    )

    print(f"[CACHE] {file.name} -> {filename}")

# Remove obsolete generated versions

for old_file in cache_directory.glob("*.svg"):
    if (
        old_file.name not in active_files
        and re.fullmatch(
            r".+-[0-9a-f]{12}\.svg",
            old_file.name
        )
    ):
        old_file.unlink()

readme_path.write_text(
    readme,
    encoding="utf-8"
)

print("Content-based cache busting completed.")
