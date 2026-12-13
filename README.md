# NBA roster moves

An interactive circle of every NBA team's rotation players for a chosen season (2015-16 to 2026-27), with an arrow from the team each player was on the season before.

- Western Conference teams sit on the left, Eastern on the right, ordered north to south.
- Each player is a headshot ringed in their team's color; a gray, half-transparent ghost marks the team they left.
- Search for one or more teams (or click a team band) to isolate their arrivals and departures and see names, positions and numbers.

**Rotation players:** at least 18 minutes a game, in at least 35% of the league's games that season, up to 10 per team. Players traded mid-season appear with their final team.

## Data

- Stats, positions and jersey numbers: [Basketball-Reference](https://www.basketball-reference.com/).
- Headshots load from NBA.com's image CDN (current photos, not season-specific).
- 2026-27 is in progress (data through Dec 12, 2026).

`scripts/` holds the scripts used to download and build `data.json`.

## Run locally

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000. (Opening `index.html` directly from disk won't load the data.)
