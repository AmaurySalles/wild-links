import { esc, loadTrail, stationUrl } from "./trail.js";
import { collected, renderProgress } from "./progress.js";

const { habitats, route } = await loadTrail();
const done = collected();
renderProgress(document.getElementById("progress"), habitats.length);

const map = L.map("map");
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

if (route) {
  L.geoJSON(route, { style: { color: "#1d6f8a", weight: 4, dashArray: "6 8" } }).addTo(map);
}

const markers = habitats.map((h) => {
  const [lon, lat] = h.lonlat;
  const icon = L.divIcon({
    className: "",
    html: `<div class="marker${done.has(h.habitat_id) ? " collected" : ""}">${h.habitat_id}</div>`,
    iconSize: [30, 30],
  });
  return L.marker([lat, lon], { icon, title: h.name })
    .bindPopup(
      `<strong>${esc(h.name)}</strong><br>${esc(h.biome)}<br>` +
        `<a href="${stationUrl(h.habitat_id)}">Open station</a>`,
    )
    .addTo(map);
});

map.fitBounds(L.featureGroup(markers).getBounds(), { padding: [30, 30] });
