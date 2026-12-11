#!/usr/bin/env python3
"""Read-only correlation of long verification launches with prior quota observations."""
import csv
import json
import re
import argparse
from pathlib import Path

from codex_audit import extract, txt, metadata, sha

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('audit', type=Path)
parser.add_argument('--thread', required=True, help='Session UUID from sessions.csv')
parser.add_argument('--root', type=Path, default=Path.home()/'.codex')
parser.add_argument('--min-seconds', type=float, default=20)
args = parser.parse_args()
if args.min_seconds < 0: parser.error('--min-seconds must be nonnegative')
audit = args.audit.expanduser()
sid = args.thread
with (audit / 'polling.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['session'] == sid and 'build_test' in r['tags'].split('|') and r['launch_line'] and float(r['elapsed_launch_to_last_poll'] or 0) >= args.min_seconds]
byline = {}
for r in rows:
    byline.setdefault(int(r['launch_line']), []).append(r)
paths = [p for d in ('sessions', 'archived_sessions') for p in (args.root.expanduser()/d).rglob('*.jsonl') if metadata(p)['id']==sid]
if not paths:
    raise SystemExit('Owner transcript not found.')
path = max(sorted(paths), key=lambda p: p.stat().st_size)
with (audit/'operations.csv').open(newline='', encoding='utf-8') as f:
    hashes = {int(r['call_line']):r['call_hash'] for r in csv.DictReader(f) if r['session']==sid}
print('Transcript:', path.name)
print('Target groups:', len(rows), '| distinct launch records:', len(byline))
quota_calls = set()
quota = None
matches = 0
for i, line in enumerate(path.open(encoding='utf-8', errors='replace'), 1):
    try:
        e = json.loads(line)
    except ValueError:
        continue
    if e.get('type') != 'response_item':
        continue
    p = e.get('payload') or {}
    kind = p.get('type')
    cid = p.get('call_id') or p.get('id')
    if kind in ('function_call', 'custom_tool_call', 'local_shell_call', 'mcp_tool_call'):
        name, code, nested, commands, parallel = extract(p)
        if 'codex-quota-check' in code and cid:
            quota_calls.add(cid)
        if i in byline and hashes.get(i) != sha(name+'\0'+code):
            print('Launch line',i,'fingerprint mismatch; re-audit unchanged transcripts.')
            continue
        if i in byline:
            matches += len(byline[i])
            print('\nLaunch line:', i, '| UTC:', e.get('timestamp'))
            for r in byline[i]:
                print('  Process:', r['process'], '| polls:', r['polls'], '| elapsed:', r['elapsed_launch_to_last_poll'])
            print('  Prior observed quota:', quota if quota else 'UNKNOWN')
            print('  Tool:', name, '| static tools:', ', '.join(nested), '| explicit parallel:', parallel)
            print('  Static command count:', len(commands))
            for cmd in commands:
                # Print only recognized operation names, never arbitrary raw shell arguments.
                ops = re.findall(r'\b(?:cargo\s+(?:fmt|test|check|build|clippy|run)|git\s+(?:status|diff|log|show|rev-parse|add|commit|push)|codex-long-jobs-quota|codex-quota-check)\b', cmd)
                print('  Recognized operations:', ' -> '.join(ops) if ops else '(unclassified)')
                print('  Shell connectors (heuristic):', '&&' if '&&' in cmd else '-', ';' if ';' in cmd else '-')
    elif kind in ('function_call_output','custom_tool_call_output','local_shell_call_output','mcp_tool_call_output') and cid in quota_calls:
        raw = txt(p.get('output', p.get('content', p.get('result', ''))))
        raw = re.sub(r'\\+"', '"', raw)
        # A new failed/unparseable check invalidates earlier evidence rather than silently using it.
        fields = {}
        for key in ('version','source','decision','five_hour_decision','weekly_decision','five_hour_used','weekly_used','admission','estimated_five_hour_cost'):
            vals = set(re.findall(r'"'+re.escape(key)+r'"\s*:\s*("[^"\n]*"|[0-9.]+)',raw))
            if len(vals) == 1:
                fields[key] = next(iter(vals)).strip('"')
            elif len(vals)>1:
                fields[key] = 'AMBIGUOUS'
        quota = {'time': e.get('timestamp'), **fields} if fields.get('source') == 'app_server' and fields.get('decision') in ('PROCEED','CAUTION','RESTRICTED','WRAP_UP','STOP','QUOTA_UNKNOWN') else {'time': e.get('timestamp'), 'decision': 'UNPARSED_OR_FAILED'}
print('\nMatched target groups:', matches, '/', len(rows))
print('Prior observation is not proof of admission for a specific launch. Static command extraction is approximate.')
if matches != len(rows): raise SystemExit(2)
