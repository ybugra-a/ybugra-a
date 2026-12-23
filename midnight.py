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
