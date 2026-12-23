import fs from "node:fs";
import path from "node:path";

const USER = process.env.USERNAME || "ybugra-a";
const TOKEN = process.env.GITHUB_TOKEN;

const DIR = "assets/svg";

fs.mkdirSync(DIR, { recursive: true });

// ─────────────────────────────────────
// CONFIGURATION
// ─────────────────────────────────────

const config = {
  gpa: "3.81",
  university: "Ankara Medipol University",
  degree: "Computer Programming",
  education: "2025 - 2027 (Expected)",

  projects: [
    "SetupWizard",
    "Cuartra_Course_MVP",
    "GPA-Calculator",
    "Hotel_Registration_System"
  ],

  linkedin:
    "https://www.linkedin.com/in/yusuf-bu%C4%9Fra-ayaz-b5266038a",

  email: "y.bugrayz33@gmail.com"
};

const theme = {
  background: "#10141a",
  border: "#596675",
  white: "#edf1f6",
  silver: "#bdc9d8",
  muted: "#8895a5",
  track: "#242c35"
};

// ─────────────────────────────────────
// GITHUB API
// ─────────────────────────────────────

async function api(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: {
      Authorization: `Bearer ${TOKEN}`,
      Accept: "application/vnd.github+json",
      ...options.headers
    }
  });

  if (!response.ok) {
    throw new Error(`${response.status} ${url}`);
  }

  return response.json();
}

const user = await api(
  `https://api.github.com/users/${USER}`
);

let repos = [];

for (let page = 1; ; page++) {
  const batch = await api(
    `https://api.github.com/users/${USER}/repos` +
    `?per_page=100&page=${page}&type=owner`
  );

  repos.push(...batch);

  if (batch.length < 100) break;
}

repos = repos.filter(
  r => !r.fork &&
  r.name.toLowerCase() !== USER.toLowerCase()
);

const projects = [...repos].sort((a, b) => {
  const rank = r => {
    const i = config.projects.indexOf(r.name);
    return i < 0 ? 999 : i;
  };

  return rank(a) - rank(b) ||
    b.stargazers_count - a.stargazers_count;
}).slice(0, 4);

const languageMap = {};

for (const repo of repos) {
  const data = await api(repo.languages_url);

  for (const [language, bytes] of Object.entries(data)) {
    languageMap[language] =
      (languageMap[language] || 0) + bytes;
  }
}

const languages = Object.entries(languageMap)
  .sort((a, b) => b[1] - a[1]);

const graph = await api(
  "https://api.github.com/graphql",
  {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      query: `
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                    weekday
                    date
                  }
                }
              }
            }
          }
        }
      `,
      variables: { login: USER }
    })
  }
);

if (graph.errors) {
  throw new Error(JSON.stringify(graph.errors));
}

const calendar =
  graph.data.user.contributionsCollection
    .contributionCalendar;

const days = calendar.weeks.flatMap(
  w => w.contributionDays
);

let best = 0;
let streak = 0;
let previous = 0;

for (const day of days) {
  previous = streak;

  streak = day.contributionCount
    ? streak + 1
    : 0;

  best = Math.max(best, streak);
}

const current = streak || previous;

// ─────────────────────────────────────
// EMBEDDED ASSETS
// ─────────────────────────────────────

const avatarResponse = await fetch(user.avatar_url);

if (!avatarResponse.ok) {
  throw new Error("Avatar download failed");
}

const avatarType =
  avatarResponse.headers.get("content-type")
  ?.split(";")[0] || "image/png";

const avatar =
  `data:${avatarType};base64,` +
  Buffer.from(
    await avatarResponse.arrayBuffer()
  ).toString("base64");

const footer =
  "data:image/png;base64," +
  fs.readFileSync("assets/footer.png")
    .toString("base64");

// ─────────────────────────────────────
// SVG UTILITIES
// ─────────────────────────────────────

function escapeXML(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&apos;")
    .replace(/[\x00-\x08\x0B\x0C\x0E-\x1F]/g, "");
}

function text(x, y, value, size = 24, cls = "") {
  return `
    <text
      x="${x}"
      y="${y}"
      font-size="${size}"
      class="${cls}">
      ${escapeXML(value)}
    </text>`;
}

function rect(
  x, y, width, height,
  color = theme.track,
  cls = ""
) {
  return `
    <rect
      x="${x}" y="${y}"
      width="${width}" height="${height}"
      rx="3"
      fill="${color}"
      class="${cls}"
    />`;
}

