# User journey

4 December 2026. Source: the frontend team's journey board ([user-journey.png](user-journey.png)). Terms as in [CONTEXT.md](../../CONTEXT.md): a station is a Habitat, and the "4 habitats" are the 4 Biomes the trail uses. The list of stations and animals is not final.

## How it works (5 steps)

1. **Start:** pick up the map of the 10 figurines at the Tourism Office.
2. **Find:** look for figurines across 4 habitats.
3. **Scan & explore:** the QR code opens a data story (animals, habitats, sightings, fun facts, interactive charts).
4. **Quiz:** answer 4 questions, then earn a digital animal card. 1 collectible card per station.
5. **Finish:** Naturmusée in Grund. All 10 cards = a free physical card deck. School children get one anyway.

## Flow

```mermaid
flowchart TD
  subgraph S1[1. Start · Tourism Office]
    A[Hears about it] --> B[Visits Tourism Office] --> C[Gets the map]
  end
  subgraph S2[2-4. At each figurine ×10]
    D[Walk to habitat] --> E[Find figurine] --> F[Scan QR code] --> G[Read data story]
    G --> H[Explore data viz] --> I[Answer quiz] --> J[Earn a card] --> K{More figurines?}
    K -- Yes --> D
  end
  subgraph S3[5. Finish · Natural History Museum, Grund]
    L[Arrive at museum] --> M{All 10 cards?}
    M -- Yes --> N[Free card deck]
    M -- No --> O{Kid via school?}
    O -- Yes --> N
    O -- No --> P[Reward: to define]
  end
  C --> D
  K -- No --> L
```

## Stages

| Stage | User action | Touchpoint | Content / data | Feeling | Opportunity |
|---|---|---|---|---|---|
| Discover | Hears about the trail | Tourism site, social, schools, Panda Club | Teaser | Curious | Promotion through partner institutions |
| Start | Gets the map | Tourism Office | Map of 10 figurines | Excited | Intro to the habitats and the reward |
| Navigate | Walks to a figurine | Map, city | Route, habitats | Adventurous | Partner local businesses on the route |
| Find | Spots the figurine | Figurine + QR | — | "Found it!" | Make figurines collectible-looking |
| Scan | Scans the QR | Phone → website | Habitat intro | Intrigued | No app download needed |
| Explore | Reads the data story | Website | Main animals, sightings, fun facts, traits | Learning | Credit data collectors here |
| Interact | Plays with charts | Data viz | Water pollution, mollusc populations, blue tit sightings | Engaged | Kid mode, "you are here" |
| Quiz | Answers 4 questions | Website | Questions about the story | Challenged | Hints, retry |
| Collect | Gets a digital card | Card collection | 1 of the 10 common animals | Proud | Progress bar (3/10) |
| Repeat ×10 | Visits the other figurines | Map + collection | — | Motivated or tired | Suggested routes / shorter loops |
| Finish | Arrives at the museum | Natural History Museum | Collection check | Accomplished | Ticket or sticker |
| After | Shares and comes back | Social, survey | Feedback | Connected | Tracking, survey, invite to contribute data |

## What the backend supplies

- Per station: Habitat card, ~5 story animals, sightings, fun facts, Chart data, 4 quiz questions with hints, 1 Collectible card.
- Dataset credits for "Credit data collectors": datasets and publishers, never personal names.
- Coordinates for "you are here" and the map (already in the trail GeoJSON).
- Not backend: the progress bar, the collection check and the card deck (frontend and physical).
