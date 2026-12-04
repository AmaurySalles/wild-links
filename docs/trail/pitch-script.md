# Biodiversity Trail – 5-minute pitch

3 December 2026

## Run of show

Five minutes, six beats, with the live demo in the middle so it gets the most time. Pitching is Fri 4 Dec at 16:00 at the GovTech Lab (the organisers may move it to 15:00). It is a collaborative hackathon with no jury, so we pitch to peers and finish with an invitation, not a sales ask.

| Time | Beat | On screen | Speaker |
| --- | --- | --- | --- |
| 0:00–0:40 | Hook: the data exists, nobody looks at it | Title slide, one photo of a figurine on a wall | \[GUESS\] Speaker A |
| 0:40–1:20 | The trail: 10 figurines, 4 habitats, start at the tourist office | Trail map | Speaker A |
| 1:20–3:00 | Live demo: scan, card, chart, quiz, card unlocked | Phone mirrored on the projector | \[GUESS\] Speaker B |
| 3:00–3:40 | The data behind it | Logos of the 4 sources | Speaker A |
| 3:40–4:20 | 10 cards = a free card deck, and the final stop opens the data | Card album + "Explore the data" screen | Speaker B |
| 4:20–5:00 | How it is built, what's next, invitation | One slide, QR to the demo | Speaker A |

Backup: record a 90-second screen video of the demo stop the night before, in case the Wi-Fi (GovTechLab network) or the phone mirroring fails.

## 1. Hook (0:00–0:40)

Script, to be said, not read:

> Over the last ten years, Luxembourg's water agency fished 148 river sites, 466 times. They counted more than 86,000 minnows. Every blue tit someone photographs in the city ends up in an open database. All of this is public, and almost nobody outside this room will ever look at it.
>
> So we hid it in the city. Behind ten small figurines on ten walls.

Why this hook: it opens with real numbers from the AGE talk we all heard on Thursday, so peers recognise them, then turns to the problem (open data with no audience) in one line.

- Source for the numbers: AGE presentation, electrofishing summary 2015–2025 (466 campaigns, 148 sites, 86,344 minnows).

## 2. The trail (0:40–1:20)

Script:

> You pick up the map of the ten figurines at the tourist office on Place Guillaume II. Your phone gives you a rough location, not an address. Somewhere on a wall there is a small figurine, and a QR code next to it. Ten of them, in four habitats: the river in the Grund, the fortress walls, the parks and the woods of the valleys. A six-kilometre loop, about two and a half hours, and you never leave the city. We picked the ten animals from 55,675 GBIF animal records for Luxembourg City since 2015.

On screen: the trail map, with the 10 stops coloured by habitat.

**The stops.** Draft: stations and animals are still being finalised. Spots marked \[GUESS\] still need a walk-through to confirm there is a suitable wall.

| # | Spot | Habitat | Animal |
| --- | --- | --- | --- |
| 1 | Place Guillaume II (tourist office) | Urban | Blackbird |
| 2 | Municipal Park (Stadpark) | Grassland / park | Blue tit |
| 3 | Parc Pescatore above Pfaffenthal \[GUESS\] | Forest | Robin |
| 4 | Dräi Eechelen park woods \[GUESS\] | Forest | Red squirrel |
| 5 | Alzette in Clausen | River | Mallard |
| 6 | Chemin de la Corniche / Bock | Urban | Common pipistrelle |
| 7 | Pétrusse valley lawns below Pont Adolphe \[GUESS\] | Grassland | Green woodpecker |
| 8 | Pétrusse at Chapelle St-Quirin | River | Kingfisher |
| 9 | Rumm / Bisserweg walls, Grund | Urban | Common wall lizard |
| 10 | Naturmusée, Grund \[GUESS\] | River | Grey heron (finish, demo stop) |

Stop list and coordinates: trail/trail-stops-v1.geojson in the project files.

## 3. Live demo: the river stop (1:20–3:00)

The demo is stop 10, the finish: the grey heron at the Naturmusée in the Grund, because the heron lives off the river, so it opens the richest data (AGE river monitoring), and the museum is the data owner. The quiz framing: "what's on the heron's menu?" Speaker B scans a printed QR code on stage and walks through five screens, about 20 seconds each.

1. **Scan.** Hold up a printed figurine photo with its QR code and scan it live. Say: "I'm in the Grund, by the river."
2. **The locked card.** The grey heron card appears greyed out: name, habitat, two fun facts, and a mini map of where it was recorded. Say: "I've found it, but I don't own it yet."
3. **The chart.** One chart of fish found in Luxembourg rivers, 2015–2025. Say: "To keep the heron, I have to know what it eats. So I have to read the river."
4. **The quiz.** Ask the room to answer out loud, then tap:
   - "At what share of the 148 river sites was trout found?" Answer: 75%.
   - "Which non-native fish was counted most in 2020–2025?" Answer: round goby, which more than doubled (685 to 1,438).
   - "What share of sites had non-native species?" Answer: about half (51.9%).
5. **Card unlocked.** Card 10 flips into full colour and completes the collection, 10 of 10, with a "Collect your free card deck at the Naturmusée" panel. Say: "That's the last one. The real deck is waiting at the front desk." This hands straight over to part 5.

