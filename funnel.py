"""The local API and the Pages build share this reporting pipeline."""

from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent
AS_OF = "2025-05-15"
PERIODS = {
    "all": ("2025-02-01", "2025-05-01"),
    "2025-02": ("2025-02-01", "2025-03-01"),
    "2025-03": ("2025-03-01", "2025-04-01"),
    "2025-04": ("2025-04-01", "2025-05-01"),
}
STAGES = ("quoted", "booked", "paid")
CHANNELS = ("direct", "partner", "search")
QUERY = (ROOT / "sql" / "funnel.sql").read_text(encoding="utf-8")


def new_database():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
    return db


def seed_demo(db):
    """Create a repeatable sample with some failures and repeated payment records."""
    first_day = date(2025, 2, 1)
    with db:
        for offset in range(89):
            sent = first_day + timedelta(days=offset)
            for channel_index, channel in enumerate(CHANNELS):
                for lead in range(1 + (offset + channel_index) % 4):
                    score = (offset * 7 + channel_index * 11 + lead * 3) % 20
                    quote = db.execute(
                        "INSERT INTO quotes (channel, sent_on) VALUES (?, ?)", (channel, sent.isoformat())
                    ).lastrowid
                    if score >= (15, 12, 9)[channel_index]:
                        continue
                    confirmed = sent + timedelta(days=score % 5)
                    reservation = db.execute(
                        "INSERT INTO reservations (quote_id, confirmed_on) VALUES (?, ?)",
                        (quote, confirmed.isoformat()),
                    ).lastrowid
                    if score % 7 == 0:
                        continue
                    settled = confirmed + timedelta(days=1 + score % 3)
                    status = "failed" if score % 4 == 0 else "settled"
                    db.execute(
                        "INSERT INTO payments (reservation_id, settled_on, status) VALUES (?, ?, ?)",
                        (reservation, settled.isoformat(), status),
                    )
                    if status == "settled" and score % 5 == 0:
                        db.execute(
                            "INSERT INTO payments (reservation_id, settled_on, status) VALUES (?, ?, ?)",
                            (reservation, settled.isoformat(), status),
                        )


def conversion_rate(paid, quoted):
    return round(100 * paid / quoted, 1) if quoted else None


def calculate_funnel(db, start, end, as_of):
    channels = [dict(row) for row in db.execute(QUERY, {"start": start, "end": end, "as_of": as_of})]
    totals = {stage: sum(row[stage] for row in channels) for stage in STAGES}
    for row in [totals, *channels]:
        row["conversion_pct"] = conversion_rate(row["paid"], row["quoted"])
    return {"totals": totals, "channels": channels}


def demo_report(period):
    start, end = PERIODS[period]
    with closing(new_database()) as db:
        seed_demo(db)
        report = calculate_funnel(db, start, end, AS_OF)
    return {"period": period, "start": start, "end_exclusive": end, "as_of": AS_OF, **report}
