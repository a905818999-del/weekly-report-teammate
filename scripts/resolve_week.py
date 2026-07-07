import argparse
import json
import re
from datetime import date, datetime, timedelta


def week_for_day(day):
    iso = day.isocalendar()
    week_start = day - timedelta(days=iso.weekday - 1)
    return {"year": iso.year, "week": iso.week, "start": week_start}


def parse_day(value):
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    raise SystemExit(f"无法解析日期: {value}")


def parse_range(value):
    parts = re.split(r"\s*(?:to|~|～|,|:)\s*", value.strip())
    parts = [part for part in parts if part]
    if len(parts) == 1:
        day = parse_day(parts[0])
        return day, day
    if len(parts) == 2:
        start = parse_day(parts[0])
        end = parse_day(parts[1])
        if end < start:
            raise SystemExit("结束日期早于开始日期")
        return start, end
    raise SystemExit(f"无法解析日期段: {value}")


def iter_weeks(start, end):
    weeks = []
    seen = set()
    current = start
    while current <= end:
        info = week_for_day(current)
        key = (info["year"], info["week"])
        if key not in seen:
            seen.add(key)
            week_start = info["start"]
            weeks.append({
                "year": info["year"],
                "week": info["week"],
                "label": f"{info['year']}-W{info['week']:02d}",
                "start": week_start.isoformat(),
                "end": (week_start + timedelta(days=6)).isoformat(),
            })
        current += timedelta(days=1)
    return weeks


def report_stem(start, end, weeks):
    if len(weeks) == 1 and (start == end or (start == date.fromisoformat(weeks[0]["start"]) and end == date.fromisoformat(weeks[0]["end"]))):
        return f"report_{weeks[0]['year']}_W{weeks[0]['week']:02d}"
    if start.year == end.year:
        return f"report_{start.year}_{start:%m%d}_{end:%m%d}"
    return f"report_{start:%Y_%m%d}_{end:%Y_%m%d}"


def main():
    parser = argparse.ArgumentParser(description="Resolve custom Wxx and date-range report names.")
    parser.add_argument("target", help="日期或日期段，如 2026-05-18 或 2026-04-28:2026-05-09")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    start, end = parse_range(args.target)
    weeks = iter_weeks(start, end)
    result = {
        "input": args.target,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "weeks": weeks,
        "is_cross_week": len(weeks) > 1,
        "report_stem": report_stem(start, end, weeks),
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"target: {result['start']} -> {result['end']}")
        print("weeks: " + ", ".join(week["label"] for week in weeks))
        print(f"is_cross_week: {result['is_cross_week']}")
        print(f"report_stem: {result['report_stem']}")


if __name__ == "__main__":
    main()
