import { esc, loadTrail, stationUrl } from "./trail.js";
import { collected, renderProgress } from "./progress.js";

// Drawn by `python -m pipeline map`; Leaflet only pans and zooms it, no tile provider.
const MAP_URL = "img/trail-map.svg";

const [{ habitats, route }, svg] = await Promise.all([loadTrail(), loadSvg(MAP_URL)]);
const done = collected();
renderProgress(document.getElementById("progress"), habitats.length);

// Same frame as the SVG: metres east of lon0 and south of lat0. CRS.Simple has y pointing up.
const [, , width, height] = svg.getAttribute("viewBox").split(" ").map(Number);
const { lon0, lat0, mx, my } = Object.fromEntries(
  Object.entries(svg.dataset).map(([k, v]) => [k, Number(v)]),
);
const toLatLng = ([lon, lat]) => L.latLng(-(lat0 - lat) * my, (lon - lon0) * mx);
const bounds = L.latLngBounds([-height, 0], [0, width]);

const map = L.map("map", {
  crs: L.CRS.Simple,
  minZoom: -3,
  maxZoom: 1.5,
  zoomSnap: 0.25,
  zoomDelta: 0.5,
  maxBounds: bounds.pad(0.05),
  maxBoundsViscosity: 1,
});
map.attributionControl.setPrefix(false);
L.svgOverlay(svg, bounds, {
  attribution:
    'Drawn from <a href="https://data.public.lu/en/datasets/lis-l-land-cover-2018-2021-2024/">LIS-L land cover</a>' +
    " and AGE watercourses (CC0)",
}).addTo(map);

if (route) {
  L.polyline(route.geometry.coordinates.map(toLatLng), {
    className: "trail-route",
    weight: 4,
    dashArray: "0 10",
    lineCap: "round",
    interactive: false,
  }).addTo(map);
}

const markers = habitats.map((h) => {
  const icon = L.divIcon({
    className: "",
    html: `<div class="stop${done.has(h.habitat_id) ? " collected" : ""}">${h.habitat_id}</div>`,
    iconSize: [30, 30],
  });
  return L.marker(toLatLng(h.lonlat), { icon, title: h.name })
    .bindPopup(
      `<strong>${esc(h.name)}</strong><br>${esc(h.biome)}<br>` +
        `<a href="${stationUrl(h.habitat_id)}">Open station</a>`,
    )
    .addTo(map);
});

// Never zoom out past the sheet's edges, so a portrait phone shows paper, not empty bands.
const coverSheet = () => map.setMinZoom(map.getBoundsZoom(bounds, true));
coverSheet();
map.on("resize", coverSheet);
map.fitBounds(L.featureGroup(markers).getBounds(), { padding: [30, 30] });

async function loadSvg(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Could not load ${url}: ${res.status}`);
  return new DOMParser().parseFromString(await res.text(), "image/svg+xml").documentElement;
}
