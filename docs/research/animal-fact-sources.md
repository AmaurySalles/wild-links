# Where Animal card facts come from, and under which licences

Probed live on 2026-12-03. Answers issue #7 (part of #2). The probe scripts are not committed. Each endpoint below was called for Turdus merula, Ardea cinerea and Alcedo atthis, and most were also called for Podarcis muralis, Pipistrellus pipistrellus, Salmo trutta, Cottus rhenanus and Pacifastacus leniusculus.

The pipeline is keyed by the **GBIF backbone key**. Every other ID is reached from it:

```
GBIF key ──(Wikidata P846 haswbstatement)──> QID ──> P3151 iNat taxon id, P627 IUCN id, P830 EOL id,
                                                     sitelinks {lb,fr,de,en}wiki (exact Wikipedia titles)
```

| Species | GBIF key | Wikidata | iNat taxon |
|---|---|---|---|
| Turdus merula | 2490719 | Q25234 | 12716 |
| Ardea cinerea | 9797180 | Q25273 | 4954 |
| Alcedo atthis | 2475532 | Q79915 | 2599 |
| Podarcis muralis | 2469188 | Q186615 | 55990 |
| Pipistrellus pipistrellus | 5218465 | Q176901 | 40364 |
| Salmo trutta | 8215487 | Q2857311 | 47518 |
| Cottus rhenanus | 2334183 | Q2147688 | 98586 |
| Pacifastacus leniusculus | 2226990 | Q693000 | 53708 |

## 1. Field → source → endpoint → licence → coverage

