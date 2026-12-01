# YouTube Outlier Finder

A zero-dependency Python CLI tool to find **breakout ("outlier") YouTube videos**—videos pulling significantly more views than the channel's subscriber count. Built for finding high-demand, low-competition topics ideal for **Claude + HyperFrames** motion-graphics explainers.

## Quick Start

Works out of the box with **Python 3.10+** (no `pip install` and no API key required):

```bash
# Scan all 6 HyperFrames-friendly explainer niches from the last month
python outlier_finder.py --preset hyperframes

# Hunt small breakout channels (<50K subs) with at least 3x subscriber views
python outlier_finder.py --preset hyperframes --max-subs 50000 --min-ratio 3

# Search your own custom niche keywords and export for Claude
python outlier_finder.py "ai bubble explained" "how semiconductors work" --timeframe week --export outliers.json
```

## Available Presets

- `hyperframes` — AI economy, system design, geopolitics maps, business breakdowns, economics data viz, science paradoxes
- `tech` — AI agents, software architecture, semiconductor supply chains, tech startups
- `finance` — Macroeconomics, AI bubble, personal finance animations, tax breakdowns
- `geopolitics` — Map explainers, geography, global trade chokepoints, rare earths

## Key Flags

| Flag | Default | Description |
| :--- | :--- | :--- |
| `queries` | `hyperframes` preset | One or more search phrases |
| `--preset` | None | Built-in niche pack (`hyperframes`, `tech`, `finance`, `geopolitics`) |
| `--timeframe` | `month` | `week`, `month`, `year`, or `all` |
| `--min-views` | `10000` | Minimum view count |
| `--max-subs` | None | Cap channel size (e.g. `50000` to find small breakout channels) |
| `--min-ratio` | `1.5` | Minimum `Views / Subscribers` multiplier |
| `--format` | `all` | `all`, `long`, or `shorts` |
| `--export` | None | Export full results to `.csv` or `.json` |
| `--api-key` | `$YOUTUBE_API_KEY` | Optional official YouTube Data API v3 key for exact counts |

## Plugging Into Claude + HyperFrames

1. Run a scan and export to JSON:
   ```bash
   python outlier_finder.py --preset hyperframes --max-subs 100000 --export outliers.json
   ```
2. Feed `outliers.json` into Claude Code and ask it to:
   - Identify recurring title patterns and curiosity gaps
   - Propose 5 fresh angles that fit animated charts, maps, or UI diagrams
   - Generate a HyperFrames storyboard + animation code for your favorite angle
