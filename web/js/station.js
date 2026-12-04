import { esc, loadTrail, loadWallet } from "./trail.js";
import { collected, markCollected } from "./progress.js";

const root = document.getElementById("station");
const header = document.getElementById("site-header");
const id = Number(new URLSearchParams(location.search).get("id"));

const [{ habitats, sources }, wallet] = await Promise.all([loadTrail(), loadWallet()]);
const h = habitats.find((x) => x.habitat_id === id);
const story = h?.story ?? {};
const animal = h?.animals[0];
const name = h?.collectible_card.names.en;
// Screen colours default to the kingfisher's; a story can override any of them.
const tones = { hero: "cream", profile: "ink", sightings: "blue", stat: "ink", comparisons: [], ...story.tones };

const ARROW_RIGHT = `<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const ARROW_DOWN = `<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 4v12M5 11l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const CHECK = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 12.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;

if (!h) {
  root.innerHTML = `
    <section class="screen" data-tone="ink">
      <h2 class="title">Unknown station.</h2>
      <a class="cta" href="index.html">Back to the map <span class="cta-icon">${ARROW_RIGHT}</span></a>
    </section>`;
} else {
  document.title = `NaturTrail: ${name}`;
  header.dataset.tone = tones.hero;
  const storyScreens = [
    hero(),
    profile(),
    sightings(),
    stat(),
    ...(story.comparisons ?? []).map(comparison),
    quizIntro(),
  ].filter(Boolean);
  root.innerHTML = `
    <div class="step" id="step-story">
      ${storyScreens
        .map((html, i) => html.replace("<section", `<section id="s${i + 1}"`))
        .map((html, i, all) => html.replace("<!--scroll-->", i < all.length - 1 ? scrollLink(i + 2) : ""))
        .join("")}
      ${credits()}
    </div>
    <div class="step" id="step-quiz" hidden>${question()}</div>
    <div class="step" id="step-got-it" hidden>${gotIt()}</div>
    <div class="step" id="step-card" hidden>${cardOverview()}</div>`;
  wireQuiz(document.getElementById("quiz"));
  document.querySelector("[data-wallet]")?.addEventListener("click", addToWallet);
  // Steps live in the URL hash so the phone's back button moves between them.
  showStep();
  addEventListener("hashchange", showStep);
}

function showStep() {
  const wanted = location.hash.slice(1);
  const earned = collected().has(h.habitat_id);
  const step = wanted === "quiz" || (earned && (wanted === "got-it" || wanted === "card")) ? wanted : "story";
  for (const el of root.querySelectorAll(".step")) el.hidden = el.id !== `step-${step}`;
  if (step !== "story" || !wanted.startsWith("s")) scrollTo(0, 0);
  root.querySelector("[data-collected-count]").textContent = collected().size;
}

function scrollLink(next) {
  return `<a class="scroll" href="#s${next}"><span class="scroll-label">Scroll</span> <span class="scroll-icon">${ARROW_DOWN}</span></a>`;
}

function hero() {
  const status = animal.status?.[0];
  return `
    <section class="screen hero" data-tone="${tones.hero}">
      <div class="hero-art">
        ${story.hero_image ? `<img src="${esc(story.hero_image)}" alt="">` : ""}
        ${status ? badge(status.level, story.badge_side) : ""}
      </div>
      <h1 class="display">${esc(name)}</h1>
      ${text(story.tagline, "lead")}
      <!--scroll-->
    </section>`;
}

function badge(level, side = "left") {
  const points = Array.from({ length: 32 }, (_, i) => {
    const r = i % 2 ? 41 : 50;
    const a = (Math.PI * i) / 16;
    return `${(50 + r * Math.sin(a)).toFixed(1)},${(50 - r * Math.cos(a)).toFixed(1)}`;
  }).join(" ");
  return `
    <div class="badge ${esc(side)}" data-level="${esc(level)}">
      <svg viewBox="0 0 100 100" aria-hidden="true"><polygon points="${points}"/></svg>
      <span>${esc(level.replace("-", " "))}</span>
    </div>`;
}

