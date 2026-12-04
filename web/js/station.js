import { esc, loadTrail, loadWallet } from "./trail.js";
import { markCollected, renderProgress } from "./progress.js";

const root = document.getElementById("station");
const progressEl = document.getElementById("progress");
const id = Number(new URLSearchParams(location.search).get("id"));

const [{ habitats, sources }, wallet] = await Promise.all([loadTrail(), loadWallet()]);
const h = habitats.find((x) => x.habitat_id === id);
renderProgress(progressEl, habitats.length);

if (!h) {
  root.innerHTML = `<p>Unknown station.</p><a class="btn" href="index.html">Back to the map</a>`;
} else {
  document.title = `NaturTrail: ${h.name}`;
  root.innerHTML = `
    <section class="step" id="step-story">
      ${heading("")}
      ${habitatCard(h.habitat_card)}
      ${animals(h.animals)}
      ${seasonality(h.seasonality)}
      ${(h.charts ?? []).map(chart).join("")}
      ${credits(h, sources)}
      <a class="btn" href="#quiz">Take quiz</a>
      <a class="btn ghost" href="index.html">Back to the map</a>
    </section>
    <section class="step" id="step-quiz" hidden>
      ${heading(" · Quiz")}
      <form class="panel" id="quiz">
        <p class="muted small">${quizIntro(h.quiz.length)} to earn this station's card.</p>
      </form>
      <a class="btn ghost" href="#">Back to the story</a>
    </section>`;
  renderQuiz(document.getElementById("quiz"), h.quiz);
  // Steps live in the URL hash so the phone's back button moves between them.
  showStep();
  addEventListener("hashchange", showStep);
}

function showStep() {
  const quiz = location.hash === "#quiz";
  document.getElementById("step-story").hidden = quiz;
  document.getElementById("step-quiz").hidden = !quiz;
  scrollTo(0, 0);
}

function heading(suffix) {
  return `
    <section>
      <p class="eyebrow">Station ${h.habitat_id} of ${habitats.length} · ${esc(h.biome)}${suffix}</p>
      <h1>${esc(h.name)}</h1>
      ${statusBadges(h.animals)}
    </section>`;
}

function statusBadges(list) {
  const items = list.flatMap((a) =>
    (a.status ?? []).map(
      (s) => `<li class="status ${esc(s.level)}">${esc(a.names.en)}: ${esc(s.label)}</li>`,
    ),
  );
  return items.length ? `<ul class="statuses">${items.join("")}</ul>` : "";
}

function quizIntro(count) {
  return count === 1 ? "Answer the question" : `Answer all ${count} questions`;
}

function habitatCard(card) {
  if (!card) return "";
  const facts = (card.facts ?? []).map((f) => `<li>${esc(f.text)}</li>`).join("");
  return `
    <section class="panel">
      <h2>The habitat</h2>
      ${paragraph(card.kid_text)}
      <ul class="facts">${facts}</ul>
    </section>`;
}

function paragraph(text) {
  return text ? `<p>${esc(text)}</p>` : "";
}

