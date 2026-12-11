#!/usr/bin/env python3
"""Read-only structural, integrity and syntax checks; no model or network calls."""
from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path
import re
import tomllib
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def check() -> None:
    errors: list[str] = []
    counts: dict[str, int] = {}

    def count(kind: str) -> None:
        counts[kind] = counts.get(kind, 0) + 1

    def fail(message: str) -> None:
        errors.append(message)

    def digest(base: Path, name: str, expected: str) -> None:
        path = (base / name).resolve()
        if not path.is_relative_to(base.resolve()):
            fail(f'Out-of-tree manifest entry: {name}')
            return
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            fail(f'Published hash mismatch: {path.relative_to(ROOT)}')
        count('published hashes')

    history = json.loads((ROOT / 'configurations/history/manifest.json').read_text())
    for entry in history:
        digest(ROOT / 'configurations', entry['published_path'], entry['published_sha256'])
    provenance = json.loads((ROOT / 'integrations/provenance.json').read_text())
    for name, expected in provenance['published_sha256'].items():
        digest(ROOT / 'integrations', name, expected)

    # Check maintained source trees only, not user-created audit output.
    for directory in ('tools', 'installer', 'integrations', 'tests', 'scripts', 'configurations', 'assets'):
        for path in sorted((ROOT / directory).rglob('*')):
            if not path.is_file() or '__pycache__' in path.parts:
                continue
            try:
                if path.suffix == '.py' or path.name == 'codex-quota-check':
                    ast.parse(path.read_text(), filename=str(path.relative_to(ROOT)))
                    count('Python syntax')
                elif path.suffix == '.json':
                    json.loads(path.read_text())
                    count('JSON syntax')
                elif path.name.endswith(('.toml', '.toml.example')):
                    tomllib.loads(path.read_text())
                    count('TOML syntax')
                elif path.suffix == '.svg':
                    ET.parse(path)
                    count('SVG XML syntax')
            except (OSError, UnicodeError, ValueError, SyntaxError, ET.ParseError) as exc:
                fail(f'{path.relative_to(ROOT)}: {exc}')

    with (ROOT / 'benchmarks/generations.csv').open(newline='') as handle:
        rows = list(csv.DictReader(handle))
    if len({row['generation'] for row in rows}) != len(rows):
        fail('Duplicate benchmark generation')
    for row in rows:
        n = int(row['owner_inference_records'])
        tokens = int(row['owner_cumulative_input'])
        if n <= 0 or tokens < 0 or round(tokens / n) != int(row['mean_owner_input']):
            fail(f"Inconsistent benchmark mean: {row['generation']}")
        count('benchmark rows')

    # Best-effort file-target checks for simple Markdown inline links and HTML img src.
    # No network checking, Markdown renderer validation, fragment validation or full parser.
    docs = list(ROOT.glob('*.md'))
    for directory in ('docs', 'benchmarks', 'configurations', 'integrations', 'installer', 'tools', 'releases', '.github'):
        docs.extend((ROOT / directory).rglob('*.md'))
    for path in sorted(set(docs)):
        fenced = False
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if re.match(r'^\s*(```|~~~)', line):
                fenced = not fenced
                continue
            if fenced:
                continue
            # Nested image links are also recognized by the second pattern.
            targets = re.findall(r'\]\(([^\s()]+)\)', line)
            targets += re.findall(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', line)
            for target in targets:
                url = urlsplit(target)
                if url.scheme or url.netloc or not url.path or target.startswith('/'):
                    continue
                destination = (path.parent / unquote(url.path)).resolve()
                if not destination.is_relative_to(ROOT) or not destination.exists():
                    fail(f'{path.relative_to(ROOT)}:{number}: invalid local target {target}')
                count('local link targets')

    for kind, n in sorted(counts.items()):
        print(f'{kind}: {n}')
    if errors:
        for message in errors:
            print('FAIL:', message)
        raise SystemExit(1)
    print('PASS: repository structural checks (not live validation)')


if __name__ == '__main__':
    check()