function profile() {
  const tags = (story.tags ?? []).map((t) => `<li>${esc(t)}</li>`).join("");
  const photo = story.photo
    ? `<figure class="photo ${esc(story.photo.layout ?? "")}">
        <img src="${esc(story.photo.url)}" alt="Photo of a ${esc(name.toLowerCase())}">
        <figcaption>Photo ${esc(story.photo.credit)}</figcaption>
      </figure>`
    : "";
  return `
    <section class="screen profile" data-tone="${tones.profile}">
      <h2 class="title">${esc(name)}</h2>
      <p class="sci">${esc(animal.scientific_name)}</p>
      ${tags ? `<ul class="tags">${tags}</ul>` : ""}
      ${text(animal.description, "lead")}
      ${photo}
      <!--scroll-->
    </section>`;
}

function sightings() {
  const s = h.seasonality;
  if (!s) return "";
  const copy = story.sightings ?? {
    eyebrow: `${name} sightings · ${s.area}`,
    title: "When is it seen?",
  };
  const fetched = new Date(s.fetched).toLocaleString("en-GB", { month: "short", year: "numeric" });
  const src = sources.find((x) => x.id === s.source);
  return `
    <section class="screen sightings" data-tone="${tones.sightings}">
      ${eyebrow(copy.eyebrow)}
      <h2 class="title">${esc(copy.title)}</h2>
      ${text(copy.text, "lead")}
      <div class="chart-head">
        <p class="chip">Observations</p>
        ${copy.legend ? `<p class="legend"><span class="legend-swatch"></span>${esc(copy.legend)}</p>` : ""}
      </div>
      ${barChart(s.monthly_counts, copy.highlight)}
      <p class="chart-source">Source: ${src ? `<a href="${esc(src.url)}">iNaturalist</a>` : esc(s.source)},
        observations in ${esc(s.area)} (${esc(fetched)})</p>
      <!--scroll-->
    </section>`;
}

function barChart(counts, highlight) {
  const W = 342, top = 26, base = 226, left = 30;
  const slot = (W - left) / counts.length;
  const barW = slot * 0.64;
  const max = Math.max(...counts, 1);
  const step = [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000].find((s) => Math.ceil(max / s) <= 4) ?? 1000;
  const yMax = Math.ceil(max / step) * step;
  const y = (v) => base - ((base - top) * v) / yMax;
  const months = counts.map((_, i) => new Date(2000, i));
  const ticks = Array.from({ length: yMax / step + 1 }, (_, i) => i * step)
    .map((v) => `<text class="tick" x="${left - 10}" y="${y(v) + 4}" text-anchor="end">${v}</text>
      <path class="tick-mark" d="M${left - 7} ${y(v)}h4"/>`)
    .join("");
  const peak = counts.indexOf(max);
  const bars = counts
    .map((v, i) => {
      const x = left + i * slot + (slot - barW) / 2;
      const month = months[i].toLocaleString("en-GB", { month: "long" });
      return `
        <rect class="bar" x="${x}" y="${y(v)}" width="${barW}" height="${base - y(v)}" rx="2">
          <title>${month}: ${v} observations</title></rect>
        <text class="month" x="${x + barW / 2}" y="${base + 20}" text-anchor="middle">${months[i].toLocaleString("en-GB", { month: "narrow" })}</text>
        ${i === peak ? `<text class="peak" x="${x + barW / 2}" y="${y(v) - 6}" text-anchor="middle">${v}</text>` : ""}`;
    })
    .join("");
  const band = highlight
    ? `<rect class="band" x="${left + (highlight.from - 1) * slot + 1}" y="${top - 22}"
         width="${(highlight.to - highlight.from + 1) * slot - 2}" height="${base - top + 22}" rx="8"/>
       <text class="band-label" x="${left + ((highlight.from - 1 + highlight.to) * slot) / 2}" y="${top}"
         text-anchor="middle">${esc(highlight.label)}</text>`
    : "";
  return `
    <svg class="chart" viewBox="0 0 ${W} ${base + 28}" role="img" aria-label="${esc(name)} observations per month">
      ${band}${ticks}
      <path class="axis" d="M${left - 3} ${base}H${W}"/>
      ${bars}
    </svg>`;
}

