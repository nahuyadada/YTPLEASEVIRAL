#!/usr/bin/env python3
"""
YouTube Outlier Finder
----------------------
Finds breakout ("outlier") YouTube videos where views significantly exceed the
channel's subscriber count — a strong signal of high demand and low competition.

Works out of the box with ZERO dependencies and ZERO API keys (public web mode),
and optionally supports the official YouTube Data API v3 via YOUTUBE_API_KEY or --api-key.

Examples:
    python outlier_finder.py --preset hyperframes
    python outlier_finder.py "ai economy explained" "geopolitics map" --timeframe month --max-subs 100000
    python outlier_finder.py "how money works" --min-ratio 3 --export outliers.csv
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

# YouTube search `sp` filter tokens (upload date + video type)
# Encoded protobuf filters used by YouTube search URLs:
#   week  -> Uploaded this week (Videos)
#   month -> Uploaded this month (Videos)
#   year  -> Uploaded this year (Videos)
#   all   -> Videos (any time)
SP_FILTERS = {
    "week": "EgIIAw%253D%253D",
    "month": "EgIIBA%253D%253D",
    "year": "EgIIBQ%253D%253D",
    "all": "EgIQAQ%253D%253D",
}

PRESETS: dict[str, list[str]] = {
    "hyperframes": [
        "ai economy explained",
        "system design animated explained",
        "geopolitics map explained",
        "how company makes money business breakdown",
        "economics data visualization explained",
        "science paradox explained animation",
    ],
    "tech": [
        "ai agents explained",
        "how software architecture works",
        "semiconductor supply chain explained",
        "tech startup breakdown",
    ],
    "finance": [
        "macroeconomics explained",
        "ai bubble finance explained",
        "personal finance animated explained",
        "how rich people avoid taxes explained",
    ],
    "geopolitics": [
        "geopolitics map explained",
        "why geography matters",
        "global trade chokepoints explained",
        "rare earths supply chain map",
    ],
}


@dataclass
class VideoOutlier:
    query: str
    title: str
    video_id: str
    url: str
    channel_name: str
    channel_id: str
    views: int
    subscribers: int
    outlier_ratio: float
    views_per_day: float
    published_text: str
    age_days: float
    duration_seconds: int
    is_short: bool

    @property
    def format_label(self) -> str:
        return "Short" if self.is_short else "Long"


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------

def parse_compact_number(text: str | None) -> int | None:
    """Parse strings like '1.2M views', '45.3K subscribers', '892,104' -> int."""
    if not text:
        return None
    cleaned = text.replace(",", "").strip()
    m = re.search(r"(\d+(?:\.\d+)?)\s*([KMBkmb])?", cleaned)
    if not m:
        return None
    val = float(m.group(1))
    suffix = (m.group(2) or "").upper()
    mult = {"": 1, "K": 1_000, "M": 1_000_000, "B": 1_000_000_000}[suffix]
    return int(round(val * mult))


def parse_duration_seconds(text: str | None) -> int:
    """Parse '12:34' or '1:02:05' or ISO 8601 'PT12M34S' -> seconds."""
    if not text:
        return 0
    text = text.strip()
    if text.upper() == "SHORTS":
        return 45
    if text.startswith("PT"):
        m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", text)
        if not m:
            return 0
        h, mins, s = (int(x or 0) for x in m.groups())
        return h * 3600 + mins * 60 + s
    parts = text.split(":")
    if all(p.isdigit() for p in parts):
        secs = 0
        for p in parts:
            secs = secs * 60 + int(p)
        return secs
    return 0


def parse_relative_age_days(text: str | None) -> float:
    """Estimate age in days from strings like '3 days ago', '5d ago', '4w ago', '2mo ago'."""
    if not text:
        return 30.0
    t = text.lower()
    m = re.search(
        r"(\d+)\s*(minutes?|mins?|hours?|hrs?|days?|weeks?|wks?|months?|mos?|years?|yrs?|[mhdwy])\b",
        t,
    )
    if not m:
        return 1.0
    n = float(m.group(1))
    unit = m.group(2)
    if unit.startswith("min") or unit == "m":
        factor = 1.0 / 1440.0
    elif unit.startswith("h"):
        factor = 1.0 / 24.0
    elif unit.startswith("d"):
        factor = 1.0
    elif unit.startswith("w"):
        factor = 7.0
    elif unit.startswith("mo"):
        factor = 30.0
    elif unit.startswith("y"):
        factor = 365.0
    else:
        factor = 1.0
    return max(n * factor, 0.25)


def format_compact(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def http_get(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        return raw.decode("utf-8", errors="ignore")


# ---------------------------------------------------------------------------
# Mode 1: Public Web Scraper (No API key needed)
# ---------------------------------------------------------------------------

def extract_yt_initial_data(html: str) -> dict[str, Any]:
    decoder = json.JSONDecoder()
    markers = ("var ytInitialData = ", 'window["ytInitialData"] = ', "ytInitialData = ")
    for marker in markers:
        idx = html.find(marker)
        if idx == -1:
            continue
        start = html.find("{", idx + len(marker) - 1)
        if start == -1:
            continue
        try:
            obj, _ = decoder.raw_decode(html, start)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    return {}


def walk_video_renderers(obj: Any) -> Iterable[dict[str, Any]]:
    if isinstance(obj, dict):
        if "videoRenderer" in obj and isinstance(obj["videoRenderer"], dict):
            yield obj["videoRenderer"]
        for v in obj.values():
            yield from walk_video_renderers(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from walk_video_renderers(item)


def get_text(node: Any) -> str:
    if not isinstance(node, dict):
        return ""
    if "simpleText" in node:
        return str(node["simpleText"])
    if "runs" in node and isinstance(node["runs"], list):
        return "".join(str(r.get("text", "")) for r in node["runs"] if isinstance(r, dict))
    return ""


def fetch_channel_subscribers_web(channel_id: str) -> int | None:
    if not channel_id:
        return None
    url = f"https://www.youtube.com/channel/{channel_id}/about"
    try:
        html = http_get(url, timeout=12)
    except Exception:
        return None

    data = extract_yt_initial_data(html)
    # Only read from the channel's own header so we never match featured/sidebar channels
    header = data.get("header", {})
    if header:
        header_blob = json.dumps(header)
        m = re.search(r"([0-9.,]+\s*[KMBkmb]?)\s+subscribers?", header_blob, flags=re.IGNORECASE)
        if m:
            val = parse_compact_number(m.group(1))
            if val is not None:
                return val
    return None


def search_youtube_web(query: str, timeframe: str, limit: int) -> list[dict[str, Any]]:
    encoded_q = urllib.parse.quote_plus(query)
    sp = SP_FILTERS.get(timeframe, SP_FILTERS["month"])
    url = f"https://www.youtube.com/results?search_query={encoded_q}&sp={sp}"
    html = http_get(url, timeout=15)
    data = extract_yt_initial_data(html)
    results: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for vr in walk_video_renderers(data):
        vid = vr.get("videoId")
        if not vid or vid in seen_ids:
            continue

        # Skip live streams or upcoming premieres
        view_text = get_text(vr.get("viewCountText"))
        if not view_text or "watching" in view_text.lower():
            continue
        views = parse_compact_number(view_text)
        if views is None:
            continue

        title = get_text(vr.get("title"))
        published_text = get_text(vr.get("publishedTimeText"))
        length_text = get_text(vr.get("lengthText"))
        duration_sec = parse_duration_seconds(length_text)

        nav_url = (
            vr.get("navigationEndpoint", {})
            .get("commandMetadata", {})
            .get("webCommandMetadata", {})
            .get("url", "")
        )
        is_short = "/shorts/" in nav_url or (0 < duration_sec <= 62)

        owner_runs = vr.get("ownerText", {}).get("runs", [])
        channel_name = owner_runs[0].get("text", "Unknown") if owner_runs else "Unknown"
        channel_id = (
            owner_runs[0]
            .get("navigationEndpoint", {})
            .get("browseEndpoint", {})
            .get("browseId", "")
            if owner_runs
            else ""
        )

        seen_ids.add(vid)
        results.append(
            {
                "query": query,
                "video_id": vid,
                "title": title,
                "url": f"https://www.youtube.com/watch?v={vid}",
                "channel_name": channel_name,
                "channel_id": channel_id,
                "views": views,
                "published_text": published_text or "recent",
                "age_days": parse_relative_age_days(published_text),
                "duration_seconds": duration_sec,
                "is_short": is_short,
            }
        )
        if len(results) >= limit:
            break

    return results


# ---------------------------------------------------------------------------
# Mode 2: Official YouTube Data API v3 (Optional, faster & exact counts)
# ---------------------------------------------------------------------------

def yt_api_get(endpoint: str, params: dict[str, Any], api_key: str) -> dict[str, Any]:
    params = {**params, "key": api_key}
    qs = urllib.parse.urlencode(params)
    url = f"https://www.googleapis.com/youtube/v3/{endpoint}?{qs}"
    return json.loads(http_get(url, timeout=15))


def search_youtube_api(
    query: str, timeframe: str, limit: int, api_key: str
) -> list[dict[str, Any]]:
    now = datetime.now(timezone.utc)
    delta_map = {"week": 7, "month": 30, "year": 365}
    params: dict[str, Any] = {
        "part": "snippet",
        "type": "video",
        "q": query,
        "maxResults": min(limit, 50),
        "order": "relevance",
        "relevanceLanguage": "en",
    }
    if timeframe in delta_map:
        after = now - timedelta(days=delta_map[timeframe])
        params["publishedAfter"] = after.strftime("%Y-%m-%dT%H:%M:%SZ")

    search_resp = yt_api_get("search", params, api_key)
    video_ids = [
        item["id"]["videoId"]
        for item in search_resp.get("items", [])
        if item.get("id", {}).get("videoId")
    ]
    if not video_ids:
        return []

    vids_resp = yt_api_get(
        "videos",
        {"part": "snippet,statistics,contentDetails", "id": ",".join(video_ids)},
        api_key,
    )

    results: list[dict[str, Any]] = []
    for item in vids_resp.get("items", []):
        snippet = item.get("snippet", {})
        stats = item.get("statistics", {})
        details = item.get("contentDetails", {})
        views = int(stats.get("viewCount", 0))
        pub_str = snippet.get("publishedAt", "")
        try:
            pub_dt = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
            age_days = max((now - pub_dt).total_seconds() / 86400.0, 0.25)
            pub_label = f"{int(round(age_days))}d ago"
        except Exception:
            age_days = 30.0
            pub_label = pub_str[:10]

        dur = parse_duration_seconds(details.get("duration", ""))
        results.append(
            {
                "query": query,
                "video_id": item["id"],
                "title": snippet.get("title", ""),
                "url": f"https://www.youtube.com/watch?v={item['id']}",
                "channel_name": snippet.get("channelTitle", "Unknown"),
                "channel_id": snippet.get("channelId", ""),
                "views": views,
                "published_text": pub_label,
                "age_days": age_days,
                "duration_seconds": dur,
                "is_short": 0 < dur <= 62,
            }
        )
    return results


def fetch_subscribers_api(channel_ids: list[str], api_key: str) -> dict[str, int]:
    subs: dict[str, int] = {}
    unique_ids = [c for c in set(channel_ids) if c]
    for i in range(0, len(unique_ids), 50):
        batch = unique_ids[i : i + 50]
        resp = yt_api_get("channels", {"part": "statistics", "id": ",".join(batch)}, api_key)
        for item in resp.get("items", []):
            stats = item.get("statistics", {})
            if not stats.get("hiddenSubscriberCount"):
                subs[item["id"]] = int(stats.get("subscriberCount", 0))
    return subs


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def find_outliers(
    queries: list[str],
    timeframe: str = "month",
    per_query: int = 18,
    min_views: int = 10_000,
    max_subs: int | None = None,
    min_ratio: float = 1.5,
    video_format: str = "all",
    api_key: str | None = None,
    workers: int = 8,
) -> list[VideoOutlier]:
    raw_videos: list[dict[str, Any]] = []
    seen_vids: set[str] = set()

    mode = "YouTube Data API v3" if api_key else "Public Web (no API key)"
    print(f"[*] Mode: {mode} | Timeframe: {timeframe} | Scanning {len(queries)} query(ies)...", file=sys.stderr)

    for q in queries:
        try:
            vids = (
                search_youtube_api(q, timeframe, per_query, api_key)
                if api_key
                else search_youtube_web(q, timeframe, per_query)
            )
            for v in vids:
                if v["video_id"] not in seen_vids:
                    seen_vids.add(v["video_id"])
                    raw_videos.append(v)
        except Exception as exc:
            print(f"[!] Query '{q}' failed: {exc}", file=sys.stderr)

    # Pre-filter by view count and video format before hitting channel endpoints
    candidates = []
    for v in raw_videos:
        if v["views"] < min_views:
            continue
        if video_format == "shorts" and not v["is_short"]:
            continue
        if video_format == "long" and v["is_short"]:
            continue
        candidates.append(v)

    if not candidates:
        return []

    unique_channels = list({v["channel_id"] for v in candidates if v["channel_id"]})
    print(f"[*] Checking subscriber counts for {len(unique_channels)} unique channels...", file=sys.stderr)

    channel_subs: dict[str, int] = {}
    if api_key:
        channel_subs = fetch_subscribers_api(unique_channels, api_key)
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs = {
                pool.submit(fetch_channel_subscribers_web, cid): cid
                for cid in unique_channels
            }
            for fut in as_completed(futs):
                cid = futs[fut]
                sub_count = fut.result()
                if sub_count is not None and sub_count > 0:
                    channel_subs[cid] = sub_count

    outliers: list[VideoOutlier] = []
    for v in candidates:
        subs = channel_subs.get(v["channel_id"])
        if not subs or subs <= 0:
            continue
        if max_subs is not None and subs > max_subs:
            continue

        ratio = v["views"] / subs
        if ratio < min_ratio:
            continue

        vpd = v["views"] / max(v["age_days"], 1.0)
        outliers.append(
            VideoOutlier(
                query=v["query"],
                title=v["title"],
                video_id=v["video_id"],
                url=v["url"],
                channel_name=v["channel_name"],
                channel_id=v["channel_id"],
                views=v["views"],
                subscribers=subs,
                outlier_ratio=round(ratio, 2),
                views_per_day=round(vpd, 1),
                published_text=v["published_text"],
                age_days=round(v["age_days"], 1),
                duration_seconds=v["duration_seconds"],
                is_short=v["is_short"],
            )
        )

    outliers.sort(key=lambda x: (x.outlier_ratio, x.views_per_day), reverse=True)
    return outliers


def print_table(outliers: list[VideoOutlier], top_n: int) -> None:
    if not outliers:
        print("\nNo outliers matched your filters. Try lowering --min-ratio or --min-views.")
        return

    shown = outliers[:top_n]
    print(f"\nFound {len(outliers)} outlier video(s). Showing top {len(shown)}:\n")
    header = f"{'#':>2}  {'RATIO':>7}  {'VIEWS':>7}  {'SUBS':>7}  {'V/DAY':>7}  {'TYPE':<5}  {'CHANNEL':<20}  TITLE"
    print(header)
    print("-" * len(header) + "-" * 30)

    for idx, o in enumerate(shown, 1):
        title_trim = (o.title[:56] + "...") if len(o.title) > 59 else o.title
        chan_trim = (o.channel_name[:18] + "..") if len(o.channel_name) > 20 else o.channel_name
        print(
            f"{idx:>2}  {o.outlier_ratio:>6.1f}x  {format_compact(o.views):>7}  "
            f"{format_compact(o.subscribers):>7}  {format_compact(int(o.views_per_day)):>7}  "
            f"{o.format_label:<5}  {chan_trim:<20}  {title_trim}"
        )
        print(f"    -> {o.url}  [{o.published_text} | query: \"{o.query}\"]")

    # Quick niche summary
    by_query: dict[str, list[float]] = {}
    for o in outliers:
        by_query.setdefault(o.query, []).append(o.outlier_ratio)
    if len(by_query) > 1:
        print("\nNiche Summary (by query):")
        ranked = sorted(
            by_query.items(),
            key=lambda kv: (len(kv[1]), sum(kv[1]) / len(kv[1])),
            reverse=True,
        )
        for q, ratios in ranked:
            avg_r = sum(ratios) / len(ratios)
            print(f"  - {q:<42} {len(ratios):>2} outliers | avg {avg_r:.1f}x | max {max(ratios):.1f}x")


def export_results(outliers: list[VideoOutlier], path: str) -> None:
    if path.lower().endswith(".json"):
        with open(path, "w", encoding="utf-8") as f:
            json.dump([asdict(o) for o in outliers], f, indent=2, ensure_ascii=False)
    else:
        fieldnames = list(asdict(outliers[0]).keys()) if outliers else [
            "query", "title", "video_id", "url", "channel_name", "channel_id",
            "views", "subscribers", "outlier_ratio", "views_per_day",
            "published_text", "age_days", "duration_seconds", "is_short",
        ]
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for o in outliers:
                writer.writerow(asdict(o))
    print(f"\n[*] Exported {len(outliers)} rows to {path}", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Find breakout YouTube outlier videos (high views relative to subscribers)."
    )
    p.add_argument(
        "queries",
        nargs="*",
        help="Search queries / niche keywords (e.g. 'ai economy explained' 'geopolitics map').",
    )
    p.add_argument(
        "--preset",
        choices=sorted(PRESETS.keys()),
        help=f"Use a built-in query pack: {', '.join(sorted(PRESETS.keys()))}.",
    )
    p.add_argument(
        "--timeframe",
        choices=["week", "month", "year", "all"],
        default="month",
        help="Upload timeframe filter (default: month).",
    )
    p.add_argument(
        "--per-query",
        type=int,
        default=18,
        help="Max search results to inspect per query (default: 18).",
    )
    p.add_argument(
        "--min-views",
        type=int,
        default=10_000,
        help="Minimum video views (default: 10000).",
    )
    p.add_argument(
        "--max-subs",
        type=int,
        default=None,
        help="Maximum channel subscribers (e.g. 50000 to focus on small breakout channels).",
    )
    p.add_argument(
        "--min-ratio",
        type=float,
        default=1.5,
        help="Minimum Views/Subscribers multiplier (default: 1.5).",
    )
    p.add_argument(
        "--format",
        choices=["all", "long", "shorts"],
        default="all",
        help="Filter by video format (default: all).",
    )
    p.add_argument(
        "--top",
        type=int,
        default=20,
        help="How many top results to display (default: 20).",
    )
    p.add_argument(
        "--export",
        type=str,
        default=None,
        help="Export results to a .csv or .json file.",
    )
    p.add_argument(
        "--api-key",
        type=str,
        default=os.environ.get("YOUTUBE_API_KEY"),
        help="Optional YouTube Data API v3 key (or set YOUTUBE_API_KEY env var).",
    )
    return p


def main() -> int:
    # Ensure Windows terminals don't choke on Unicode titles
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    args = build_parser().parse_args()
    queries = list(args.queries)
    if args.preset:
        queries.extend(PRESETS[args.preset])
    if not queries:
        queries = PRESETS["hyperframes"]

    outliers = find_outliers(
        queries=queries,
        timeframe=args.timeframe,
        per_query=args.per_query,
        min_views=args.min_views,
        max_subs=args.max_subs,
        min_ratio=args.min_ratio,
        video_format=args.format,
        api_key=args.api_key,
    )
    print_table(outliers, top_n=args.top)
    if args.export:
        export_results(outliers, args.export)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
