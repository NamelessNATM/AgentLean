#!/usr/bin/env python3
"""Offline selection of a Codex project owner and explicitly linked descendants."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('audit', type=Path)
p.add_argument('--thread', required=True, help='Explicit owner session UUID from sessions.csv')
a = p.parse_args()

def read(name):
    with (a.audit / (name + '.csv')).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def n(r, k): return int(r.get(k) or 0)
def parents(r): return set(filter(None, r.get('parent_ids', '').split('|')))

sessions = {r['session']: r for r in read('sessions')}
usage = read('usage')
operations = read('operations')
last = defaultdict(str)
for r in usage:
    last[r['session']] = max(last[r['session']], r['timestamp'])
owner = a.thread
if owner not in sessions: raise SystemExit('Owner not present in audit.')
if parents(sessions[owner]) or sessions[owner]['source']=='subagent':
    print('WARNING: selected thread is linked as a descendant; parent usage excluded.')
selected = {owner}
while True:
    expanded = selected | {s for s,r in sessions.items() if parents(r) & selected}
    if expanded == selected: break
    selected = expanded
print('\n=== SESSION BENCHMARK SCOPE ===')
print('Owner:', owner, '| selection:', 'explicit')
print('Descendants:', len(selected)-1)
fields = ('input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens')
models = defaultdict(Counter)
per_session = defaultdict(Counter)
first = {}
times=[]
for r in sorted(usage,key=lambda r:(r['timestamp'],n(r,'line'))):
    if r['session'] not in selected: continue
    times.append(r['timestamp'])
    first.setdefault(r['session'],r)
    for c in (models[r['model']],per_session[r['session']]):
        c['records']+=1
        for k in fields: c[k]+=n(r,k)
print('Inference window:', min(times,default='none'), 'to', max(times,default='none'))
print('\n=== SESSION DETAILS ===')
for s in sorted(selected,key=lambda s:first.get(s,{}).get('timestamp','')):
    r=sessions[s]; c=per_session[s]; f=first.get(s,{})
    print(s,'|',r['model_observations'],'| first model/input:', f.get('model','?'),n(f,'input_tokens'),'| records:',c['records'],'| mean input:',round(c['input_tokens']/max(1,c['records'])),'| compactions:',r['compactions'],'| parents:',r['parent_ids'])
print('\n=== MODEL CONSUMPTION ===')
total=Counter()
for m,c in models.items():
    total.update(c)
    print(m,dict(c),'uncached:',c['input_tokens']-c['cached_input_tokens'],'mean input:',round(c['input_tokens']/max(1,c['records'])))
print('COMBINED',dict(total),'uncached:',total['input_tokens']-total['cached_input_tokens'])
print('\n=== ROUTING AND COORDINATION ===')
counts=defaultdict(Counter); tags=defaultdict(Counter); tools=defaultdict(Counter); routes=defaultdict(Counter)
for r in operations:
    if r['session'] not in selected: continue
    m=r['model'];counts[m]['outer_calls']+=1;counts[m]['result_bytes']+=n(r,'result_bytes')
    tags[m].update(filter(None,r['tags'].split('|')))
    tools[m].update(filter(None,r['nested_tools'].split('|')))
    routes[m][r['route']]+=1
for m,c in counts.items():
    print(m,dict(c),'routes:',dict(routes[m]))
    print('  tags:',{k:tags[m][k] for k in ('poll','supervisor','source_edit','quota','agent_coordination')})
    print('  static tool sites:',{k:tools[m][k] for k in ('spawn_agent','wait_agent','send_message','send_input','list_agents','close_agent','write_stdin','sleep')})
    print('  outer calls tagged poll %:',round(100*tags[m]['poll']/max(1,c['outer_calls']),2))
print('\nScope includes entire selected sessions, not a timestamp-filtered interval. Missing parent links can exclude workers. First observed input is not proof of context isolation. Static sites are not runtime invocation counts. No quota or equivalent-work savings inferred.')