function stat() {
  if (!story.stat) return "";
  return `
    <section class="screen stat" data-tone="${tones.stat}">
      ${art(story.stat.image)}
      ${story.stat.title
        ? `<h2 class="display stat-title">${esc(story.stat.title)}</h2>`
        : `<p class="stat-value">${esc(story.stat.value)}</p>`}
      ${text(story.stat.text, "lead")}
      <!--scroll-->
    </section>`;
}

// Comparison screens alternate colour and whether the picture comes first.
function comparison(c, i) {
  const words = `${eyebrow(c.eyebrow)}<h2 class="title${c.large ? "" : " title-m"}">${esc(c.title)}</h2>${text(c.text, "lead")}`;
  const imageFirst = i % 2 === 1;
  const tone = tones.comparisons[i] ?? (imageFirst ? "lime" : "tomato");
  return `
    <section class="screen comparison${imageFirst ? " image-first" : ""}" data-tone="${tone}">
      ${imageFirst ? `${art(c.image)}<div class="words">${words}</div>` : `<div class="words">${words}</div>${art(c.image)}`}
      <!--scroll-->
    </section>`;
}

function art(src) {
  return src ? `<div class="art"><img src="${esc(src)}" alt=""></div>` : "";
}

function quizIntro() {
  const copy = story.quiz_intro ?? { title: "Take the quiz" };
  return `
    <section class="screen quiz-intro" data-tone="ink">
      ${eyebrow("Quiz time · 30 seconds")}
      <h2 class="title title-xl">${esc(copy.title)}</h2>
      ${text(copy.text, "lead muted")}
      ${cardImage("tilted")}
      <a class="cta" href="#quiz">Let’s find out <span class="cta-icon">${ARROW_RIGHT}</span></a>
    </section>`;
}

function cardImage(variant) {
  return story.card_image
    ? `<img class="card-art ${variant}" src="${esc(story.card_image)}" alt="${esc(name)} card">`
    : `<div class="card-art card-plain ${variant}"><strong>${esc(name)}</strong><i>${esc(h.collectible_card.scientific_name)}</i></div>`;
}

function question() {
  const q = h.quiz[0];
  const copy = story.question ?? { title: q.q, options: q.options };
  const options = copy.options
    .map(
      (o, i) => `
      <label class="opt">
        <input type="radio" name="answer" value="${i}">
        <span>${String.fromCharCode(65 + i)} · ${esc(o)}</span>
      </label>`,
    )
    .join("");
  return `
    <section class="screen question" data-tone="ink">
      ${eyebrow("Your question")}
      <h2 class="title">${esc(copy.title)}</h2>
      ${text(copy.text, "lead muted")}
      <form id="quiz">
        <fieldset>
          <legend class="visually-hidden">${esc(copy.title)}</legend>
          ${options}
        </fieldset>
        <p class="retry" role="status" hidden>Not quite, try again.</p>
        <button class="cta cta-outline" type="submit" disabled>Check my answer
          <span class="cta-icon">${ARROW_RIGHT}</span></button>
      </form>
    </section>`;
}

// A wrong answer can be changed and checked again.
function wireQuiz(form) {
  const submit = form.querySelector("button");
  const retry = form.querySelector(".retry");
  form.addEventListener("change", () => {
    form.querySelectorAll(".opt").forEach((l) => l.classList.remove("wrong"));
    retry.hidden = true;
    submit.disabled = !form.querySelector("input:checked");
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const picked = form.querySelector("input:checked");
    if (Number(picked.value) === h.quiz[0].answer) {
      markCollected(h.habitat_id);
      location.hash = "got-it";
    } else {
      picked.closest(".opt").classList.add("wrong");
      retry.hidden = false;
    }
  });
}