| Field | Source | Endpoint and fields | Licence and attribution | Coverage (8 test species) |
|---|---|---|---|---|
| **LB name (birds)** | MNHNL / natur&ëmwelt "Common bird names Luxembourg" (dataset `90c3329b-7e4e-4694-bdea-23402de47459`, DOI 10.15468/tzqzqo, 592 taxa) | `GET api.gbif.org/v1/species/{key}/vernacularNames?limit=500`, then filter `language=="ltz" && source=="Common bird names Luxembourg"` (row also has `country:"LU"`) | **CC0**. Courtesy citation is `dataset.citation.text`: "Weiss J (2026). Common bird names Luxembourg. Version 1.8. National Museum of Natural History Luxembourg. https://doi.org/10.15468/tzqzqo". It describes itself as the official LB bird-name list from a natur&ëmwelt working group. | 3/3 birds: Märel, Groreeër, Äisvull |
| **LB name (non-birds)** | GBIF vernacularNames from other sources: Catalogue of Life, EUNIS, "Atlas of the reptile fauna of Luxembourg" | Same endpoint, `language=="ltz"`, any source | Source-dependent. GBIF species data is CC BY 4.0 / CC0. | Lizard: Mauer Ederes (LU reptile atlas), Feieromes / Mauer-Eidechs (CoL). Bat: Kleng Flëntermaus / Gemeng Flëntermaus. Trout: Frell. **Cottus rhenanus and the crayfish have none.** |
| LB name (alt) | Wikidata `labels.lb` | `GET www.wikidata.org/w/api.php?action=wbgetentities&ids={QID}&props=labels\|claims\|sitelinks&languages=lb\|fr\|de\|en` | **CC0**, no attribution needed | Labels for birds and trout match GBIF. Bat label is "Zwergfliedermaus", which **conflicts** with GBIF "Kleng Flëntermaus". The crayfish label is just the Latin name. **P1843 has no `lb` value for any of the 8 species.** |
| FR / DE / EN names | GBIF vernacularNames (`fra`/`deu`/`eng`) · Wikidata P1843 and labels · iNat `preferred_common_name?locale=` | See rows above. iNat: `GET api.inaturalist.org/v1/taxa/{id}?locale=fr` | GBIF/Wikidata as above. iNat names fall under iNat's Terms of Use; treat them as attribution-required. | 8/8 have DE and EN. FR is missing for Cottus on Wikidata (GBIF has "Chabot de Rhénanie"). GBIF lists many noisy variants (e.g. "Blk", "Choto machranga"), so pick by source priority. |
| **Short description** (+ habitat, diet and lifestyle as prose) | Wikipedia REST summary | `GET {lang}.wikipedia.org/api/rest_v1/page/summary/{title}` → `extract`, `extract_html`, `description`, `revision`, `content_urls.desktop.page`, `wikibase_item` | **CC BY-SA 4.0** (text). Must credit (a link to the article is enough), include a licence notice + licence link, and mark changes. **Edited or shortened text must itself be CC BY-SA 4.0.** | EN 3/3 (98–627 chars). FR is often a single sentence (98 chars for blackbird). DE is the richest. LB: kingfisher has 536 chars. Lizard has no lbwiki article. "Märel" on lbwiki is a **disambiguation page**: take titles from Wikidata sitelinks, not names. lbwiki exists for 4/8 species (3 birds + trout). |
| Description (alt) | iNat `wikipedia_summary` | `GET api.inaturalist.org/v1/taxa/{id}?locale={lang}` → `wikipedia_summary` (HTML), `wikipedia_url` | This is copied Wikipedia text, so CC BY-SA applies in the same way | EN/DE fine. **FR is broken**: it returns only `<i>Turdus merula</i>`. LB: Märel has 116 chars, Äisvull 479, lizard empty. Adds nothing over Wikipedia REST. |
| Diet (structured) | Wikidata P1034 "main food source" | wbgetentities claims | CC0 | **1/8** (kingfisher → Q27207). Not usable. |
| Habitat (structured) | Wikidata P2974 | same | CC0 | **1/8** (pipistrelle). Not usable. |
| Size / mass | Wikidata P2067 | same | CC0 | 2/8 (heron "61", unit not checked; kingfisher "4.3"). Unreliable. |
| Traits (EOL TraitBank) | EOL `eol.org/service/cypher` | Cypher API, needs token | Mixed per trait | **Returned 403 (Cloudflare)** without a token. The legacy `api/pages/1.0/{id}.json` serves old Wikipedia copies (fr CC BY-SA 3.0, 2013 revision). Skip. |
| **Photo** | iNaturalist observations in **Luxembourg** | `GET api.inaturalist.org/v1/observations?taxon_id={id}&place_id=8147&photo_license=cc0,cc-by,cc-by-sa&quality_grade=research&order_by=votes&per_page=20` → `photos[].{url,license_code,attribution}`. Replace `square` with `medium` or `large` in the URL. | Per photo: `license_code` + ready-made `attribution` string, e.g. "(c) Thierry Helminger, some rights reserved (CC BY)". CC0 gives "no rights reserved". Show the credit, the licence and a link to the observation. | Blackbird 232 LU obs, kingfisher 34, lizard 217. Several photos were taken in Luxembourg City (Rue Münster, Pafendall). |
| Photo (fallback 1) | iNat `taxon_photos` / `default_photo` | `GET /v1/taxa/{id}` → `taxon_photos[].photo.license_code` | Per photo | **default_photo is often NC/ND**: kingfisher cc-by-nc-sa, lizard cc-by-nc-nd, bat and crayfish cc-by-nc. Open-licence taxon_photos: lizard **0/12**, kingfisher 1/10, blackbird 4/9. Always filter. |
| Photo (fallback 2) | Wikimedia Commons (Wikidata P18 or the summary's `originalimage`) | `GET commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=url\|extmetadata&iiurlwidth=800&titles=File:{name}` → `extmetadata.{LicenseShortName,LicenseUrl,Artist,AttributionRequired}`, `thumburl`, `descriptionurl` | Per file. E.g. `Alcedo Atthis.jpg` is CC BY-SA 4.0 by Artemy Voikhansky. `Artist` is HTML, so strip tags. Each image has its own licence, separate from the article text. | P18 exists for 8/8. Note: the Cottus rhenanus P18 shows *Cottus gobio*. |
| **Conservation (global)** | IUCN via GBIF | `GET api.gbif.org/v1/species/{key}/iucnRedListCategory` → `category`, `code`, `iucnTaxonID` | Cite "IUCN Red List of Threatened Species" (GBIF-mirrored checklist). Short codes like "LC" are facts. Don't copy IUCN assessment text, which has restrictive IUCN terms. | 8/8, all **LC**. Wikidata P141 agrees (Q211005 = LC). |
| Conservation (LU) | MNHNL red-list checklists on GBIF | e.g. "Red list of breeding birds of Luxembourg 2019" (`3e1c76e4…`). Also Odonata 2006, Orthoptera 2003, vascular plants 2025 | Check per dataset | Sibling ticket on sensitivity covers this. iNat `conservation_statuses` has **no Luxembourg (place 8147) entries** for any test species. |
| **3D model** | Sketchfab Data API v3 | Search: `GET api.sketchfab.com/v3/search?type=models&q={scientific name}&downloadable=true` → `uid, name, viewerUrl, embedUrl, license.label, user.{username,displayName,profileUrl}, archives.glb`. Download: `GET /v3/models/{uid}/download` needs a **token (401 without)**. | Per model. Credit is required for all CC except CC0 (`/v3/licenses` requirements text). NC and ND licences must be filtered out if the use could be commercial or modified. Embedding the viewer avoids downloading. | Blackbird 8 downloadable hits, but **all skulls / crania**. Kingfisher: 2 jaws (CC BY) + 1 NC-SA model. Lizard: **0** for the scientific name. Common-name search gives junk. MNHNL user `mnhnl` is almost all fossils (see `research-note-3d-freshwater-biodiversity.md`). **Treat 3D as a curated hand-picked list, not automated.** |
| **Seasonality** | iNat histogram for Luxembourg | `GET api.inaturalist.org/v1/observations/histogram?taxon_id={id}&place_id=8147&interval=month_of_year&date_field=observed&quality_grade=research` → `results.month_of_year {"1":n…"12":n}` | Derived counts. Credit "iNaturalist contributors" and link the query. | Blackbird peaks Mar–Apr (520 in Apr, 48 in Aug). Kingfisher peaks Aug–Sep. Lizard is near 0 Nov–Feb (hibernation is visible). Good signal for "best months to see". |

### Rate limits / auth

| API | Auth | Limits |
|---|---|---|
| GBIF | None for GET | Throttled with HTTP 429 when used heavily. Set a User-Agent with a URL or e-mail ([techdocs openapi](https://techdocs.gbif.org/en/openapi/)). Responses are cached for 1 h (`max-age=3601`). |
| iNaturalist v1 | None for reads | "max of 100 requests per minute … keep it to 60 … under 10,000 requests per day" ([iNaturalistAPI `openapi/doc.js`](https://github.com/inaturalist/iNaturalistAPI/blob/main/openapi/doc.js)). Run at 1 req/s. |
| Wikipedia REST / Wikidata / Commons | None | A descriptive User-Agent is **required**, otherwise 403 ([WMF UA policy](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy)). The **WDQS SPARQL endpoint returned 429 "1 req / min" today** (outage rule), so use the Action API (`list=search&srsearch=haswbstatement:P846={gbifKey}` + `wbgetentities`). |
| Sketchfab v3 | None for search; token for download | No rate-limit headers seen |

## 2. Sample record: Alcedo atthis (GBIF 2475532)

Raw (trimmed) responses:

```json
// GBIF /species/2475532/vernacularNames (MNHNL row)
{"taxonKey":2475532,"vernacularName":"Äisvull","language":"ltz","source":"Common bird names Luxembourg","sourceTaxonKey":159746425}

// GBIF /species/2475532/iucnRedListCategory
{"category":"LEAST_CONCERN","usageKey":176609910,"scientificName":"Alcedo atthis (Linnaeus, 1758)","taxonomicStatus":"ACCEPTED","iucnTaxonID":"22683027","code":"LC"}

// Wikidata Q79915 (labels / sitelinks / claims, trimmed)
{"labels":{"lb":"Äisvull","fr":"Martin-pêcheur d'Europe","de":"Eisvogel","en":"Common Kingfisher"},
 "sitelinks":["dewiki","enwiki","frwiki","lbwiki"],"P3151":"2599","P627":"22683027","P1034":["Q27207"],"P18":"Alcedo Atthis.jpg"}

// lb.wikipedia.org/api/rest_v1/page/summary/Äisvull
{"type":"standard","wikibase_item":"Q79915","extract":"Den Äisvull ass déi eenzeg Aart aus der Famill vun den Äisvullen (Alcedinidae), déi a groussen Deeler vun Europa virkënnt. …"}

// iNat /observations?taxon_id=2599&place_id=8147&photo_license=cc0,cc-by,cc-by-sa  (34 results)
{"id":19235910,"place_guess":"Pafendall, Lëtzebuerg, Luxembourg",
 "photos":[{"license_code":"cc0","attribution":"no rights reserved","url":"https://inaturalist-open-data.s3.amazonaws.com/photos/29552151/square.jpeg"}]}

// iNat /observations/histogram?taxon_id=2599&place_id=8147&interval=month_of_year
{"month_of_year":{"1":37,"2":19,"3":16,"4":12,"5":7,"6":17,"7":34,"8":65,"9":84,"10":46,"11":55,"12":42}}

// Sketchfab /v3/search?q=Alcedo atthis&downloadable=true → 3 hits: 2 jaws (CC BY, AndreaSumova), "Martin Pêcheur" (CC BY-NC-SA)
```

Proposed card output (static JSON):

```json
{
  "gbifKey": 2475532, "wikidata": "Q79915", "inatTaxonId": 2599,
  "scientificName": "Alcedo atthis",
  "names": {
    "lb": {"text": "Äisvull", "source": "gbif:90c3329b-7e4e-4694-bdea-23402de47459"},
    "fr": {"text": "Martin-pêcheur d'Europe", "source": "wikidata:Q79915"},
    "de": {"text": "Eisvogel", "source": "wikidata:Q79915"},
    "en": {"text": "Common Kingfisher", "source": "wikidata:Q79915"}
  },
  "summary": {
    "lb": {"text": "Den Äisvull ass déi eenzeg Aart …", "url": "https://lb.wikipedia.org/wiki/Äisvull",
           "revision": "<rev id>", "license": "CC BY-SA 4.0", "credit": "Wikipedia contributors"}
  },
  "photo": {"url": "https://inaturalist-open-data.s3.amazonaws.com/photos/29552151/medium.jpeg",
            "license": "cc0", "credit": "no rights reserved", "sourceUrl": "https://www.inaturalist.org/observations/19235910"},
  "iucn": {"code": "LC", "source": "IUCN Red List via GBIF"},
  "seasonality": {"source": "iNaturalist, place 8147", "monthCounts": [37,19,16,12,7,17,34,65,84,46,55,42]},
  "model3d": null
}
```

## 3. Recommendation per field

| Field | Primary | Fallback(s) | Notes |
|---|---|---|---|
| ID crosswalk | Wikidata Action API (`haswbstatement:P846=`) | iNat `/v1/taxa?q={scientific name}` | Avoid WDQS while it is throttled |
| LB name | GBIF vernacularNames, MNHNL bird checklist | GBIF `ltz` from the LU reptile atlas → Wikidata `labels.lb` → other GBIF `ltz` → **leave blank or ask MNHNL** | Show the source. Flag conflicts (bat). No LB name exists for fish/crayfish like *Cottus rhenanus* or *Pacifastacus* in any source. |
| FR/DE/EN name | Wikidata `labels` | Wikidata P1843 → GBIF vernacularNames (source priority: TAXREF for FR, SMNS / EUNIS for DE, IOC / UKSI for EN) | |
| Description / habitat / diet / lifestyle | Wikipedia REST `extract`, title taken from the Wikidata sitelink | Same language missing → EN extract. Hand-write short "diet / lifestyle" lines from it and mark them CC BY-SA. | Structured diet/habitat (Wikidata, EOL) is too sparse. Keep extracts **verbatim or license the edits as CC BY-SA 4.0**. Store the revision id. |
| Photo | iNat LU observations with open licence (cc0/cc-by/cc-by-sa) | iNat global `taxon_photos` filtered to the same licences → Commons P18 via `extmetadata` | Never use iNat `default_photo` without checking `license_code`. Store url + licence + credit + source link per photo. |
| Conservation | GBIF `iucnRedListCategory` (code only) | Wikidata P141 | LU red list: see the sensitivity ticket |
| 3D model | Hand-curated Sketchfab list (embed `embedUrl`) | none (null) | Automated search returns skulls/jaws/junk. Allow CC0/BY/BY-SA only. Credit `user.displayName` + licence + `viewerUrl`. |
| Seasonality | iNat histogram place 8147 | GBIF occurrence facet by month (not probed) | Low counts for rare species. Hide if total < ~30. |

### Attribution rules for the app (credits page + per card)

- **Wikipedia text**: "Text: Wikipedia contributors, '{title}', {lang}.wikipedia.org, CC BY-SA 4.0" with a link to the article (or the revision) and a link to the licence. Say "adapted" if shortened. Under share-alike, the edited summary is CC BY-SA 4.0, so the card JSON's text should be marked as CC BY-SA 4.0. ([Reusing Wikipedia content](https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content))
- **Photos (iNat / Commons)**: show each photo's own `attribution` / `Artist` + licence + source link. The licence of the article text does not cover images.
- **GBIF**: the MNHNL bird names are CC0. Cite them anyway, with the DOI 10.15468/tzqzqo. For other GBIF facts, cite the dataset `citation.text`. GBIF's data user agreement requires citing a DOI only for downloads ([techdocs](https://techdocs.gbif.org/en/data-use/citation)). gbif.org/terms and citation-guidelines returned 403 to automated fetches, so they were not re-read.
- **Wikidata**: CC0, so credit is optional (do it anyway on the credits page).
- **Sketchfab**: credit the author, the licence and a link, per model.

## Open questions

- Ask MNHNL for LB names of fish, crayfish, bats and reptiles? Bat names conflict between sources.
- Can the pitch demo be called non-commercial? If so, NC photos and 3D models become allowed.
- Who writes the short diet/lifestyle lines (human from Wikipedia vs. verbatim extract)?
- Sketchfab token: is one needed, or do we embed only?
