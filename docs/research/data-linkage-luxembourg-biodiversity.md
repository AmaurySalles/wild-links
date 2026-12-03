# How Luxembourg's biodiversity datasets link together, and where the gaps are

Probed 2026-12-03 through the public APIs of GBIF, iNaturalist, ChecklistBank and data.public.lu, plus the mdata/neobiota front ends.

## 1. How data flows

```mermaid
flowchart LR
  iNat[iNaturalist<br/>522k obs in LU] -->|research grade, CC licences| GBIF
  iNat -->|InaturalistUpload import| REC
  OBS[Observation.org] --> GBIF
  AGE[AGE WFD monitoring<br/>fish, MZB, macrophytes] -->|raw CSV, CC0| DPL[data.public.lu]
  AGE --> REC[(Recorder-Lux DB<br/>MNHNL)]
  ANF[ANF / MECDD / SICONA / NP<br/>surveys] --> REC
  REC --> MDATA[mdata.mnhn.lu<br/>viewer]
  REC -->|DwC-A, 30 occurrence datasets| IPT[ipt.mnhn.lu]
  IPT -->|27 checklists| GBIF[GBIF<br/>4.19M LU records]
  GBIF --> CLB[ChecklistBank<br/>LU checklists mirrored]
  GEO[Geoportail / ACT, ANF, AGE layers] -->|static GeoJSON snapshots| MDATA
  NEO[neobiota.lu<br/>IAS lists, WordPress] -. no feed .- GBIF
  ISSG[GRIIS-LU<br/>ISSG] --> GBIF
```

## 2. Identifiers in use

| Thing | Identifier | Where it's used | Resolvable / linked? |
|---|---|---|---|
| Occurrence | `::::DSS00439…`, `::::MNHNL0000…` (Recorder keys) | Recorder-Lux → IPT → GBIF | No. There is no namespace prefix, so the IDs are not globally unique and not dereferenceable. |
| Occurrence | iNat observation ID | iNat → GBIF | Yes (URL) |
| Taxon | Recorder taxon-list keys | Recorder-Lux, mdata | Not exported (`taxonID` is empty in GBIF). |
| Taxon | iNat taxon ID | iNat → GBIF | GBIF flags all 286,816 iNat LU records with `TAXON_ID_NOT_FOUND`. |
| Taxon | GBIF backbone key | GBIF, ChecklistBank | Yes. This is the de facto shared key. |
| Site | AGE station code (`L107030A01`) | AGE CSV | **Missing in GBIF.** `locationID` is empty. |
| Water body | WFD code (`VI-5.1.a`) | AGE CSV, Geoportail layer "Masses d'eau 2021" | **Missing in GBIF.** `waterBody` is empty. |
| Area | Natura 2000 code, ZPIN, BTK biotope ID | Geoportail / data.public.lu (CC0) | mdata copies these as static GeoJSON, with no ID-based link to records. |
| Grid | LUGRID, IFBL 1/5 km | Recorder, mdata | Luxembourg-specific grid system, not in DwC exports. |
| DNA | BOLD process ID | mdata record view | Linked one way only. |
| Dataset | GBIF dataset UUID + DOI | GBIF, ChecklistBank, data.public.lu | Yes |

## 3. Interesting dependencies found
1. **AGE data reaches GBIF only through the museum.** "Water Framework Directive AGE" (30k records, 2007–2025) and "Fish atlas AGE" (3k, 1996–2009) are published by MNHNL from Recorder-Lux. AGE also publishes the raw CSVs itself on data.public.lu. The two copies have different IDs and different taxonomy, and nothing links them.
2. **Taxonomy drift between the two copies.** AGE's CSV records *Cottus rhenanus* 347 times. In GBIF the WFD dataset has only 33 of those, plus 302 *Cottus gobio*. Recorder still uses the pre-split concept. A GBIF query for *C. rhenanus* in Luxembourg misses about 90% of records.
3. **iNaturalist gets in twice.** iNat goes into GBIF directly (287k LU records). mdata also has an `InaturalistUpload` import into Recorder-Lux, which is then republished. GBIF clusters 60k LU records as likely duplicates, including 4.6k iNat records.
4. **iNat coverage leak.** iNat has 522k LU observations, 334k of them research grade, but GBIF holds 287k. About 47k research-grade records are missing, probably because of all-rights-reserved licences, and 188k casual or needs-ID records never leave iNat.
5. **Checklists are mirrored well.** All 27 MNHNL checklists published through IPT appear in ChecklistBank, carrying their GBIF keys. This is the one fully linked chain.

