/*
  16x16 pixel-art icons. Each character is one pixel:
    .  transparent
    o  outline (near black)
    f  fill    (white; grey on locked bars)
    s  shade   (tinted with the bar colour)
  Any element with data-icon="name" gets the matching SVG injected.
*/
const ICONS = {
  person: [
    "................",
    ".....oooooo.....",
    "....offffffo....",
    "...offffffffo...",
    "...offoffoffo...",
    "...offffffffo...",
    "...offssssffo...",
    "....offffffo....",
    ".....oooooo.....",
    "......offo......",
    "...oooffffooo...",
    "..offffffffffo..",
    ".offffffffffffo.",
    ".offssffffssffo.",
    ".offssffffssffo.",
    ".oooooooooooooo.",
  ],
  mail: [
    "................",
    "................",
    "................",
    "oooooooooooooooo",
    "ooffffffffffffoo",
    "ofoffffffffffofo",
    "offoffffffffoffo",
    "offfoffffffofffo",
    "offffoffffoffffo",
    "offfffoooofffffo",
    "offffffffffffffo",
    "osssssssssssssso",
    "oooooooooooooooo",
    "................",
    "................",
    "................",
  ],
  plug: [
    "....oo....oo....",
    "....oo....oo....",
    "....oo....oo....",
    "..oooooooooooo..",
    "..offffffffffo..",
    "..offffffffffo..",
    "..offffffffsso..",
    "..offffffffsso..",
    "..offffffffsso..",
    "..oooooooooooo..",
    "....offffsso....",
    "....oooooooo....",
    "......offo......",
    "......offo......",
    "......offo......",
    "......oooo......",
  ],
  terminal: [
    "................",
    ".oooooooooooooo.",
    ".osssssssssssso.",
    ".oooooooooooooo.",
    ".offffffffffffo.",
    ".ofoffffffffffo.",
    ".offofffffffffo.",
    ".offfoffffffffo.",
    ".offofffffffffo.",
    ".ofoffffffffffo.",
    ".offffffffffffo.",
    ".offfffoooooffo.",
    ".offffffffffffo.",
    ".oooooooooooooo.",
    "................",
    "................",
  ],
  lock: [
    "................",
    "................",
    ".....ffffff.....",
    "....ffffffff....",
    "...fff....fff...",
    "...ff......ff...",
    "...ff......ff...",
    ".oooooooooooooo.",
    ".offffffffffffo.",
    ".offffffffffffo.",
    ".offfffoofffffo.",
    ".offfffoofffffo.",
    ".offffffffffffo.",
    ".osssssssssssso.",
    ".oooooooooooooo.",
    "................",
  ],
};

function pixelSVG(rows) {
  const h = rows.length;
  const w = rows[0].length;
  let rects = "";
  rows.forEach((row, y) => {
    // merge horizontal runs of the same colour into one rect
    let x = 0;
    while (x < w) {
      const ch = row[x];
      let run = 1;
      while (x + run < w && row[x + run] === ch) run++;
      if (ch !== ".") {
        rects += `<rect class="px-${ch}" x="${x}" y="${y}" width="${run}" height="1"/>`;
      }
      x += run;
    }
  });
  return `<svg viewBox="0 0 ${w} ${h}" shape-rendering="crispEdges" aria-hidden="true" focusable="false">${rects}</svg>`;
}

document.querySelectorAll("[data-icon]").forEach((el) => {
  const rows = ICONS[el.dataset.icon];
  if (rows) el.innerHTML = pixelSVG(rows);
});
