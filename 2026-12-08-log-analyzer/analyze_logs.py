"""Parse web-server access logs and report traffic and error stats."""
import re
import statistics
from collections import Counter

LINE = re.compile(r'(?P<ip>\S+) .* "(?P<method>[A-Z]+) (?P<path>\S+) [^"]*" (?P<status>\d{3}) (?P<ms>\d+)')

SAMPLE = """\
10.0.0.1 - - [01/Nov/2026:10:00:01] "GET /api/users HTTP/1.1" 200 45
10.0.0.2 - - [01/Nov/2026:10:00:02] "GET /api/orders HTTP/1.1" 500 310
10.0.0.1 - - [01/Nov/2026:10:00:03] "POST /api/orders HTTP/1.1" 201 120
10.0.0.3 - - [01/Nov/2026:10:00:04] "GET /api/users HTTP/1.1" 200 52
10.0.0.2 - - [01/Nov/2026:10:00:05] "GET /missing HTTP/1.1" 404 8
"""


def parse(lines):
    return [m.groupdict() for line in lines if (m := LINE.search(line))]


def report(entries):
    ms = sorted(int(e["ms"]) for e in entries)
    return {
        "requests": len(entries),
        "top_paths": Counter(e["path"] for e in entries).most_common(3),
        "status_codes": dict(Counter(e["status"] for e in entries)),
        "error_rate": sum(e["status"].startswith(("4", "5")) for e in entries) / len(entries),
        "median_ms": statistics.median(ms),
        "p95_ms": ms[min(len(ms) - 1, int(0.95 * len(ms)))],
    }


if __name__ == "__main__":
    print(report(parse(SAMPLE.splitlines())))
