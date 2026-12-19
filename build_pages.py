import json

from funnel import PERIODS, ROOT, demo_report


def build_pages(destination):
    destination.mkdir(parents=True, exist_ok=True)
    for period in PERIODS:
        data = json.dumps(demo_report(period), indent=2, ensure_ascii=False)
        (destination / f"{period}.json").write_text(f"{data}\n", encoding="utf-8")


if __name__ == "__main__":
    build_pages(ROOT / "docs" / "data")
