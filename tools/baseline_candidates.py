#!/usr/bin/env python3
"""Find historical baseline candidates; offline, read-only, aggregate output only."""
import argparse
import csv
import codex_audit as mod
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

TOOLS = {
    'Graphify': r'graphify',
    'Headroom': r'headroom',
    'Ponytail': r'ponytail',
    'CodeBurn': r'code[-_ ]?burn',
    'RTK': r'(?<![\w-])rtk(?![\w-])|rtk-ai',
    'Context Mode': r'context[-_ ]mode|ctx_execute|ctx_search|ctx_batch_execute',
    'Compact Handoff': r'compact[-_ ]handoff',
    'QuotaGuard': r'quotaguard|codex-quota-check|quota_gate',
    'Long Jobs': r'codex-long-jobs|long-jobs-quota',
}
PATTERNS = {k: re.compile(v, re.I) for k,v in TOOLS.items()}
MEASUREMENT = {'CodeBurn'}
FIELDS = ('input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens')

def date(s):
    if not s: return None
    try:
        t = datetime.fromisoformat(s.replace('Z','+00:00'))
        return t.astimezone(timezone.utc) if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (TypeError,ValueError): return None

def iso(t): return t.isoformat(timespec='seconds') if t else '?'
def matching(s): return {k for k,p in PATTERNS.items() if p.search(s)}
def val(r,k): return int(r.get(k) or 0)
def load_csv(path):
    with path.open(newline='',encoding='utf-8') as f: return list(csv.DictReader(f))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('audit',type=Path,help='Existing comprehensive audit directory')
    p.add_argument('--root',type=Path,default=Path.home()/'.codex')
    p.add_argument('--before',help='Independently established first optimization installation time, ISO 8601 with offset')
    p.add_argument('--scope',choices=['project','all'],default='project')
    p.add_argument('--limit',type=int,default=25)
    a=p.parse_args()
    sessions={r['session']:r for r in load_csv(a.audit/'sessions.csv')}
    usage=defaultdict(list)
    for r in load_csv(a.audit/'usage.csv'):
        if date(r.get('timestamp')): usage[r['session']].append(r)
    byid={}
    for folder in ('sessions','archived_sessions'):
        for path in (a.root/folder).rglob('*.jsonl'):
            m=mod.metadata(path);sid=m['id']
            if sid not in sessions: continue
            if sid not in byid or path.stat().st_size>byid[sid]['path'].stat().st_size: byid[sid]=m
    first={}; evidence=defaultdict(set); providers=defaultdict(set); scan_errors=Counter(); ends={}; starts={}
    def record(sid,t,kind,names):
        for name in names:
            evidence[sid].add((name,kind))
            if t and ((name,kind) not in first or t<first[name,kind][0]): first[name,kind]=(t,sid)
    for sid,m in byid.items():
        for _,e in mod.lines(m['path'],scan_errors):
            t=date(e.get('timestamp')); payload=e.get('payload') or {}; typ=e.get('type')
            if t:
                starts[sid]=min(starts.get(sid,t),t);ends[sid]=max(ends.get(sid,t),t)
            if not isinstance(payload,dict): continue
            if typ in ('session_meta','turn_context'):
                for key,v in mod.walk(payload):
                    if key in ('model_provider','provider') and isinstance(v,str):
                        # Only report known provider classes, never arbitrary provider strings.
                        known=matching(v)
                        providers[sid].add('headroom' if 'Headroom' in known else 'openai' if v.lower()=='openai' else 'other')
                        record(sid,t,'provider',known)
                # Context metadata may carry instructions, not necessarily active tooling.
                record(sid,t,'context mention',matching(mod.txt(payload)))
            elif typ=='response_item':
                kind=payload.get('type')
                if kind in mod.CALLS:
                    name,code,nested,cmds,_=mod.extract(payload)
                    record(sid,t,'tool name',matching(' '.join([name,*nested])))
                    record(sid,t,'command mention',matching(' '.join(cmds)))
                elif kind=='message' and payload.get('role') in ('system','developer','user'):
                    record(sid,t,'instruction mention',matching(mod.txt(payload.get('content',''))))
    print('=== AGENTLEAN G0 HISTORICAL BASELINE DISCOVERY ===')
    print('Audit sessions:',len(sessions),'matched local transcripts:',len(byid),'scan errors:',dict(scan_errors))
    print('First recorded evidence across ALL audited sessions (UTC; NOT installation dates):')
    for name in TOOLS:
        rows=[(t,kind,sid) for (tool,kind),(t,sid) in first.items() if tool==name]
        if not rows: print(name,': none observed');continue
        for t,kind,sid in sorted(rows): print(name,'|',kind,'|',iso(t),'|',sid)
    active=[t for (tool,kind),(t,sid) in first.items() if tool not in MEASUREMENT and kind in ('provider','tool name')]
    mentions=[t for (tool,kind),(t,sid) in first.items() if tool not in MEASUREMENT]
    cutoff=date(a.before) if a.before else min(mentions,default=None)
    if a.before and (not cutoff or not re.search(r'(?:Z|[+-]\d\d:\d\d)$',a.before)): p.error('--before requires ISO timestamp with timezone')
    print('\nEarliest provider/tool-name evidence:',iso(min(active,default=None)))
    print('Candidate cutoff:',iso(cutoff),'|', 'user-supplied candidate cutoff' if a.before else 'conservative earliest recorded mention (not installation proof)')
    if not cutoff:
        print('No optimization evidence located. Supply independently established --before; cannot select historical G0 automatically.');return
    candidates=[]; exclusions=Counter()
    # Only select full owner sessions; a session spanning the boundary cannot be treated as clean.
    for sid,r in sessions.items():
        if a.scope=='project' and r['scope']!='project': continue
        if r.get('parent_ids') or r.get('source')=='subagent': continue
        if sid not in starts or sid not in ends or not usage[sid]: exclusions['missing transcript/usage']+=1;continue
        if ends[sid]>=cutoff: exclusions['ends at/after boundary']+=1;continue
        if {name for name,kind in evidence[sid]}-MEASUREMENT: exclusions['optimization marker']+=1;continue
        if providers[sid]-{'openai'}: exclusions['non-vanilla or unknown provider']+=1;continue
        c=Counter(); models=Counter()
        for u in usage[sid]:
            c['records']+=1;models[u['model']]+=1
            for k in FIELDS:c[k]+=val(u,k)
            c['peak']=max(c['peak'],val(u,'input_tokens'))
            c['usage_anomalies']+=u.get('delta_status') not in ('initial','matched')
        # Not proof of a clean environment: silent hooks/proxies might not be recorded.
        candidates.append((sid,r,c,models))
    print('\n=== PRE-BOUNDARY OWNER CANDIDATES ===')
    print('Scope:',a.scope,'sessions:',len(candidates),'exclusions:',dict(exclusions))
    for sid,r,c,models in sorted(candidates,key=lambda x:x[2]['records'],reverse=True)[:max(0,a.limit)]:
        print(sid,'|',iso(starts[sid]),'to',iso(ends[sid]),'| models:',dict(models),'| records:',c['records'],'| input:',c['input_tokens'],'| mean:',round(c['input_tokens']/c['records']),'| uncached:',c['input_tokens']-c['cached_input_tokens'],'| output:',c['output_tokens'],'| peak:',c['peak'],'| calls:',r.get('calls'),'| compactions:',r.get('compactions') or 0,'| provider:',','.join(sorted(providers[sid])) or 'unrecorded','| usage anomalies:',c['usage_anomalies'])
    print('\n=== CANDIDATE USAGE BY MODEL (weighted means; owner only) ===')
    combined=defaultdict(Counter); model_sessions=defaultdict(set)
    for sid,r,c,models in candidates:
        for u in usage[sid]:
            m=u['model'];model_sessions[m].add(sid);s=combined[m];s['records']+=1
            for k in FIELDS:s[k]+=val(u,k)
            s['peak']=max(s['peak'],val(u,'input_tokens'))
    for model,c in sorted(combined.items(),key=lambda kv:kv[1]['records'],reverse=True):
        print(model,'| sessions:',len(model_sessions[model]),'|',dict(c),'| mean:',round(c['input_tokens']/c['records']),'| uncached:',c['input_tokens']-c['cached_input_tokens'])
    print('\n=== CANDIDATE DESCENDANTS ===')
    roots={sid for sid,r,c,models in candidates};desc=set();changed=True
    while changed:
        new={sid for sid,r in sessions.items() if set(filter(None,r.get('parent_ids','').split('|'))) & (roots|desc)}-roots
        changed=new!=desc;desc=new
    print('Identifiable descendants:',len(desc))
    print('Descendants crossing boundary or with missing timestamps:',sum(s not in ends or ends[s]>=cutoff for s in desc))
    print('Descendants with optimization markers:',sum(bool({n for n,k in evidence[s]}-MEASUREMENT) for s in desc))
    print('\nLIMITATIONS: Candidates are not verified vanilla sessions. First recorded mention is not install time; silent hooks, proxy, unrecorded settings and missing logs can escape detection. CodeBurn is treated as measurement-only. The report excludes descendant consumption from owner means; use explicit ancestry and verify scope before publishing combined totals. Historical workloads and model versions may differ. No raw prompt or command bodies printed. Session IDs and model labels remain local-sensitive.')

if __name__=='__main__': main()