function image(src, width, height) {
  return `
    <image
      width="${width}"
      height="${height}"
      preserveAspectRatio="xMidYMid slice"
      xlink:href="${src}"
    />`;
}

function save(name, content) {
  fs.writeFileSync(
    path.join(DIR, `${name}.svg`),
    content
  );
}

// ─────────────────────────────────────
// ANIMATION ENGINE
// ─────────────────────────────────────

const css = `
  text {
    font-family: Arial, sans-serif;
    fill: ${theme.white};
  }

  .bold {
    font-weight: 700;
  }

  .mono, .drop {
    font-family: monospace;
    fill: ${theme.silver};
  }

  .muted {
    fill: ${theme.muted};
  }

  .edge {
    stroke-dasharray: 92 580;
    animation: trace 20s linear infinite;
  }

  .bar {
    animation: grow 1.4s ease-out;
    transform-box: fill-box;
    transform-origin: left;
  }

  .panel {
    animation: reveal 1s ease-out;
  }

  .glitch {
    opacity: 0;
    animation: glitch 11s infinite;
  }

  .drop {
    animation: rain 4s linear infinite;
  }

  .cell {
    animation: appear 1.8s ease-out;
    transform-box: fill-box;
    transform-origin: center;
  }

  @keyframes trace {
    to {
      stroke-dashoffset: -1344;
    }
  }

  @keyframes grow {
    from {
      transform: scaleX(0.02);
    }

    to {
      transform: scaleX(1);
    }
  }

  @keyframes reveal {
    from {
      clip-path: polygon(
        0 0, 12% 0, 0 100%, 0 100%
      );
    }

    to {
      clip-path: polygon(
        0 0, 100% 0, 100% 100%, 0 100%
      );
    }
  }

  @keyframes glitch {
    0%, 93%, 96%, 100% {
      opacity: 0;
    }

    94% {
      opacity: 0.4;
      transform: translateX(6px);
    }

    95% {
      opacity: 0.25;
      transform: translateX(-4px);
    }
  }

  @keyframes rain {
    from {
      transform: translate(15px, -58px);
    }

    to {
      transform: translate(-15px, 58px);
    }
  }

  @keyframes appear {
    from {
      opacity: 0.1;
      transform: scale(0.5);
    }

    to {
      opacity: 1;
      transform: scale(1);
    }
  }

  @media (prefers-reduced-motion: reduce) {
    * {
      animation: none !important;
    }

    .drop {
      opacity: 0;
    }
  }
`;

// ─────────────────────────────────────
// MANGA PANEL ENGINE
// ─────────────────────────────────────

function panel(name, w, h, label, body) {
  const outline =
    `M1 1 H${w-26} L${w-1} 26 ` +
    `V${h-1} H26 L1 ${h-26} Z`;

  let hatch = "";

  for (let i = 0; i < 7; i++) {
    const x = w - 130 + i * 11;

    hatch += `
      <path
        d="M${x} 34 l10 -15"
        stroke="${theme.border}"
        stroke-width="1.5"
      />`;
  }

  save(name, `
    <svg
      xmlns="http://www.w3.org/2000/svg"
      xmlns:xlink="http://www.w3.org/1999/xlink"
      width="${w}"
      height="${h}"
      viewBox="0 0 ${w} ${h}">

      <title>${escapeXML(label || name)}</title>

      <style>${css}</style>

      <defs>
        <clipPath id="outline">
          <path d="${outline}"/>
        </clipPath>
      </defs>

      <path
        d="${outline}"
        fill="${theme.background}"
        stroke="${theme.border}"
        stroke-width="2"
      />

      <g clip-path="url(#outline)">
        <g class="panel">
          ${label ? text(30, 43, label, 19, "mono") : ""}
          ${label ? hatch : ""}
          ${body}
        </g>
      </g>

      <path
        d="${outline}"
        fill="none"
        stroke="${theme.silver}"
        stroke-width="2"
        class="edge"
      />
    </svg>
  `.trim());
}

// ─────────────────────────────────────
// ASCII RAIN
// ─────────────────────────────────────

function rain(w, h, ascii = false) {
  let result = "";

  const symbols = [
    "/", ".", ":", "|", ";", "/", "'", "+"
  ];

  for (let i = 0; i < w / 24; i++) {
    const x = 22 + i * 24;
    const delay = (i * 17 % 40) / 10;

    for (let y = -58; y < h + 58; y += 116) {
      result += `
        <g
          class="drop"
          opacity="${ascii ? 0.38 : 0.24}"
          style="animation-delay:-${delay}s">

          ${ascii
            ? text(
                x, y,
                symbols[i % symbols.length],
                19, "mono"
              )
            : `<path
                 d="M${x} ${y} l-9 35"
                 stroke="#ffffff"
                 stroke-width="1.5"
               />`
          }

        </g>`;
    }
  }

  return result;
}

