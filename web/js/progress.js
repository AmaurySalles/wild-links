// Collected cards live in this browser only; storage can be blocked (private mode), so fail soft.
const KEY = "wild-links:collected";

export function collected() {
  try {
    return new Set(JSON.parse(localStorage.getItem(KEY) ?? "[]"));
  } catch {
    return new Set();
  }
}

export function markCollected(habitatId) {
  const ids = collected();
  ids.add(habitatId);
  try {
    localStorage.setItem(KEY, JSON.stringify([...ids]));
  } catch {
    // progress just won't persist
  }
  return ids;
}

export function renderProgress(el, total) {
  const n = collected().size;
  el.innerHTML = `
    <div class="progress-bar"><span style="width:${(100 * n) / total}%"></span></div>
    <span>${n}/${total} cards</span>`;
}
