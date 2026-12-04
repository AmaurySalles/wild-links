// The only data the app reads. The site is served from web/, so once issue #17 lands, copy
// data/trail/trail-stops-v2.geojson to web/data/ and point this at "data/trail-stops-v2.geojson".
const DATA_URL = "fixtures/trail-stops-v2.geojson";
const WALLET_URL = "wallet/manifest.json";

export async function loadTrail() {
  const res = await fetch(DATA_URL);
  if (!res.ok) throw new Error(`Could not load ${DATA_URL}: ${res.status}`);
  const geojson = await res.json();
  const habitats = geojson.features
    .filter((f) => f.geometry.type === "Point")
    .map((f) => ({ ...f.properties, lonlat: f.geometry.coordinates }))
    .sort((a, b) => a.habitat_id - b.habitat_id);
  const route = geojson.features.find((f) => f.geometry.type === "LineString") ?? null;
  return { habitats, route, sources: geojson.sources ?? [] };
}

// Missing manifest just means no wallet passes have been built yet.
export async function loadWallet() {
  try {
    const res = await fetch(WALLET_URL);
    return res.ok ? await res.json() : {};
  } catch {
    return {};
  }
}

export function stationUrl(habitatId) {
  return `station.html?id=${habitatId}`;
}

export function esc(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}