// ─────────────────────────────────────
// HERO
// ─────────────────────────────────────

const username = text(
  380, 104, `@${USER}`, 55, "bold"
);

let hero = `
  <g transform="translate(24 24)">
    ${image(avatar, 300, 300)}
  </g>

  ${username}

  <g class="glitch">
    ${username}
  </g>

  ${text(
    380, 151,
    "Network Engineering / Systems",
    28
  )}

  <svg x="930" y="0" width="240" height="155">
    ${rain(240, 155, true)}
  </svg>
`;

const metrics = [
  [calendar.totalContributions, "CONTRIB / 12M"],
  [user.public_repos, "PUBLIC REPOS"],
  [best, "BEST / 12M"],
  [languages.length, "LANGUAGES"]
];

metrics.forEach(([value, label], i) => {
  const x = 380 + i % 2 * 390;
  const y = 187 + Math.floor(i / 2) * 72;

  hero += rect(x, y, 366, 61);
  hero += text(x + 14, y + 41, value, 30, "bold");
  hero += text(x + 118, y + 39, label, 19, "mono");
});

panel("hero", 1200, 348, "", hero);

// ─────────────────────────────────────
// CONTENT COMPONENTS
// ─────────────────────────────────────

function contentPanel(
  id, label, rows, width = 1200
) {
  const body = rows.map((s, i) => {
    const maxSize = i ? 25 : 30;

    const size = Math.min(
      maxSize,
      Math.floor(
        (width - 65) / (s.length * 0.58)
      )
    );

    return text(
      30, 99 + i * 44,
      s, size,
      i ? "muted" : "bold"
    );
  }).join("");

  panel(
    id,
    width,
    100 + rows.length * 44,
    label,
    body
  );
}

contentPanel("profile", "01 / PROFILE", [
  "Computer Programming Student",
  "I build lab environments and tools for Windows administration.",
  "My interests include network engineering, cybersecurity and AI."
]);

contentPanel("education", "02 / EDUCATION", [
  `${config.university}    /    CGPA ${config.gpa} of 4.00`,
  `${config.degree} in English  /  Associate Degree  /  ${config.education}`
]);

const courses = [
  [
    "Computer Science",
    "Algorithms & Data Structures",
    "Software Engineering"
  ],
  [
    "Systems & Data",
    "Computer Hardware",
    "Database / Data Mining"
  ],
  [
    "AI & Mathematics",
    "Prompt Engineering / AI Ethics",
    "Mathematics I & II"
  ],
  [
    "Current Coursework",
    "Graph Theory / Image Processing",
    "Logic / Microprocessors / OOP / Mobile"
  ]
];

courses.forEach((course, i) => {
  contentPanel(
    `course-${i + 1}`,
    i === 3
      ? "IN PROGRESS"
      : `COMPLETED / 0${i + 1}`,
    course,
    590
  );
});

contentPanel("technical", "03 / TECHNICAL BACKGROUND", [
  "Systems & Infrastructure",
  "Windows Server / Active Directory / DNS / DHCP / VMware",
  "Networking fundamentals / TCP/IP / Routing / Switching / Security",
  "Development / Git / GitHub / Visual Studio / Android Studio"
]);

// ─────────────────────────────────────
// PROJECT PANELS
// ─────────────────────────────────────

const descriptions = {
  SetupWizard:
    "Automated software deployment for Windows domain environments.",

  Cuartra_Course_MVP:
    "A personal calendar application for organizing daily activities.",

  "GPA-Calculator":
    "A lightweight academic GPA calculation utility.",

  Hotel_Registration_System:
    "A desktop application for hotel guest registration and management."
};

function wrap(value, limit = 34) {
  const lines = [];
  let line = "";

  for (const word of value.split(/\s+/)) {
    if ((line + " " + word).trim().length > limit) {
      if (line) lines.push(line);
      line = word;
    } else {
      line = (line + " " + word).trim();
    }
  }

  if (line) lines.push(line);

  return lines;
}

