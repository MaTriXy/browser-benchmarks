const { createCanvas, GlobalFonts, loadImage } = require("@napi-rs/canvas"),
  fs = require("fs");
const out = "../";
for (let [f, w, a] of [
  ["anton", 400, "Display"],
  ["barlow", 700, "Body"],
  ["barlow-condensed", 800, "Narrow"],
])
  GlobalFonts.registerFromPath(
    "node_modules/@fontsource/" +
      f +
      "/files/" +
      f +
      "-latin-" +
      w +
      "-normal.woff2",
    a,
  );
let W = 1600,
  H = 900,
  canvas = createCanvas(W, H),
  c = canvas.getContext("2d");
const ink = "#090e23",
  paper = "#fff3d5",
  gold = "#ffcf35",
  aqua = "#24e6ce",
  red = "#ff6256",
  gray = "#aebad4",
  blue = "#5267ab",
  pi = Math.PI,
  { sin, cos, abs, min, max } = Math;
function rect(x, y, w, h, col) {
  c.fillStyle = col;
  c.fillRect(x, y, w, h);
}
function paint(col, sw = 0, stroke = ink) {
  if (col) {
    c.fillStyle = col;
    c.fill();
  }
  if (sw) {
    c.strokeStyle = stroke;
    c.lineWidth = sw;
    c.lineJoin = "round";
    c.lineCap = "round";
    c.stroke();
  }
}
function oval(x, y, w, h, col, sw = 0, sc) {
  c.beginPath();
  c.ellipse(x, y, w, h, 0, 0, 2 * pi);
  paint(col, sw, sc);
}
function poly(pts, col, sw = 0, sc) {
  c.beginPath();
  for (let i = 0; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
  c.closePath();
  paint(col, sw, sc);
}
function line(x, y, X, Y, col, w) {
  c.beginPath();
  c.moveTo(x, y);
  c.lineTo(X, Y);
  paint(null, w, col);
}
function label(
  t,
  x,
  y,
  size,
  col = paper,
  align = "left",
  font = "Display",
  maxW = 1600,
) {
  c.font = size + "px " + font;
  c.fillStyle = col;
  c.textAlign = align;
  c.textBaseline = "middle";
  c.fillText(t, x, y, maxW);
}
function tag(t, x, y, w, h, col, sz = 30) {
  poly([x + 12, y, x + w, y, x + w - 12, y + h, x, y + h], col);
  label(t, x + w / 2, y + h * 0.49, sz, ink, "center", "Narrow", w - 26);
}
function bg() {
  rect(0, 0, W, H, ink);
  for (let i = 0; i < 55; i++) {
    for (let j = 0; j < 55 - i; j++) {
      let d = (55 - i - j) / 16;
      oval(1600 - i * 13, 13 * j, d, d, "#20304a");
      oval(i * 13, 900 - 13 * j, d, d, "#141e37");
    }
  }
}
function chart(index) {
  bg();
  let live = index === 0;
  tag(
    live ? "01   /   LIVE WEB" : "02   /   LOCAL FIXTURES",
    60,
    44,
    live ? 248 : 328,
    48,
    gold,
    28,
  );
  label(
    "BROWSER BATTLE     /     26 DEC 2026",
    1530,
    67,
    27,
    gray,
    "right",
    "Narrow",
  );
  label(
    live ? "FASTEST OR CLOSEST TO CHROMIUM?" : "WHO WINS THE 933-PAGE CRAWL?",
    60,
    168,
    79,
    paper,
    "left",
    "Display",
    1470,
  );
  label(
    live
      ? "15 sites   /   135 visits   /   3 rounds per browser"
      : "One page at a time   /   3 rounds per browser   /   Median results",
    63,
    247,
    32,
    gray,
    "left",
    "Body",
  );
  let data = live
    ? [
        ["LOAD + READ", "237 ms", "290 ms", "395 ms", [237, 290, 395]],
        ["MEMORY", "53.2 MiB", "101.6 MiB", "261.2 MiB", [53.2, 101.6, 261.2]],
        ["TEXT MATCH", "11 / 15", "15 / 15", "Reference", [11, 15, 0]],
      ]
    : [
        ["ELAPSED", "6.45 s", "7.55 s", "24.19 s", [6.45, 7.55, 24.19]],
        [
          "PEAK MEMORY",
          "26.7 MiB",
          "30.9 MiB",
          "1,117.7 MiB",
          [26.7, 30.9, 1117.7],
        ],
        ["CPU TIME", "6.50 s", "2.89 s", "35.89 s", [6.5, 2.89, 35.89]],
      ];
  for (let [i, d] of data.entries()) {
    let x = 64 + i * 506;
    line(x, 303, x + 445, 303, "#39445e", 3);
    label(d[0], x, 355, 39, paper, "left", "Narrow");
    let win = i == 2 ? 1 : 0;
    tag(
      i == 2 ? "BLOOD" : "LIGHTPANDA",
      x + 264,
      332,
      180,
      43,
      win ? red : aqua,
      26,
    );
    for (let j = 0; j < 3; j++) {
      let y = 439 + j * 103,
        col = [aqua, red, gray][j];
      label(
        ["Lightpanda", "Blood", "Chromium"][j],
        x,
        y,
        32,
        col,
        "left",
        "Body",
      );
      label(d[j + 1], x + 445, y, 36, paper, "right", "Narrow");
      rect(x, y + 35, 445, 14, "#26324a");
      rect(x, y + 35, (445 * d[4][j]) / max(...d[4]), 14, col);
    }
  }
  line(64, 754, 1536, 754, "#39445e", 2);
  label(
    live
      ? "Text match counts sites with ≥90% word F1 against Chromium. Memory is sampled PSS."
      : "Memory is peak PSS. CPU results are estimates. One Blood reading was unusually low.",
    64,
    798,
    28,
    paper,
    "left",
    "Body",
    1450,
  );
  label(
    "INSTABOX    /    AMD EPYC    /    4 vCPU    /    8 GB",
    64,
    853,
    26,
    gray,
    "left",
    "Narrow",
  );
  label(
    "GITHUB.COM/MATRIXY/BROWSER-BENCHMARKS",
    1535,
    853,
    26,
    gold,
    "right",
    "Narrow",
  );
  fs.writeFileSync(
    out + (live ? "live" : "crawl") + ".png",
    canvas.toBuffer("image/png"),
  );
}
if (process.argv[2] === "charts") {
  chart(0);
  chart(1);
  process.exit();
}
const sat = (x) => min(1, max(0, x)),
  ease = (x) => 1 - (1 - sat(x)) ** 3,
  lerp = (a, b, t) => a + (b - a) * t;
function trans(x, y, sx, sy, r, fn) {
  c.save();
  c.translate(x, y);
  c.rotate(r);
  c.scale(sx, sy);
  fn();
  c.restore();
}
function star(x, y, r, col, angle = 0, n = 6) {
  let p = [];
  for (let i = 0; i < n * 2; i++) {
    let a = angle + (i * pi) / n,
      b = i % 2 ? r * 0.36 : r;
    p.push(x + cos(a) * b, y + sin(a) * b);
  }
  poly(p, col);
}
function fighter(p, x, y, s, t, run, punch, victory, jump, hit = 0) {
  const col = p ? aqua : red,
    mid = p ? "#077f87" : "#c52633",
    dark = p ? "#094560" : "#791736",
    armor = p ? "#103352" : "#521b3a";
  oval(x, 647, 118 * s * (1 - jump * 0.33), 19 * s, "#080b20ad");
  const cycle = sin(t * 20) * run;
  trans(x, y, (p ? 1 : -1) * s, s, 0, () => {
    for (let f of [-1, 1]) {
      let k = cycle * f,
        ax = f * 38 + k * 42,
        ay = -8 - max(0, k) * 33 - jump * (f > 0 ? 12 : 32),
        knee = f * 32 + 23 + k * 31;
      line(0, -87, knee, -53, ink, 44);
      line(knee, -53, ax, ay - 16, ink, 39);
      line(knee, -53, ax, ay - 16, dark, 25);
      oval(ax + 7, ay - 7, 33, 17, mid, 7);
      line(ax - 16, ay + 2, ax + 32, ay + 2, gold, 5);
    }
    trans(
      0,
      -84 - abs(cycle) * 11 - sin(7 * t) * 3,
      1,
      1,
      0.12 * run + 0.16 * punch - 0.35 * hit,
      () => {
        let wave = sin(t * 10) * 14;
        poly(
          [
            -34,
            -88,
            -112,
            -55 + wave,
            -202 - run * 38,
            -71 + wave * 2,
            -164,
            -35 + wave,
            -195,
            0 + wave,
            -111,
            -12 + wave,
            -55,
            17,
          ],
          mid,
          6,
        );
        poly(
          [-37, -84, -119, -45 + wave, -189, -63 + wave * 2, -120, -31 + wave],
          col,
        );
        oval(-3, -40, 65, 69, armor, 8);
        poly([-59, -62, 0, -32, 56, -60, 43, -6, 0, 13, -48, -8], mid, 6);
        poly([-49, -54, 1, -27, 51, -52, 0, -10], gold);
        star(0, -31, 17, paper, 0, 4);
        line(-46, -75, 50, -75, ink, 34);
        line(-45, -74, 47, -74, col, 22);
        function arm(near) {
          let f = near ? 1 : -1,
            px = near ? 1 : 0,
            reach = near ? punch : 0;
          let ax = near ? -43 : 46,
            ex = ax + 20 + reach * 110 - run * f * 38 * cycle,
            ey = -29 - reach * 36 - victory * 60;
          let gx =
              ax + 58 + reach * 170 - run * f * 56 * cycle + victory * f * 20,
            gy = -46 - reach * 36 - victory * 144 + sin(t * 9) * 4;
          if (!near) {
            gx += 4;
            gy -= 25;
          }
          line(ax, -60, ex, ey, ink, 44);
          line(ex, ey, gx, gy, ink, 43);
          line(ex, ey, gx, gy, mid, 25);
          oval(ax, -62, 31, 29, mid, 6);
          line(ax - 22, -63, ax + 20, -72, gold, 6);
          trans(
            gx,
            gy,
            1 + reach * 0.32,
            1 + reach * 0.32,
            -0.13 - 0.9 * victory,
            () => {
              oval(0, 0, 37, 34, dark, 7);
              oval(7, -5, 30, 27, col, 5);
              line(-17, -20, -14, 19, gold, 7);
              for (let i = 0; i < 3; i++)
                line(12 + i * 8, -17, 15 + i * 8, 1, armor, 3);
              oval(0, 14, 15, 10, mid, 3);
            },
          );
        }
        arm(false);
        trans(
          5,
          -161,
          1,
          1,
          0.05 * sin(t * 6) - 0.12 * victory + 0.06 * run,
          () => {
            if (p) {
              for (let f of [-1, 1]) {
                oval(69 * f, -50, 34, 35, ink, 5);
                oval(69 * f, -50, 21, 22, "#35405d");
              }
              oval(0, 0, 95, 81, paper, 8);
              oval(37, 28, 58, 38, paper);
              for (let f of [-1, 1]) {
                trans(22 + f * 40, 4, 1, 1, -f * 0.6, () => {
                  oval(0, 0, 23, 31, ink);
                  oval(6, -3, 11, 13, "white");
                  oval(10, -4, 6, 9, "#0f5565");
                });
                line(22 + f * 12, -6, 22 + f * 54, -22, ink, 9);
              }
              oval(43, 24, 16, 10, ink);
              poly([16, 41, 46, 46, 63, 37, 49, 59, 31, 56], ink, 3);
              poly([30, 47, 52, 46, 43, 51], paper);
              line(-90, -39, 77, -48, ink, 28);
              line(-90, -39, 77, -48, "#a5572a", 15);
              for (let f of [-1, 1]) {
                let cx = 11 + f * 40;
                oval(cx, -51, 37, 29, gold, 6);
                oval(cx, -51, 27, 20, "#153854", 3);
                line(cx - 14, -46, cx, -61, aqua, 7);
                line(cx, -44, cx + 13, -57, "white", 4);
              }
            } else {
              c.beginPath();
              c.moveTo(-90, 10);
              c.bezierCurveTo(-96, -72, -30, -60, -38, -149);
              c.bezierCurveTo(23, -109, 96, -66, 93, 12);
              c.lineTo(65, 61);
              c.lineTo(17, 83);
              c.lineTo(-62, 55);
              c.closePath();
              paint(mid, 8);
              poly(
                [-80, -16, -25, -73, -29, -125, 18, -62, 87, -12, 23, 10],
                red,
              );
              poly([-66, -43, -42, -66, -33, -103, -30, -69, -52, -42], paper);
              poly(
                [-75, -15, 26, 15, 93, -14, 80, 42, 21, 77, -58, 46],
                ink,
                6,
              );
              poly(
                [-86, -26, 26, 4, 94, -26, 96, -10, 25, 23, -82, -10],
                gold,
                4,
              );
              poly([-42, 8, 8, 26, -1, 40, -22, 37], gold);
              poly([82, 5, 45, 25, 54, 40, 69, 34], gold);
              poly(
                [-67, 23, -13, 57, 22, 70, 72, 45, 23, 87, -45, 68],
                dark,
                5,
              );
              line(-64, 25, 17, 74, red, 5);
              oval(-77, -10, 17, 18, gold, 5);
              oval(-77, -10, 8, 9, mid);
            }
          },
        );
        arm(true);
      },
    );
  });
}
function arena(t) {
  let g = c.createLinearGradient(0, 0, 0, 700);
  g.addColorStop(0, "#090e23");
  g.addColorStop(0.63, "#2b2662");
  g.addColorStop(1, "#9f525b");
  rect(0, 0, W, H, g);
  for (let f of [-1, 1])
    trans(800, 0, f, 1, 0, () => {
      let col = f === -1 ? aqua : red;
      for (let i = 0; i < 4; i++) {
        let x = 220 + i * 172,
          h = 414 - i * 19;
        poly([x - 44, 550, x - 39, h, x + 39, h, x + 44, 550], "#161935");
        poly([x - 60, h + 6, x, h - 83, x + 60, h + 6], "#101630");
        rect(x - 6, h - 115, 10, 54, ink);
        poly(
          [x, h - 119, x + 85, h - 104 + sin(4 * t + i) * 9, x, h - 78],
          col,
        );
        rect(x - 11, h + 25, 22, 51, col);
      }
      for (let i = 0; i < 55; i++) {
        let x = i * 16,
          y = 483 - 55 * (x / 800) ** 2 + sin(i * 38 + t * 6) * 9;
        oval(x, y, 13, 17, ink);
        rect(x - 10, y, 22, 90, ink);
        rect(x - 6, y - 2, 11, 3, i % 3 ? col : paper);
      }
      for (let i = 0; i < 5; i++) {
        let x = 116 + i * 165;
        rect(x - 8, 470, 16, 78, ink);
        oval(x, 470, 12, 18, gold);
        poly(
          [
            x - 12,
            470,
            x + sin(t * 15 + i) * 14,
            422 + sin(i + t * 23) * 14,
            x + 12,
            470,
          ],
          gold,
        );
      }
    });
  rect(0, 530, W, 370, "#232949");
  rect(0, 530, W, 7, "#dd8d5a");
  for (let i = -9; i <= 9; i++)
    line(800 + i * 86, 540, 800 + i * 221, 900, "#101a34", 4);
  for (let y of [557, 590, 648, 738, 875]) line(0, y, 1600, y, "#101a34", 4);
  oval(800, 638, 432, 81, "#141d39", 6, "#5a5975");
  oval(800, 638, 363, 62, null, 4, "#454e76");
  for (let i = 0; i < 62; i++) {
    let x = (i * 271 + t * 48) % 1600,
      y = 550 - ((i * 103 + t * 32) % 370);
    oval(x, y, (i % 3) + 1, (i % 3) + 1, i % 2 ? "#ffbd67" : "#a7cedc");
  }
}
function burst(x, y, u, col) {
  if (u < 0 || u > 1) return;
  c.save();
  c.globalAlpha = 1 - u;
  for (let i = 0; i < 46; i++) {
    let ang = i * 2.4,
      l = (0.4 + ((i * 53) % 17) / 17) * 460,
      dist = 45 + l * ease(u);
    let X = x + cos(ang) * dist,
      Y = y + sin(ang) * dist + u * u * 210;
    line(
      X,
      Y,
      X + cos(ang) * 44 * (1 - u),
      Y + sin(ang) * 44 * (1 - u),
      i % 2 ? gold : col,
      (i % 6) + 3,
    );
  }
  star(x, y, 220 * (1 - u) ** 3, col, u, 12);
  star(x, y, 154 * (1 - u) ** 3, paper, -u, 9);
  c.restore();
}
const rounds = [
  [
    "LIVE SPEED",
    "15 websites   /   Median time to load and read text",
    "237 ms",
    "290 ms",
    "53 ms quicker",
  ],
  [
    "MEMORY",
    "15 websites   /   Median memory after load",
    "53.2 MiB",
    "101.6 MiB",
    "48% less memory",
  ],
  [
    "TEXT MATCH",
    "Sites with at least 90% word overlap with Chromium",
    "11 / 15",
    "15 / 15",
    "15 sites above 90%",
  ],
  [
    "SHOPPING",
    "100 shopping sessions   /   Median elapsed time",
    "2.04 s",
    "1.76 s",
    "Close race  /  Timings overlap",
  ],
];
function frame(t) {
  c.resetTransform();
  c.globalAlpha = 1;
  const intro = t < 4,
    end = t >= 28,
    r = min(3, max(0, Math.floor((t - 4) / 6))),
    u = intro ? t : end ? t - 28 : t - 4 - 6 * r,
    win = r < 2,
    accent = win ? aqua : red;
  const attack = intro ? 2.55 : 2.0,
    dt = u - attack,
    shake = !end && dt >= 0 ? max(0, 1 - dt * 2.6) : 0;
  c.save();
  c.translate(shake * sin(t * 124) * 17, shake * cos(t * 156) * 13);
  arena(t);
  let charge = ease((u - (attack - 0.68)) / 0.68),
    recoil = ease(dt / 0.73),
    victory = ease((dt - 0.6) / 0.4);
  for (let p of [true, false]) {
    let f = p ? 1 : -1,
      col = p ? aqua : red,
      winner = win === p,
      run = end ? 0 : 1 - ease((dt + 0.15) / 0.32);
    let x = end
      ? 800 - f * 553
      : 800 -
        f *
          (505 -
            310 * charge +
            recoil * (winner ? 245 : 357) +
            460 * (1 - ease(u / 0.53)));
    let jump = end
      ? abs(sin(t * 4)) * 0.24
      : sin(pi * sat((dt + 0.58) / 0.83)) *
        (intro ? 0.57 : r == 1 ? 1 : r == 2 ? 0.32 : 0.55);
    let punch = sat((dt + 0.22) * 6) * (1 - ease((dt - 0.09) / 0.32));
    let y = 653 - jump * 42;
    if (!end && u > 0.32 && dt < 0) {
      for (let i = 0; i < 16; i++) {
        let width = ((i * 29) % 140) + 44;
        let tx = x - f * (130 + ((i * 71 + t * 920) % 380)),
          ty = y - 215 + ((i * 39) % 190);
        line(tx, ty, tx - f * width, ty, col, (i % 4) + 1);
      }
      if (!intro && r === 1)
        for (let j = 0; j < 3; j++) {
          let angle = t * 7 + j * 2.1;
          star(
            x + 165 * cos(angle),
            y - 150 + 125 * sin(angle),
            23,
            col,
            angle,
            5,
          );
        }
      if (!intro && r === 3) {
        let tx = x - f * 207,
          ty = y - 12;
        trans(tx, ty, f, 1, 0, () => {
          line(55, -35, 164, -67, gold, 6);
          for (let i of [-37, 38]) {
            oval(i, -4, 15, 15, ink, 4, paper);
            star(i, -4, 11, gold, t * 8, 4);
          }
          rect(-38, -100, 43, 50, col);
          rect(6, -89, 28, 46, gold);
          poly([-70, -73, 62, -73, 47, -19, -50, -19], midColor(p), 6, paper);
          for (let i of [-40, -16, 8, 32]) line(i, -65, i + 4, -26, col, 5);
        });
      }
      if (!intro && r === 2)
        for (let j = 0; j < 3; j++) {
          let xx = x - f * (118 + j * 61),
            yy = y - 92 + 20 * sin(t * 10 + j);
          trans(xx, yy, 1, 1, 0.25 * f, () => {
            rect(-21, -25, 42, 51, paper);
            for (let z = 0; z < 3; z++)
              rect(-15, -15 + z * 12, 29, 4, midColor(p));
          });
        }
    }
    fighter(
      p,
      x,
      y,
      end ? 1.18 : 1,
      t,
      run,
      punch,
      end ? 0.65 : victory * (winner ? 1 : 0),
      jump,
      winner ? 0 : shake,
    );
    if (!intro && !end && victory > 0.2 && winner) {
      star(x + f * 121, y - 311, 25 + 6 * sin(t * 9), gold, t, 5);
      star(x - f * 134, y - 257, 17, paper, -t, 5);
    }
  }
  if (!end) burst(800, 461, dt, accent);
  c.restore();
  if (intro) {
    tag("15 LIVE SITES     /     135 VISITS", 537, 52, 526, 56, gold, 33);
    label("BROWSER BATTLE", 800, 191, 128, paper, "center", "Display", 1350);
    if (dt < -0.6)
      trans(
        800,
        419,
        0.92 + 0.08 * cos(t * 13),
        0.92 + 0.08 * cos(t * 13),
        -0.1,
        () => label("VS", 0, 0, 120, gold, "center"),
      );
    else if (dt > 0.45) label("FIGHT!", 800, 437, 114, gold, "center");
    tag("LIGHTPANDA", 100, 717, 524, 102, aqua, 69);
    tag("BLOOD", 976, 717, 524, 102, red, 69);
  } else if (end) {
    tag("THE VERDICT", 570, 51, 460, 68, gold, 44);
    label("PICK YOUR CHAMPION", 800, 203, 99, paper, "center");
    rect(475, 300, 650, 368, "#090e23ef");
    label("LIGHTPANDA", 800, 360, 65, aqua, "center");
    label("Speed + low memory", 800, 433, 41, paper, "center", "Body");
    label("BLOOD", 800, 536, 65, red, "center");
    label("Text match + shopping", 800, 606, 41, paper, "center", "Body");
    rect(0, 707, W, 193, ink);
    label("EXPLORE ALL 135 VISITS", 800, 755, 33, gold, "center", "Narrow");
    label(
      "github.com/MaTriXy/browser-benchmarks",
      800,
      826,
      53,
      paper,
      "center",
      "Body",
    );
    for (let i = 0; i < 70; i++) {
      let x = (i * 317 + sin(t * 3 + i) * 45 + 100) % 1600;
      if (x > 440 && x < 1160) continue;
      let y = (i * 53 + u * 271) % 720;
      trans(x, y, 1, 1, t * 6 + i, () =>
        rect(-6, -10, 12, 20, [gold, aqua, red][i % 3]),
      );
    }
  } else {
    let [title, sub, l, h, cap] = rounds[r];
    tag("ROUND   0" + (r + 1), 671, 27, 258, 49, gold, 31);
    label(title, 800, 145, 90, paper, "center");
    label(sub, 800, 222, 36, paper, "center", "Body");
    rect(0, 694, W, 206, ink);
    rect(0, 694, 1600, 5, "#35446a");
    for (let p of [true, false]) {
      let x = p ? 273 : 1327,
        col = p ? aqua : red;
      label(p ? "LIGHTPANDA" : "BLOOD", x, 747, 36, col, "center", "Narrow");
      label(dt < 0.2 ? "?" : p ? l : h, x, 826, 64, paper, "center");
    }
    if (dt > 0.18) {
      let scale = ease((dt - 0.18) / 0.34);
      trans(800, 790, scale, scale, 0, () => {
        tag(
          win ? "LIGHTPANDA WINS" : "BLOOD WINS",
          -284,
          -61,
          568,
          79,
          accent,
          51,
        );
        label(cap, 0, 60, 32, paper, "center", "Body");
      });
    } else label("VS", 800, 795, 78, gold, "center");
    if (dt > 0.45) {
      for (let i = 0; i < 3; i++)
        star(
          800 + (i - 1) * 85,
          420 + abs(i - 1) * 31 + 6 * sin(t * 6 + i),
          i === 1 ? 50 : 33,
          gold,
          -pi / 2,
          5,
        );
    }
  }
  if (u < 0.24 && t >= 4) {
    let x = 2050 * sat(u / 0.24);
    poly([x - 400, 0, 1800, 0, 1800, 900, x, 900], ink);
    poly([x - 410, 0, x - 370, 0, x + 30, 900, x - 10, 900], gold);
  }
}
function midColor(p) {
  return p ? "#087c79" : "#af3138";
}
async function main() {
  if (process.argv[2] === "test") {
    for (let t of [1, 3.5, 5.9, 7.5, 11.8, 17, 25, 30]) {
      frame(t);
      fs.writeFileSync("f" + t + ".png", canvas.toBuffer("image/png"));
    }
    return;
  }
  for (let i = 0; i < 960; i++) {
    frame(i / 30);
    if (!process.stdout.write(canvas.data()))
      await new Promise((r) => process.stdout.once("drain", r));
  }
}
main();
