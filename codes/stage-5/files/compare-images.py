#!/usr/bin/env python3
"""Compare logical image bytes. Does not benchmark guest memory or boot time."""
import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    for name in ('Image', 'rootfs.ext4', 'rootfs.squashfs'):
        a, b = args.baseline / name, args.candidate / name
        if not a.is_file() or not b.is_file():
            print(f'{name}: not compared (missing in one directory)')
            continue
        before, after = a.stat().st_size, b.stat().st_size
        change = 'n/a' if before == 0 else f'{(after-before)/before*100:+.2f}%'
        print(f'{name}: before={before} after={after} delta={after-before:+d} change={change}')

if __name__ == '__main__':
    main()