## 4. Gaps worth filling (hackathon candidates)
| # | Gap | Fix | Effort |
|---|---|---|---|
| 1 | Occurrence IDs not globally unique (`::::…`) | Prefix them, e.g. `urn:lsid:mnhn.lu:occ:DSS…`, or use an HTTP URI | Low (IPT mapping) |
| 2 | No `locationID` / `waterBody` on AGE records in GBIF | Spatial join of GBIF coordinates to the AGE "Masses d'eau 2021" layer, adding the WFD code and station code | **Hackathon-sized** |
| 3 | AGE CSV ↔ GBIF records not cross-referenced | Match on species, date and coordinates, then emit a crosswalk table | Hackathon-sized |
| 4 | Taxon concept drift (Cottus etc.) | Map Recorder taxa to the GBIF backbone or ChecklistBank and flag split taxa | Medium |
| 5 | **neobiota.lu has no machine-readable list.** GRIIS-LU (ISSG) lacks *Crassula helmsii*, *Ludwigia grandiflora* and *Proterorhinus semilunaris*, which neobiota.lu and AGE report | Publish the LU black/watch/alert lists as a DwC checklist via ipt.mnhn.lu, so ChecklistBank and GBIF pick them up | **Hackathon-sized, high value** |
| 6 | No national fish or freshwater-mollusc checklist on IPT, though there are checklists for Ephemeroptera, water mites and others | Derive a draft checklist from the AGE CSV and GBIF, then send it to MNHNL for review | Hackathon-sized |
| 7 | Stale endpoints | GBIF registry lists the LU node IPT as `gbif.mnhn.lu/ipt` (unreachable; the live one is ipt.mnhn.lu). mdata links to `data.mnhn.lu/record-details`, but data.mnhn.lu was shut down in April 2026. gbif.lu does not resolve (no DNS) | Link checker plus a report to MNHNL | Low |
| 8 | mdata ships static GeoJSON snapshots of Geoportail layers (BTK, Natura 2000, ZPIN) | Switch to live Geoportail WMS/WFS/OGC API | Low–medium |
| 9 | iNat duplicates | Use GBIF clustering output to dedupe, or tag imported records with the iNat URL in `associatedReferences` | Medium |

## 5. Suggested pitch to MNHNL
"Linked freshwater data": take gaps #2, #3 and #5 as one deliverable. The output is a crosswalk (GBIF occurrence ↔ AGE station ↔ WFD water body ↔ IAS status), published as a CC0 table and a small demo map. It answers questions like "which invasive species occur in water bodies of poor status?"

## Open questions
- Does MNHNL plan a GBIF-backbone-aligned Recorder taxon dictionary?
- Who owns neobiota.lu content? Is ISSG/GRIIS-LU synced with it?
- Can we get Recorder site and location keys exported?
- What replaces data.mnhn.lu? Is mdata the official successor?

## Reproduce
- GBIF: `api.gbif.org/v1/occurrence/search?country=LU&facet=datasetKey|issue&isInCluster=true`
- iNat: `api.inaturalist.org/v1/observations?place_id=8147&per_page=0`
- ChecklistBank: `api.checklistbank.org/dataset?q=Luxembourg`
- AGE raw CSV: `data/raw/lu-sw-bio-fish.csv`
