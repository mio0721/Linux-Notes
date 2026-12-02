#!/usr/bin/env python3
"""Read a complete v2 log without modifying it. No hardware access."""
import argparse
from pathlib import Path
import re

RECORD = re.compile(
    r'run=([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}:\d+:\d+) '
    r'seq=(\d+) mono_ms=(\d+) average=22\.0 source=sim'
)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    args = parser.parse_args()
    try:
        raw = args.log.read_bytes()
    except OSError as exc:
        print(f'cannot read log: {exc}')
        return 2
    if not raw:
        print('empty log: no evidence')
        return 2
    problems, valid, runs = [], 0, {}
    if not raw.endswith(b'\n'):
        problems.append('last line is incomplete (missing newline)')
    for number, line in enumerate(raw.splitlines(), 1):
        try:
            match = RECORD.fullmatch(line.decode('ascii'))
        except UnicodeDecodeError:
            match = None
        if not match:
            problems.append(f'line {number}: invalid record')
            continue
        run, seq, mono = match.group(1), int(match.group(2)), int(match.group(3))
        previous = runs.get(run)
        if previous is None and seq != 0:
            problems.append(f'line {number}: run does not start at seq=0')
        if previous is not None and (seq != previous[0] + 1 or mono < previous[1]):
            problems.append(f'line {number}: sequence gap/duplicate or clock regression')
        runs[run] = (seq, mono)
        valid += 1
    print(f'valid_records={valid} runs={len(runs)} issues={len(problems)}')
    for issue in problems:
        print(issue)
    return 1 if problems else 0

if __name__ == '__main__':
    raise SystemExit(main())
