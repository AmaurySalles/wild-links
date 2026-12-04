# How the trail was developed

A readable summary of the working conversation behind this project, held on 3 December 2026, the day before the pitch. It records the ask, the decisions and what is still open, rather than the raw chat.

> Later decisions (4 Dec): 1 collectible card per station, a free card deck for all 10, 4 quiz questions. See [user-journey.md](user-journey.md) and the wayfinder map (issue #2).

## The starting idea

Build a geocaching-style walk through Luxembourg City using biodiversity open data:

- It starts near the tourist office. Players get a rough location nearby and look for a small figurine fixed to a wall.
- There are 10 figurines in different habitats: river, forest, urban and grassland.
- Next to each figurine is a QR code. Scanning it shows a collectible, trading-card style card for one of Luxembourg's most common animals, with fun facts and where it has been spotted.
- Players then look at data visualisations (water pollution, molluscs in the river, recent blue tit sightings and so on) and answer questions. Passing all of them unlocks a digital card they keep.
- At the end, players have answered data questions, are pointed to the underlying datasets, and can claim a small gift such as a sticker or pin for collecting all 10 cards.

The request was for an overall plan, visuals for the cards and quizzes, a trail plan with the animals in the city, and a view on how to build it physically and digitally.

## Inputs

- Three slide decks from the hackathon: the event brief ("Open Data x Biodiversity" v0.3), the Naturmusée (MNHNL) biodiversity data talk, and the water agency (AGE) talk on biological quality of rivers. These are the organisers' material and are not included here.
- Pitch: a 5-minute demo on Friday 4 December 2026 at 16:00 at the GovTech Lab, possibly moved to 15:00. It is a collaborative hackathon with no jury.

## How the work was split

The work ran as four parallel strands, then two follow-ups.

1. **Pick 10 animals and map the trail.** 55,675 GBIF animal records for a Luxembourg City box since 2015 were ranked by species. Because the list is very bird-heavy, the most-recorded species per habitat were chosen rather than the raw top 10, with a bat, a lizard and a squirrel added for variety. Result: [trail-plan.md](trail-plan.md) and [trail-stops-v1.geojson](../../data/trail/trail-stops-v1.geojson).
2. **Build one demo stop as a mobile page.** The grey heron stop at the Naturmusée, from QR landing to a gold card you keep. Original card design. Result: `alzette-stop.html`, since replaced by `web/station.html`.
3. **Chart river pollution and molluscs for the quiz.** Three charts and seven questions about the Alzette, using the fish and invasive species figures from the AGE slides. Result: `river-quiz.html`, since replaced by `web/station.html`.
4. **Draft the 5-minute pitch.** A timed script in six beats with the live demo in the middle. Result: [pitch-script.md](pitch-script.md).
5. **Dataset checklist.** Every dataset named in the slides, marked as used, linked or a gap. Result: [datasets-checklist.md](../../data/trail/datasets-checklist.md) and a PDF version with links.

## Decisions taken

- **Keep the compact route** (about 6.5 km, 2.5 hours) in the old town and valleys, rather than stretching to the Cents forest edge where squirrels and woodpeckers are actually recorded more often.
- **Finish at the Naturmusée.** The tour was reordered so it ends at the museum in Grund. The grey heron moved from stop 4 to stop 10, and the museum reception becomes the natural place to hand out the pin. The demo page and pitch were updated to match.
- **Demo the river stop.** The heron opens the richest data (AGE river monitoring), and the museum is the data owner, so it carries the story.
- **Say "more than doubled" for the round goby** (685 to 1,438 between 2015–2019 and 2020–2025), not "up 78%", so the words match the chart.
- **No app to install.** Each stop is a mobile web page opened straight from the QR code, with cards stored on the phone.

## Still open

- Who speaks at the pitch (the script assumes two speakers), and whether it is at 16:00 or 15:00.
- Pin, sticker or both, and whether the Naturmusée agrees to hand them out.
- Four figurine spots are desk picks and need a walk-through: stops 3, 4, 7 and 10.
- The raw LU-SW-BIO file has not been downloaded yet, so the river charts use national figures from the AGE slides. It is needed for Alzette-specific numbers, the mollusc chart (macroinvertebrates, I2M2) and real diatom (IPS) pollution values.
- Gaps worth filling from the checklist: bird ringing records for the blue tit, recent iNaturalist sightings, AGE ecological status classes, and neobiota.lu for invasive species.
- Cost of figurines and QR plates has not been researched (rough guess €20–40 per figurine).