Facts used come from the AGE presentation (2015–2025 electrofishing summary and invasive species slide). The demo page is live: \[river stop demo\](https://claude.ai/artifact/BpBo1nk2ZgubvAhRYtYTjG). Wrong answers can be retried, and a "Reset demo" link at the bottom of the last screen clears it before going on stage. Say "more than doubled" for the round goby, not "up 78%": the AGE table shows 685 to 1,438, so 78% would contradict the screen.

&#91;GUESS\] Room interaction: asking the audience to shout the answer costs about 10 seconds but makes the demo memorable. Cut it if we run long.

## 4. The data behind it (3:00–3:40)

Script:

> Nothing on these cards is invented. Every "where spotted" pin, every chart and every quiz answer comes from open data that was presented here yesterday.

| Source | What it gives the trail | Where |
| --- | --- | --- |
| MNHNL observations and collections via GBIF | The 10 animals, picked from 55,675 animal records in Luxembourg City since 2015, and the "where spotted" pins | gbif.org, ipt.mnhn.lu |
| iNaturalist (citizen science) | Recent sightings, such as the last blue tit seen in Parc Municipal | inaturalist.lu, iNaturalist API |
| AGE river monitoring, LU-SW-BIO (2015–2025) | Fish, invertebrate and mollusc counts for the river stops | data.public.lu |
| AGE ecological status (2015, 2021) | Water quality charts for the river quiz | Geoportail, data.public.lu |

On screen: the four logos, with the line "all open, all reusable".

&#91;GUESS\] Whether we pull live from the GBIF and iNaturalist APIs or use a snapshot exported on Thursday. A snapshot is safer for the demo; say "refreshed nightly" only if that is built.

## 5. The card deck and the way into the data (3:40–4:20)

Script:

> Collect all ten cards and the trail ends at the Naturmusée, where you get the whole deck as real cards, for free. School classes get one anyway. But the real end of the tour is the last screen. It shows every dataset you used today, and it asks you one thing: next time you see a blue tit, log it on iNaturalist. You started the trail reading the data. You finish it adding to it.

**How the reward works**

1. Each passed quiz (4 questions, hints, retry) saves that station's card to the phone. No account needed.
2. At 10 of 10, staff at the Naturmusée front desk check the collection and hand over a free physical card deck. School children get one anyway.
3. Reward for an incomplete collection: to define.
4. &#91;GUESS\] Partners: the Naturmusée hands out the decks at the finish, and the tourist office hands out the map at the start. Neither is confirmed.

**How players are pointed to the open data**

- Every card has a "See the data" link on its back to the exact dataset on data.public.lu, GBIF or iNaturalist.
- The final screen lists the datasets from all ten stops, with one line each on what you can do with them.
- One call to action: download iNaturalist and log your own sighting, which flows back into GBIF.

On screen: the full album of 10 cards, then the final "Your data trail" screen.

## 6. How it's built, what's next, close (4:20–5:00)

Script:

> Physically, it's ten small figurines and ten weatherproof QR plates. Digitally, it's a mobile web page per stop: no app to install, the cards live on your phone. The data comes straight from the open portals, so when the museum or the water agency publishes new numbers, the cards update.
>
> What we'd love next: a real pilot of three stops in the Grund with the Naturmusée and the tourist office. If you work on any of these datasets, come talk to us. Scan this code and try the river stop yourself.

On screen: one slide with three lines (figurines + QR, web cards, open data), and a large QR code to the demo stop.

&#91;GUESS\] Cost line, only if someone asks: figurines 3D-printed or cast, about €20–40 each; QR plates in enamel or engraved aluminium. Not researched yet.

## Open questions and likely audience questions

To confirm with you:

- [ ] Who speaks? I assumed two speakers (A for story and data, B for the demo).
- [ ] Pitch time: 16:00, or moved to 15:00 for the Bits & Biology evening in Belval?
- [x] Reward: free physical card deck for 10 of 10 cards (4 Dec). Reward for incomplete collections still to define.
- [ ] Confirm the four \[GUESS\] spots with a walk-through (stops 3, 4, 7, 10). Stations and animals are still being finalised.
- [ ] Rehearse the demo on the live page once on the GovTechLab Wi-Fi, then press Reset demo.

Questions peers may ask, with short answers:

| Question | Answer |
| --- | --- |
| What stops people cheating with photos of the QR codes? | Nothing, and that's fine. They still have to read the chart and pass the quiz, which is the point. |
| Does it work in winter or for kids? | Every stop is in the city and on paths. A kids' level with easier questions is a cheap add-on. |
| Why not an app? | A web page opens straight from the QR scan, with no install and no account. |
| Who maintains the figurines? | Proposed: the city or tourist office, like other street furniture. Not discussed with them yet. |
| Languages? | \[GUESS\] Launch in EN, FR, DE and LB; the cards are short text, so translation is cheap. |

Sources: AGE presentation "Biological Quality Elements recorded in Luxembourg Rivers and Streams" (3 Dec 2026); MNHNL "biodiversity data" presentation (3 Dec 2026); hackathon brief "Open Data x Biodiversity" v0.3.