function animals(list) {
  const items = list
    .map(
      (a) => `
      <div class="animal">
        <strong>${esc(a.names.en)}</strong>
        <div class="small muted"><i>${esc(a.scientific_name)}</i></div>
        ${paragraph(a.description)}
        ${animalNote("Seen here", a.observation)}
        ${animalNote("Fun fact", a.fun_fact)}
        ${a.sensitive ? `<div class="tag">Protected, please don't disturb</div>` : ""}
      </div>`,
    )
    .join("");
  return `<section class="panel"><h2>Who lives here</h2><div class="animals">${items}</div></section>`;
}

function animalNote(label, text) {
  if (!text) return "";
  return `<div><p class="eyebrow">${label}</p><p>${esc(text)}</p></div>`;
}

function seasonality(s) {
  if (!s) return "";
  const months = Array.from({ length: 12 }, (_, i) => new Date(2000, i));
  const format = (date, month) => date.toLocaleString("en-US", { month });
  const peak = months[s.monthly_counts.indexOf(Math.max(...s.monthly_counts))];
  const total = s.monthly_counts.reduce((sum, count) => sum + count, 0);
  return chart({
    title: "When is it seen?",
    units: "observations",
    source: s.source,
    note: `Most reports in ${format(peak, "long")}. Based on ${total} observations in ${s.area}, all years added together.`,
    series: s.monthly_counts.map((value, i) => ({ label: format(months[i], "short"), value })),
  });
}

// Bar charts only for now; other chart kinds get added once issue #18 fixes the chart data.
function chart(c) {
  const max = Math.max(...c.series.map((s) => s.value), 1);
  const barW = 300 / c.series.length;
  const bars = c.series
    .map((s, i) => {
      const hgt = (s.value / max) * 120;
      const x = i * barW + 6;
      return `
        <rect x="${x}" y="${130 - hgt}" width="${barW - 12}" height="${hgt}" rx="3">
          <title>${esc(s.label)}: ${s.value} ${esc(c.units)}</title></rect>
        <text x="${x + (barW - 12) / 2}" y="146" text-anchor="middle">${esc(s.label)}</text>`;
    })
    .join("");
  return `
    <section class="panel chart">
      <h2>${esc(c.title)}</h2>
      ${paragraph(c.note)}
      <svg viewBox="0 0 300 150" role="img" aria-label="${esc(c.title)}">${bars}</svg>
      <p class="source">Units: ${esc(c.units)} · Source: ${esc(c.source)}</p>
    </section>`;
}

// Answers are checked on Submit; wrong ones can be changed and resubmitted.
function renderQuiz(form, questions) {
  const blocks = questions.map((q, qi) => {
    const block = document.createElement("fieldset");
    block.className = "question";
    block.innerHTML = `
      <legend><strong>${qi + 1}.</strong> ${esc(q.q)}</legend>
      ${q.options
        .map(
          (o, oi) => `
          <label class="opt"><input type="radio" name="q${qi}" value="${oi}"> ${esc(o)}</label>`,
        )
        .join("")}
      <p class="retry" hidden>Not quite, try again.</p>`;
    block.addEventListener("change", () => {
      block.querySelectorAll(".opt").forEach((l) => l.classList.remove("wrong"));
      block.querySelector(".retry").hidden = true;
      updateSubmit();
    });
    form.appendChild(block);
    return block;
  });

  const submit = document.createElement("button");
  submit.className = "btn";
  submit.type = "submit";
  submit.textContent = "Submit";
  form.appendChild(submit);

  function updateSubmit() {
    submit.disabled = !blocks.every((b) => b.querySelector("input:checked"));
  }
  updateSubmit();

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    let allRight = true;
    questions.forEach((q, qi) => {
      const block = blocks[qi];
      const picked = block.querySelector("input:checked");
      const label = picked.closest(".opt");
      const retry = block.querySelector(".retry");
      if (Number(picked.value) === q.answer) {
        label.classList.add("right");
        block.querySelectorAll("input").forEach((input) => (input.disabled = true));
        retry.hidden = true;
      } else {
        allRight = false;
        label.classList.add("wrong");
        retry.hidden = false;
      }
    });
    if (allRight) showReward();
  });
}

function showReward() {
  markCollected(h.habitat_id);
  renderProgress(progressEl, habitats.length);
  const card = h.collectible_card;
  const pass = wallet[h.habitat_id] ?? {};
  const dialog = document.getElementById("reward");
  dialog.innerHTML = `
    <h2>You've earned a card!</h2>
    <div class="collectible">
      <p class="eyebrow">Card ${h.habitat_id} of ${habitats.length}</p>
      <h2>${esc(card.names.en)}</h2>
      <p class="small"><i>${esc(card.scientific_name)}</i></p>
      ${paragraph(card.kid_fact)}
    </div>
    <div class="wallet">
      ${walletButton("apple", "Add to Apple Wallet", pass.apple)}
      ${walletButton("google", "Add to Google Wallet", pass.google)}
      <a class="btn ghost" href="index.html">Back to the map</a>
    </div>`;
  dialog.querySelectorAll("[data-demo-pass]").forEach((btn) => {
    btn.addEventListener("click", () => openDemoPass(btn.dataset.demoPass));
  });
  dialog.showModal();
}

// Unsigned passes can't be installed, so until `python -m pipeline wallet` signs them
// the buttons open an on-page preview instead.
function walletButton(kind, label, href) {
  return href
    ? `<a class="btn" href="${esc(href)}">${label}</a>`
    : `<button class="btn" data-demo-pass="${kind}">${label}</button>`;
}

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

function credits(habitat, allSources) {
  const used = new Set([
    ...(habitat.habitat_card?.facts ?? []).map((f) => f.source),
    ...(habitat.charts ?? []).map((c) => c.source),
    ...(habitat.seasonality ? [habitat.seasonality.source] : []),
    ...habitat.animals.flatMap((a) => a.sources ?? []),
    ...habitat.animals.flatMap((a) => (a.status ?? []).map((s) => s.source)),
    ...habitat.quiz.map((q) => q.source),
  ]);
  const items = allSources
    .filter((s) => used.has(s.id))
    .map((s) => `<li><a href="${esc(s.url)}">${esc(s.title)}</a> (${esc(s.licence)})</li>`)
    .join("");
  return `<section class="panel"><h2>Data from</h2><ul class="facts small">${items}</ul></section>`;
}