projects.forEach((repo, i) => {
  const description =
    descriptions[repo.name] ||
    repo.description ||
    "Personal development project.";

  const rows = wrap(description);

  const titleSize = Math.min(
    32,
    Math.floor(800 / repo.name.length)
  );

  let body = text(
    30, 95, repo.name, titleSize, "bold"
  );

  body += text(
    30, 145,
    (rows[0] || "").slice(0, 34),
    22, "mono"
  );

  body += text(
    30, 178,
    (rows[1] || "").slice(0, 33) +
      (rows.length > 2 ? "…" : ""),
    22, "mono"
  );

  body += rect(30, 204, 530, 2);

  body += text(
    30, 245,
    `★ ${repo.stargazers_count}   ` +
    `FORKS ${repo.forks_count}   /   ` +
    `${repo.language || "Other"}`,
    20, "mono"
  );

  panel(
    `project-${i + 1}`,
    590, 272,
    `04 / PROJECT   0${i + 1}`,
    body
  );
});

// ─────────────────────────────────────
// ANIMATED LANGUAGE BARS
// ─────────────────────────────────────

const bytes = languages.reduce(
  (sum, [, size]) => sum + size, 0
);

let bars = "";

languages.slice(0, 6).forEach(([lang, size], i) => {
  const y = 80 + i * 55;
  const ratio = size / bytes;

  bars += text(30, y + 20, lang, 22, "mono");

  bars += rect(300, y, 720, 16);

  bars += rect(
    300, y,
    720 * ratio, 16,
    theme.silver,
    "bar"
  );

  bars += text(
    1050, y + 20,
    `${(ratio * 100).toFixed(1)}%`,
    23, "mono"
  );
});

panel(
  "languages",
  1200,
  110 + 55 * Math.min(languages.length, 6),
  "05 / REPOSITORY LANGUAGES",
  bars
);

// ─────────────────────────────────────
// ACTIVITY GRAPH
// ─────────────────────────────────────

let grid = "";

calendar.weeks.slice(-26).forEach((week, x) => {
  for (const day of week.contributionDays) {
    const n = day.contributionCount;

    const color =
      n > 10 ? "#eef4ff" :
      n > 5 ? "#bccada" :
      n > 2 ? "#899bad" :
      n > 0 ? "#53606e" :
      "#242c35";

    grid += rect(
      30 + x * 29,
      83 + day.weekday * 30,
      23, 23,
      color,
      "cell"
    );
  }
});

grid += text(
  830, 122,
  `Current   ${current} days`,
  24
);

grid += text(
  830, 190,
  `Best   ${best} days`,
  24
);

grid += text(
  830, 258,
  `12 months   ${calendar.totalContributions}`,
  24
);

panel(
  "activity",
  1200, 335,
  "06 / ACTIVITY   /   26 WEEKS",
  grid
);

// ─────────────────────────────────────
// DEVILS NEVER CRY
// ─────────────────────────────────────

panel(
  "footer",
  1200, 400, "",
  image(footer, 1200, 400) +
  rain(1200, 400)
);

// ─────────────────────────────────────
// README GENERATOR
// ─────────────────────────────────────

function component(
  name,
  alt,
  width = "100%"
) {
  return `<img src="./assets/svg/${name}.svg?v=${process.env.GITHUB_RUN_ID || Date.now()}" ` +
         `alt="${escapeXML(alt)}" width="${width}">`;
}

const md = [
  component("hero", `${USER} GitHub Profile`),

  `<p align="center">
    <a href="${config.linkedin}">LinkedIn</a>
    &nbsp; / &nbsp;
    <a href="mailto:${config.email}">Email</a>
  </p>`,

  component(
    "profile",
    "Computer Programming Student"
  ),

  component(
    "education",
    `${config.university} · GPA ${config.gpa}`
  )
];

for (let i = 1; i <= 4; i += 2) {
  md.push(
    component(
      `course-${i}`,
      courses[i-1].join(" / "),
      "49%"
    ) +
    " " +
    component(
      `course-${i+1}`,
      courses[i].join(" / "),
      "49%"
    )
  );
}

md.push(
  component(
    "technical",
    "Technical Background"
  )
);

for (let i = 0; i < projects.length; i += 2) {
  const row = projects.slice(i, i+2)
    .map((repo, j) =>
      `<a href="${repo.html_url}">` +
      component(
        `project-${i+j+1}`,
        repo.name,
        "49%"
      ) +
      "</a>"
    );

  md.push(row.join(" "));
}

md.push(
  component("languages", "Repository Languages"),
  component("activity", "Contribution Activity"),
  component(
    "footer",
    "It's only the rain, devils never cry."
  )
);

fs.writeFileSync(
  "README.md",
  md.join("\n\n") + "\n"
);

console.log("Silver Rain V3 generated successfully.");
