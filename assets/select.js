/* Page-select interactions: hover/focus to preview, click to pick,
   arrow keys to move the cursor, tap-once-to-preview on touch. */
(() => {
  const roster = document.getElementById("roster");
  const bars = [...roster.querySelectorAll(".bar")];
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let lastPointer = "mouse";
  let picking = false;

  roster.style.setProperty("--n", bars.length);

  // Tell the CSS how many lines each title has and how long the
  // longest line is, so it can place the title.
  let maxLines = 1;
  let maxChars = 1;
  bars.forEach((bar) => {
    const label = bar.querySelector(".label > span");
    const lines = label.innerHTML.split(/<br\s*\/?>/i).map((l) => l.replace(/<[^>]*>/g, "").trim());
    const chars = Math.max(...lines.map((l) => l.length));
    bar.style.setProperty("--lines", lines.length);
    bar.style.setProperty("--chars", chars);
    maxLines = Math.max(maxLines, lines.length);
    maxChars = Math.max(maxChars, chars);
  });
  // ...and the biggest title, so every title gets the same font size.
  roster.style.setProperty("--max-lines", maxLines);
  roster.style.setProperty("--max-chars", maxChars);

  // Embers for smouldering (teaser) bars: random size, position, speed, drift.
  roster.querySelectorAll(".embers").forEach((box) => {
    for (let i = 0; i < 18; i++) {
      const e = document.createElement("span");
      e.className = "ember";
      const r = (min, max) => (min + Math.random() * (max - min)).toFixed(2);
      e.style.setProperty("--x", `${r(8, 92)}%`);
      e.style.setProperty("--s", `${Math.random() < 0.3 ? 6 : Math.random() < 0.5 ? 4 : 2}px`);
      e.style.setProperty("--d", `${r(3.5, 7)}s`);
      e.style.setProperty("--delay", `${r(-7, 0)}s`);
      e.style.setProperty("--drift", `${r(-24, 24)}px`);
      e.style.setProperty("--rest-y", `${r(4, 60)}%`);
      box.appendChild(e);
    }
  });

  // Typewriter: the real text stays for screen readers, a typed copy is shown.
  const typers = new Map();
  bars.forEach((bar) => {
    const text = bar.querySelector(".info-text");
    if (!text) return;
    const typed = document.createElement("span");
    typed.className = "info-typed";
    typed.setAttribute("aria-hidden", "true");
    text.after(typed);
    text.classList.add("sr-only");
    typers.set(bar, { full: text.textContent.trim(), typed, timer: null });
  });

  function type(bar, on) {
    const t = typers.get(bar);
    if (!t) return;
    clearTimeout(t.timer);
    if (!on) { t.typed.textContent = ""; return; }
    if (reduceMotion) { t.typed.textContent = t.full; return; }
    let i = 0;
    const step = () => {
      t.typed.textContent = t.full.slice(0, ++i);
      if (i < t.full.length) t.timer = setTimeout(step, 22);
    };
    t.timer = setTimeout(step, 220); // wait for the bar to open up
  }

  function activate(bar) {
    if (picking) return;
    bars.forEach((b) => {
      const on = b === bar;
      if (on !== b.classList.contains("is-active")) type(b, on);
      b.classList.toggle("is-active", on);
    });
    roster.classList.toggle("has-active", Boolean(bar));
  }

  window.addEventListener("pointerdown", (e) => { lastPointer = e.pointerType; }, true);

  bars.forEach((bar) => {
    bar.addEventListener("pointerenter", (e) => {
      if (e.pointerType !== "touch") activate(bar);
    });
    bar.addEventListener("focus", () => activate(bar));

    bar.addEventListener("click", (e) => {
      // Touch: first tap previews, second tap picks.
      if (lastPointer === "touch" && !bar.classList.contains("is-active")) {
        e.preventDefault();
        activate(bar);
        return;
      }
      if (bar.classList.contains("locked")) {
        deny(bar);
        return;
      }
      // Let ctrl/cmd/shift-click open new tabs as normal.
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      if (reduceMotion) return;
      e.preventDefault();
      pick(bar);
    });

    bar.addEventListener("keydown", (e) => {
      if ((e.key === "Enter" || e.key === " ") && bar.classList.contains("locked")) {
        e.preventDefault();
        deny(bar);
      }
    });
  });

  roster.addEventListener("pointerleave", () => {
    const focused = bars.includes(document.activeElement) ? document.activeElement : null;
    activate(focused);
  });
  roster.addEventListener("focusout", (e) => {
    if (!roster.contains(e.relatedTarget)) activate(null);
  });

  // Arrow keys move the selection cursor.
  document.addEventListener("keydown", (e) => {
    const keys = { ArrowLeft: -1, ArrowUp: -1, ArrowRight: 1, ArrowDown: 1 };
    if (!(e.key in keys) || picking) return;
    e.preventDefault();
    const current = bars.findIndex((b) => b.classList.contains("is-active"));
    const next = current === -1
      ? (keys[e.key] > 0 ? 0 : bars.length - 1)
      : (current + keys[e.key] + bars.length) % bars.length;
    bars[next].focus();
  });

  function deny(bar) {
    bar.classList.remove("denied");
    void bar.offsetWidth; // restart animation
    bar.classList.add("denied");
  }

  function pick(bar) {
    picking = true;
    bars.forEach((b) => b.classList.toggle("is-active", b === bar));
    bar.classList.add("chosen");
    setTimeout(() => { window.location.href = bar.href; }, 520);
  }

  // Coming back via the browser's back button: reset the screen.
  window.addEventListener("pageshow", (e) => {
    if (!e.persisted) return;
    picking = false;
    bars.forEach((b) => b.classList.remove("chosen"));
    activate(null);
  });
})();
