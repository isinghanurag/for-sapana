#!/usr/bin/env python3
"""Bump the ?v= cache-busting number in index.html so phones load the latest files.

    python3 tools/bump_version.py
"""
import re
from pathlib import Path

index = Path(__file__).resolve().parent.parent / "index.html"
html = index.read_text()
current = max(map(int, re.findall(r"\?v=(\d+)", html)), default=0)
index.write_text(re.sub(r"\?v=\d+", f"?v={current + 1}", html))
print(f"index.html: v{current} -> v{current + 1}")
