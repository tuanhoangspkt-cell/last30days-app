import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import server  # noqa: E402


def main() -> None:
    items = server.load_watchlist()
    if not items:
        print("Watchlist is empty.")
        return
    for idx, item in enumerate(items, start=1):
        topic = item.get("topic", "").strip()
        depth = item.get("depth", "default")
        if not topic:
            continue
        print(f"[{idx}/{len(items)}] Running: {topic}")
        t0 = time.time()
        try:
            data, _ = server.execute_engine_command(
                f"sched-{idx}",
                server.build_research_args(topic, depth, None),
                lambda _line: None,
            )
            quotes = server.extract_quotes_from_saved_md(t0)
            ai_summary = server.generate_ai_summary(topic, data, is_comparison=False)
            insights = server.analyze_sentiment_and_insights(topic, data, quotes)
            count = len(data.get("results") or [])
            server.update_watchlist_stats(topic, count)
            server.save_rich_history(
                {
                    "mode": "single",
                    "topic": topic,
                    "depth": depth,
                    "data": data,
                    "ai_summary": ai_summary,
                    "insights": insights,
                    "quotes": quotes,
                    "elapsed_seconds": round(time.time() - t0, 1),
                }
            )
            print(f"  Done: {count} items")
        except Exception as exc:
            print(f"  Error: {exc}")


if __name__ == "__main__":
    main()
