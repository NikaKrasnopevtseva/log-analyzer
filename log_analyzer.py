#!/usr/bin/env python3

import re
import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

LOG_PATTERN = re.compile(
    r'(?P<ip>\S+)\s+\S+\s+\S+\s+\[(?P<timestamp>[^\]]+)\]\s+'
    r'"(?P<method>\S+)\s+(?P<url>\S+)\s+[^"]*"\s+'
    r'(?P<status>\d{3})\s+(?P<bytes>\d+|-).*'
)


def parse_line(line: str) -> dict:
    """Парсит строку лога, возвращает словарь или None."""
    match = LOG_PATTERN.search(line)
    if not match:
        return None

    data = match.groupdict()

    try:
        timestamp = datetime.strptime(data['timestamp'], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None

    bytes_sent = None
    if data['bytes'] != '-':
        try:
            bytes_sent = int(data['bytes'])
        except ValueError:
            pass

    return {
        'ip': data['ip'],
        'timestamp': timestamp,
        'method': data['method'],
        'url': data['url'],
        'status': int(data['status']),
        'bytes': bytes_sent,
    }


def analyze_log(filepath: str, from_date: str = None, to_date: str = None) -> dict:
    """Анализирует лог-файл и возвращает статистику."""

    from_dt = datetime.strptime(from_date, "%Y-%m-%d").replace(
        tzinfo=datetime.now().astimezone().tzinfo) if from_date else None
    to_dt = datetime.strptime(to_date, "%Y-%m-%d").replace(
        tzinfo=datetime.now().astimezone().tzinfo) if to_date else None
    total = 0
    ips = Counter()
    urls = Counter()
    statuses = Counter()
    methods = Counter()
    total_bytes = 0
    unique_ips = set()
    errors = Counter()

    first_ts = None
    last_ts = None

    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            entry = parse_line(line)
            if not entry:
                continue

            if from_dt and entry['timestamp'] < from_dt:
                continue
            if to_dt and entry['timestamp'] > to_dt:
                continue

            total += 1
            ips[entry['ip']] += 1
            urls[entry['url']] += 1
            statuses[entry['status']] += 1
            methods[entry['method']] += 1
            unique_ips.add(entry['ip'])

            if entry['bytes']:
                total_bytes += entry['bytes']

            if entry['status'] >= 400:
                errors[entry['url']] += 1

            if first_ts is None or entry['timestamp'] < first_ts:
                first_ts = entry['timestamp']
            if last_ts is None or entry['timestamp'] > last_ts:
                last_ts = entry['timestamp']

    error_count = sum(statuses[code] for code in statuses if code >= 400)
    error_rate = round((error_count / total) * 100, 2) if total > 0 else 0

    return {
        'total_requests': total,
        'unique_ips': len(unique_ips),
        'total_bytes': total_bytes,
        'error_rate': error_rate,
        'first_request': first_ts.isoformat() if first_ts else None,
        'last_request': last_ts.isoformat() if last_ts else None,
        'top_ips': ips.most_common(10),
        'top_urls': urls.most_common(10),
        'status_codes': dict(statuses),
        'methods': dict(methods),
        'top_errors': errors.most_common(5),
    }


def print_table(stats: dict, top_n: int = 10):
    """Выводит статистику"""

    print("Log analysis:")

    print(f"\n Basic Statistics:")
    print(f"   Total requests:    {stats['total_requests']:,}")
    print(f"   Unique IPs:        {stats['unique_ips']:,}")
    print(f"   Total bandwidth:   {stats['total_bytes'] / 1024 / 1024:.2f} MB")
    print(f"   Error rate:        {stats['error_rate']}%")

    if stats['first_request']:
        print(f"\n Time range:")
        print(f"   From: {stats['first_request']}")
        print(f"   To:   {stats['last_request']}")

    if stats['methods']:
        print(f"\n HTTP Methods:")
        for method, count in sorted(stats['methods'].items(), key=lambda x: -x[1]):
            print(f"   {method:<10} {count:>10,}")

    if stats['status_codes']:
        print(f"\n Status Codes:")
        for code, count in sorted(stats['status_codes'].items()):
            emoji = "ok" if code < 400 else "warning️" if code < 500 else "bad"
            print(f"   {emoji} {code:<6} {count:>10,}")

    if stats['top_ips']:
        print(f"\n Top {top_n} IPs:")
        for i, (ip, count) in enumerate(stats['top_ips'][:top_n], 1):
            print(f"   {i:>2}. {ip:<20} {count:>10,} requests")

    if stats['top_urls']:
        print(f"\n Top {top_n} URLs:")
        for i, (url, count) in enumerate(stats['top_urls'][:top_n], 1):
            short_url = url[:50] + "..." if len(url) > 50 else url
            print(f"   {i:>2}. {short_url:<50} {count:>10,}")

    if stats['top_errors']:
        print(f"\n Top error URLs:")
        for i, (url, count) in enumerate(stats['top_errors'], 1):
            short_url = url[:50] + "..." if len(url) > 50 else url
            print(f"   {i:>2}. {short_url:<50} {count:>10,} errors")



def main():
    parser = argparse.ArgumentParser(description="Simple log analyzer for DevOps")
    parser.add_argument("--log", required=True, help="Path to log file")
    parser.add_argument("--from", dest="from_date", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--to", dest="to_date", help="End date (YYYY-MM-DD)")
    parser.add_argument("--top", type=int, default=10, help="Top N entries")
    parser.add_argument("--format", choices=["table", "json"], default="table")
    parser.add_argument("--output", help="Output file")

    args = parser.parse_args()

    if not Path(args.log).exists():
        print(f"Error: File not found: {args.log}")
        return 1

    try:
        stats = analyze_log(args.log, args.from_date, args.to_date)
    except Exception as e:
        print(f"Error analyzing log: {e}")
        return 1

    if args.format == "json":
        output = json.dumps(stats, indent=2, default=str, ensure_ascii=False)
    else:
        print_table(stats, args.top)
        output = None

    if args.output and args.format == "json":
        with open(args.output, "w") as f:
            f.write(output)
        print(f"Report saved to {args.output}")
    elif output:
        print(output)

    return 0


if __name__ == "__main__":
    exit(main())