function gotIt() {
  return `
    <section class="screen got-it" data-tone="lime">
      <div class="result">
        <span class="check">${CHECK}</span>
        <h2 class="title">You got it!</h2>
        ${text(story.correct?.text)}
        ${cardImage("small")}
      </div>
      <a class="cta" href="#card">Claim your card <span class="cta-icon">${ARROW_RIGHT}</span></a>
    </section>`;
}

function cardOverview() {
  return `
    <section class="screen card-overview" data-tone="ink">
      <p class="eyebrow plain">Card <span data-collected-count></span> of ${habitats.length} collected</p>
      <h2 class="title title-s">Your ${esc(story.short_name ?? name.toLowerCase())} card</h2>
      ${cardImage("large")}
      <div class="actions">
        <button class="cta" type="button" data-wallet>Add to wallet <span class="cta-icon">${ARROW_RIGHT}</span></button>
        <a class="text-link" href="#">Back to the story</a>
      </div>
    </section>`;
}

function eyebrow(label, variant = "") {
  return label ? `<p class="eyebrow ${variant}">${esc(label)}</p>` : "";
}

function text(value, cls = "") {
  return value ? `<p class="${cls}">${esc(value)}</p>` : "";
}

// One button: Apple devices get the Apple pass, everything else the Google one.
function addToWallet() {
  const kind = /iPhone|iPad|Macintosh/.test(navigator.userAgent) ? "apple" : "google";
  const href = (wallet[h.habitat_id] ?? {})[kind];
  if (href) location.href = href;
  else openDemoPass(kind);
}

// Unsigned passes can't be installed, so until `python -m pipeline wallet` signs them
// the button opens an on-page preview instead.
function openDemoPass(kind) {
  const card = h.collectible_card;
  const barcode = `wildlinks:card:${h.habitat_id}`;
  const dialog = document.getElementById("demo-pass");
  dialog.className = `modal demo-pass ${kind}`;
  dialog.innerHTML = `
    <p class="demo-note">Demo preview of the ${kind === "apple" ? "Apple" : "Google"}
      Wallet pass. Real passes need signing.</p>
    <div class="pass">
      <div class="pass-top">
        <span>NaturTrail Lëtzebuerg</span>
        <span>Card ${h.habitat_id} of ${habitats.length}</span>
      </div>
      <div>
        <p class="pass-label">Animal</p>
        <p class="pass-primary">${esc(card.names.en)}</p>
      </div>
      <div class="pass-row">
        <div><p class="pass-label">Station</p><p>${esc(h.name)}</p></div>
        <div><p class="pass-label">Habitat</p><p>${esc(h.biome)}</p></div>
      </div>
      <div class="pass-qr"></div>
      <p class="pass-label pass-code">${barcode}</p>
    </div>
    <form method="dialog"><button class="btn">Done</button></form>`;
  // The QR library is a CDN script; offline the preview just shows the code text.
  if (window.QRCode) {
    new QRCode(dialog.querySelector(".pass-qr"), { text: barcode, width: 128, height: 128 });
  }
  dialog.showModal();
}

function credits() {
  const used = new Set([
    ...(h.seasonality ? [h.seasonality.source] : []),
    ...(story.photo ? [story.photo.source] : []),
    ...h.animals.flatMap((a) => a.sources ?? []),
    ...h.animals.flatMap((a) => (a.status ?? []).map((s) => s.source)),
    ...h.quiz.map((q) => q.source),
  ]);
  const items = sources
    .filter((s) => used.has(s.id))
    .map((s) => `<li><a href="${esc(s.url)}">${esc(s.title)}</a> (${esc(s.licence)})</li>`)
    .join("");
  return `<footer class="credits" data-tone="ink"><p class="eyebrow plain">Data from</p><ul>${items}</ul></footer>`;
}
