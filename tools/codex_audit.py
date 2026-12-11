#!/usr/bin/env python3
"""Offline Codex transcript inventory. Never executes transcript commands or calls models."""
import argparse, collections as C, csv, hashlib, json, re, shlex, sys
from pathlib import Path
from datetime import datetime, timezone

UUID = re.compile(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',re.I)
FIELDS=('input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens')
CALLS={'function_call','custom_tool_call','local_shell_call','web_search_call','mcp_tool_call'}
RESULTS={'function_call_output','custom_tool_call_output','local_shell_call_output','mcp_tool_call_output'}

def txt(v): return v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,sort_keys=True,default=str)
def sha(s): return hashlib.sha256(s.encode('utf-8',errors='replace')).hexdigest()
def stamp(s):
    try: return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
    except (ValueError,TypeError,AttributeError): return None
def num(v): return v if type(v) is int and v>=0 else 0
def counts(v):
    # Reject absent or invalid required counters rather than treating them as zero.
    if not isinstance(v,dict) or any(type(v.get(k)) is not int or v[k]<0 for k in FIELDS[:3]): return {}
    if v['cached_input_tokens']>v['input_tokens']: return {}
    return {k:num(v.get(k)) for k in FIELDS}
def walk(v):
    if isinstance(v,dict):
        for k,x in v.items():
            yield k,x
            yield from walk(x)
    elif isinstance(v,list):
        for x in v: yield from walk(x)
def lines(path, errors):
    try:
        with path.open(encoding='utf-8',errors='replace') as f:
            for i,line in enumerate(f,1):
                try:
                    e=json.loads(line)
                    if isinstance(e,dict): yield i,e
                    else: errors['non_object']+=1
                except ValueError: errors['invalid_json_line']+=1
    except OSError: errors['unreadable_file']+=1

def metadata(path):
    m={'path':path,'id':None,'cwd':'','model':'','parents':set(),'source':'unknown'}
    for i,e in lines(path,C.Counter()):
        p=e.get('payload') or {}
        if not isinstance(p,dict): continue
        if e.get('type')=='session_meta':
            m['id']=p.get('id') or p.get('session_id')
            m['cwd']=str(p.get('cwd') or '')
            m['model']=str(p.get('model') or '')
            source=p.get('source'); m['source']= 'subagent' if 'subagent' in txt(source).lower() else 'other'
            for k,v in walk(p):
                if k in ('parent_thread_id','parent_session_id','parent_id','forked_from_id') and isinstance(v,str) and UUID.fullmatch(v): m['parents'].add(v)
        elif e.get('type')=='turn_context':
            if not m['cwd']: m['cwd']=str(p.get('cwd') or '')
            if not m['model']: m['model']=str(p.get('model') or '')
        if i>=100 or (m['id'] and m['cwd'] and m['model']): break
    if not isinstance(m['id'],str) or not UUID.fullmatch(m['id']):
        matches=UUID.findall(path.name); m['id']=matches[-1] if matches else sha(str(path))[:24]
    return m

# Approximate static extraction. No evaluation of JavaScript or shell.
JS_TOOL=re.compile(r'\btools\s*\.\s*([\w]+)\s*\(')
CMD_LITERAL=re.compile(r'(?:\bcmd|["\']cmd["\'])\s*:\s*("(?:\\.|[^"\\])*")',re.S)
SHELL_TOOLS={'exec_command','shell','shell_command','terminal','run_command'}
def mask_js(s):
    # Mask quoted strings and comments so tool-shaped text inside them is not counted.
    # Template interpolations, regex literals and computed dispatch remain unresolved.
    return re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`(?:\\.|[^`\\])*`|//[^\n]*|/\*[\s\S]*?\*/',lambda m:' '*len(m.group()),s)
def extract(p):
    name=str(p.get('name') or p.get('type') or 'unknown')
    raw=p.get('arguments',p.get('input',p.get('action','')))
    if isinstance(raw,str):
        try: obj=json.loads(raw)
        except ValueError: obj=raw
    else: obj=raw
    code=txt(obj)
    if isinstance(obj,dict) and isinstance(obj.get('code'),str): code=obj['code']
    if name=='exec' or (isinstance(obj,str) and 'tools.' in obj):
        masked=mask_js(code); nested=[m.group(1) for m in JS_TOOL.finditer(masked)]
        commands=[]
        for m in CMD_LITERAL.finditer(code):
            # cmd literal begins outside a quoted string, except quoted key.
            if not masked[m.start():m.start()+3].strip() and not code[m.start():].startswith(('"cmd"',"'cmd'")): continue
            try: commands.append(json.loads(m.group(1)))
            except ValueError: pass
        return name,code,nested,commands,bool(re.search(r'\bPromise\s*\.\s*all(?:Settled)?\s*\(',masked))
    commands=[]
    if isinstance(obj,dict):
        for k in ('cmd','command'):
            x=obj.get(k)
            if isinstance(x,str): commands.append(x)
            elif isinstance(x,list) and all(isinstance(z,str) for z in x): commands.append(shlex.join(x))
    elif name in SHELL_TOOLS and isinstance(obj,str): commands=[obj]
    return name,code,[name],commands,False

def command_categories(cmd):
    # Conservative candidates, not permission checks. Unknown scripts stay unresolved.
    labels=set()
    patterns=[('quota',r'codex-quota-check|quota_gate'),('supervisor',r'codex-long-jobs-quota|codex-long-jobs\b'),('source_edit',r'\bapply_patch\b|\.write_(?:text|bytes)\s*\(|\bsed\s+-i\b|\b(?:tee|truncate|touch|mkdir|rm|mv|cp)\s+'),('git_mutation',r'\bgit\s+(?:-C\s+\S+\s+)?(?:add|commit|push|reset|checkout|switch|merge|rebase|restore|clean|stash|cherry-pick)\b'),('git_read',r'\bgit\s+(?:-C\s+\S+\s+)?(?:status|diff|log|show|rev-parse|ls-files|branch)\b'),('build_test',r'\bcargo\s+(?:test|check|build|clippy|run)\b|\bpytest\b|\b(?:npm|pnpm)\s+test\b'),('format',r'\bcargo\s+fmt\b|\brustfmt\b'),('source_read',r'\b(?:rg|grep|sed|cat|find|head|tail|ls|wc|nl|readlink|stat)\s+'),('graphify',r'\bgraphify\b')]
    for label,pat in patterns:
        if re.search(pat,cmd): labels.add(label)
    if re.search(r'\b(?:python3?|bash|sh|node|perl|awk)\s|<<|(?:^|\s)>{1,2}',cmd): labels.add('script_or_redirect')
    return labels or {'unknown_command'}

def classify(name,code,nested,commands):
    tags=set()
    for n in nested:
        x=n.lower()
        if 'write_stdin' in x: tags.add('poll')
        elif 'apply_patch' in x: tags.add('source_edit')
        elif 'headroom' in x and 'retriev' in x: tags.add('retrieval')
        elif 'graphify' in x: tags.add('graphify')
        elif any(y in x for y in ('spawn_agent','wait_agent','send_input','close_agent','resume_agent','agent_message')): tags.add('agent_coordination')
        elif any(y in x for y in ('search_tools','tool_search','list_tools')): tags.add('tool_discovery')
        elif 'context' in x and x not in SHELL_TOOLS: tags.add('context_tool')
        elif x not in SHELL_TOOLS and x!='exec': tags.add('other_tool')
    for cmd in commands: tags.update(command_categories(cmd))
    if re.search(r'\bALL_TOOLS\b',mask_js(code)): tags.add('tool_discovery')
    # Do not classify arbitrary code string as a source edit: retain uncertainty.
    if not tags: tags.add('unresolved')
    if 'source_edit' in tags: route='Terra_or_mutation_review'
    elif tags & {'unknown_command','script_or_redirect','other_tool','unresolved','agent_coordination'}: route='manual_review'
    elif tags <= {'poll','quota','supervisor','format','build_test','git_mutation'}: route='deterministic_candidate'
    elif tags <= {'source_read','git_read','retrieval','graphify','tool_discovery','context_tool'}: route='worker_or_exact_read_candidate'
    else: route='mixed_review'
    return sorted(tags),route

PID=re.compile(r'(?:session\s*id["\']?\s*[:=]?\s*|session_id["\']?\s*[:=]\s*["\']?)(\d+)',re.I)
def pids(s): return sorted(set(PID.findall(s.replace('\\"','"').replace('\\\\"','"'))))
RANGE=re.compile(r"\bsed\s+-n\s+['\"](\d+),(\d+)p['\"]\s+((?:'[^']+'|\"[^\"]+\"|[^\s;&|]+))")
def ranges(cmd):
    for a,b,p in RANGE.findall(cmd):
        a,b=int(a),int(b)
        if 0<a<=b: yield p.strip('\"\''),a,b

def merge_intervals(xs,a,b):
    overlap=sum(max(0,min(b,y)-max(a,x)+1) for x,y in xs)
    merged=[]
    for x,y in sorted(xs+[(a,b)]):
        if merged and x<=merged[-1][1]+1: merged[-1]=(merged[-1][0],max(y,merged[-1][1]))
        else: merged.append((x,y))
    return merged,overlap

def writer(path,fields):
    f=path.open('w',newline='',encoding='utf-8'); w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();return f,w

def run(args):
    root=Path(args.root).expanduser(); out=Path(args.out).expanduser()
    if not root.is_dir(): raise SystemExit('Codex root does not exist.')
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    paths=sorted(set(p for folder in ('sessions','archived_sessions') for p in (root/folder).rglob('*.jsonl')))
    byid={}; duplicates=0
    for path in paths:
        m=metadata(path); sid=m['id']
        if sid in byid:
            duplicates+=1
            # Prefer longer persisted transcript; divergent copies not merged.
            if path.stat().st_size<=byid[sid]['path'].stat().st_size: continue
        byid[sid]=m
    project=Path(args.project).expanduser().resolve() if args.project else None
    def inside(m):
        if not project: return True
        if not m['cwd']: return False
        try: return Path(m['cwd']).expanduser().resolve().is_relative_to(project)
        except (OSError,ValueError): return False
    selected={sid for sid,m in byid.items() if inside(m)}
    change=True
    while change:
        old=len(selected); selected.update(sid for sid,m in byid.items() if m['parents']&selected);change=len(selected)!=old
    op_fields='session scope model turn call_line timestamp name tags route nested_tools static_commands explicit_parallel argument_bytes result_bytes result_count repeated_arguments repeated_result_bytes overlap_lines requested_lines previous_tags call_hash result_hashes process_ids'.split()
    token_fields='session scope model turn line timestamp input_tokens cached_input_tokens output_tokens reasoning_output_tokens delta_input delta_cached delta_output delta_reasoning delta_status preceding_tags'.split()
    poll_fields='session scope model process launch_line first_poll last_poll polls elapsed_launch_to_last_poll tags'.split()
    sess_fields='session scope generation model_observations source parent_ids calls results unmatched_results inference_records input_tokens cached_input_tokens output_tokens reasoning_output_tokens compactions preedit_calls preedit_input preedit_cached preedit_output preedit_result_bytes first_edit_detected'.split()
    turn_fields='session scope turn model calls preedit_calls preedit_input preedit_cached preedit_output preedit_result_bytes first_edit_detected'.split()
    command_fields='session scope model turn call_line command_index command_hash tags command_bytes'.split()
    handles=[]
    for name,fields in [('operations',op_fields),('usage',token_fields),('polling',poll_fields),('sessions',sess_fields),('turns',turn_fields),('commands',command_fields)]: handles.append(writer(out/(name+'.csv'),fields))
    ow,uw,pw,sw,tw,cw=[x[1] for x in handles]
    quality=C.Counter(duplicate_session_files=duplicates); aggregates=C.defaultdict(C.Counter); model_usage=C.defaultdict(C.Counter); cat=C.defaultdict(C.Counter); routes=C.defaultdict(C.Counter); model_routes=C.defaultdict(C.Counter); model_orient=C.defaultdict(C.Counter); command_totals=C.Counter(); nested_counts=C.Counter(); transitions=C.Counter(); orientation=C.defaultdict(C.Counter); result_index={}; cross=C.Counter(); jobcounts=C.Counter(); jobnames=[]
    for sid,m in byid.items():
        scope='project' if sid in selected else 'other'; scopes=['all',scope]; calls={}; ops=[]; models=C.Counter(); stats=C.Counter(); early=C.Counter(); turnstats=C.defaultdict(C.Counter); turn='initial'; model=m['model'] or 'unknown'; seen_edit=False; last_total=None; last_tags=''; seen_args=set(); seen_results=set(); intervals={}; launches={}; polling=C.defaultdict(list); first_ts=None; last_ts=None
        for i,e in lines(m['path'],quality):
            p=e.get('payload') or {}; event=e.get('type'); t=e.get('timestamp',''); tt=stamp(t)
            if not isinstance(p,dict): quality['non_object_payload']+=1;continue
            k=p.get('type'); cid=p.get('call_id') or p.get('id');
            if tt is not None: first_ts=tt if first_ts is None else min(first_ts,tt);last_ts=tt if last_ts is None else max(last_ts,tt)
            if event=='turn_context':
                model=str(p.get('model') or model);models[model]+=1
                turn=str(p.get('turn_id') or turn)
            if k=='task_started' and event=='event_msg': turn=str(p.get('turn_id') or f'line-{i}');last_tags=''
            if event=='compacted': stats['compactions']+=1;intervals.clear()
            if k=='token_count':
                info=p.get('info') or {}
                if not isinstance(info,dict): quality['token_count_missing_usage']+=1;continue
                total=counts(info.get('total_token_usage')); last=counts(info.get('last_token_usage'))
                if not total or not last: quality['token_count_missing_usage']+=1;continue
                if total==last_total: quality['repeated_adjacent_total']+=1;continue
                delta={key:total[key]-(last_total or {}).get(key,0) for key in FIELDS}
                status='initial' if last_total is None else 'matched' if delta==last else 'mismatch'
                if any(v<0 for v in delta.values()): status='counter_decrease'
                quality['usage_'+status]+=1;last_total=total
                stats['inference_records']+=1;stats.update(last)
                for s in scopes: model_usage[s,model].update(last);model_usage[s,model]['records']+=1
                if not seen_edit:
                    early.update(last)
                    for s in scopes: model_orient[s,model].update(last)
                ts=turnstats[turn];ts['model']=model
                if not ts['first_edit_detected']: ts['preedit_input']+=last['input_tokens'];ts['preedit_cached']+=last['cached_input_tokens'];ts['preedit_output']+=last['output_tokens']
                uw.writerow(dict(session=sid,scope=scope,model=model,turn=turn,line=i,timestamp=t,**last,delta_input=delta['input_tokens'],delta_cached=delta['cached_input_tokens'],delta_output=delta['output_tokens'],delta_reasoning=delta['reasoning_output_tokens'],delta_status=status,preceding_tags=last_tags))
                continue
            if event!='response_item': continue
            if k=='message':
                role=str(p.get('role','unknown')); size=len(txt(p.get('content','')).encode());stats['message_bytes_'+role]+=size
                if role in ('system','developer','user') and not seen_edit: stats['preedit_message_bytes_'+role]+=size
            if k in CALLS:
                name,code,nested,cmds,parallel=extract(p);tags,route=classify(name,code,nested,cmds); tagstr='|'.join(tags);fingerprint=sha(name+'\0'+code)
                ts=turnstats[turn];ts['model']=model;ts['calls']+=1
                editing='source_edit' in tags
                before=not seen_edit and not editing; before_turn=not ts['first_edit_detected'] and not editing
                if editing: seen_edit=True;ts['first_edit_detected']=1;intervals.clear()
                if tags and set(tags)&{'git_mutation','format','script_or_redirect','unknown_command'}: intervals.clear()
                if before: early['calls']+=1
                if before_turn: ts['preedit_calls']+=1
                stats['calls']+=1
                op=dict(session=sid,scope=scope,model=model,turn=turn,call_line=i,timestamp=t,name=name,tags=tagstr,route=route,nested_tools='|'.join(nested),static_commands=len(cmds),explicit_parallel=int(parallel),argument_bytes=len(code.encode()),result_bytes=0,result_count=0,repeated_arguments=int(fingerprint in seen_args),repeated_result_bytes=0,overlap_lines=0,requested_lines=0,previous_tags=last_tags,call_hash=fingerprint,result_hashes=[],process_ids=[],before=before,before_turn=before_turn,tt=tt)
                seen_args.add(fingerprint)
                for ci,cmd in enumerate(cmds):
                    cmdtags='|'.join(sorted(command_categories(cmd)))
                    cw.writerow(dict(session=sid,scope=scope,model=model,turn=turn,call_line=i,command_index=ci,command_hash=sha(cmd),tags=cmdtags,command_bytes=len(cmd.encode())))
                    for s in scopes: command_totals[s,cmdtags]+=1
                    if set(tags)<= {'source_read','git_read'}:
                        for path,a,b in ranges(cmd):
                            intervals[path],n=merge_intervals(intervals.get(path,[]),a,b);op['overlap_lines']+=n;op['requested_lines']+=b-a+1
                if 'poll' in tags:
                    op['process_ids']=pids(code)
                    if not op['process_ids']: quality['poll_without_process_id']+=1
                    for pid in op['process_ids']: polling[pid].append(op)
                if cid:
                    if cid in calls: quality['repeated_call_id']+=1
                    calls[cid]=op
                else: quality['call_without_id']+=1
                ops.append(op);last_tags=tagstr
                continue
            if k in RESULTS:
                stats['results']+=1
                if cid not in calls: stats['unmatched_results']+=1;continue
                op=calls[cid]; value=p.get('output',p.get('content',p.get('result','')));raw=txt(value); size=len(raw.encode());h=sha(raw)
                op['result_count']+=1;op['result_bytes']+=size;op['result_hashes'].append(h)
                if op['before']: early['result_bytes']+=size
                if op['before_turn']: turnstats[op['turn']]['preedit_result_bytes']+=size
                if raw.strip():
                    if h in seen_results: op['repeated_result_bytes']+=size
                    seen_results.add(h)
                    if size>=128:
                        # only exact serialized matches; no claim of semantic redundancy
                        prev=result_index.get(h)
                        if prev and prev[0]!=sid:
                            cross['cross_session_matches']+=1;cross['cross_session_bytes']+=size
                            if prev[1]!=op['model']: cross['cross_model_matches']+=1;cross['cross_model_bytes']+=size
                            if prev[0] in m['parents'] or sid in byid[prev[0]]['parents']: cross['explicit_parent_child_matches']+=1
                        if prev is None: result_index[h]=(sid,op['model'])
                if 'poll' not in op['tags'].split('|'):
                    for pid in pids(raw): launches.setdefault(pid,[]).append(op)
        for op in ops:
            if not op['result_count']: quality['call_without_matched_result']+=1
            for s in scopes:
                c=cat[s,op['tags']];c['calls']+=1;c['argument_bytes']+=op['argument_bytes'];c['result_bytes']+=op['result_bytes'];c['repeated_arguments']+=op['repeated_arguments'];c['repeated_result_bytes']+=op['repeated_result_bytes'];c['requested_lines']+=op['requested_lines'];c['overlap_lines']+=op['overlap_lines'];c['parallel']+=op['explicit_parallel']
                routes[s,op['route']]['calls']+=1;routes[s,op['route']]['result_bytes']+=op['result_bytes']
                model_routes[s,op['model'],op['route']]['calls']+=1;model_routes[s,op['model'],op['route']]['result_bytes']+=op['result_bytes']
                for n in op['nested_tools'].split('|'):
                    if n: nested_counts[s,n]+=1
                if op['previous_tags']: transitions[s,op['previous_tags'],op['tags']]+=1
            ow.writerow({**op,'result_hashes':'|'.join(op['result_hashes']),'process_ids':'|'.join(op['process_ids'])})
        for pid,ps in polling.items():
            candidates=[x for x in launches.get(pid,[]) if x['call_line']<ps[0]['call_line']]; launch=max(candidates,key=lambda x:x['call_line']) if candidates else None
            if not launch: quality['unmatched_poll_process']+=1
            elapsed=ps[-1]['tt']-launch['tt'] if launch and ps[-1]['tt'] is not None and launch['tt'] is not None else None
            pw.writerow(dict(session=sid,scope=scope,model=ps[0]['model'],process=pid,launch_line=launch['call_line'] if launch else '',first_poll=ps[0]['timestamp'],last_poll=ps[-1]['timestamp'],polls=len(ps),elapsed_launch_to_last_poll=round(elapsed,3) if elapsed is not None else '',tags=launch['tags'] if launch else 'unmatched'))
            for s in scopes:
                aggregates[s]['polled_process_groups']+=1;aggregates[s]['poll_operations_static']+=len(ps)
                if elapsed is not None and elapsed>=20: aggregates[s]['polls_for_groups_elapsed_ge20s']+=len(ps);aggregates[s]['groups_elapsed_ge20s']+=1
        for s in scopes:
            aggregates[s].update(stats);aggregates[s]['sessions']+=1;aggregates[s]['explicit_parent_links']+=len(m['parents']);aggregates[s]['subagent_source_sessions']+=m['source']=='subagent';orientation[s].update(early);orientation[s]['sessions_with_detected_edit']+=seen_edit
        sw.writerow(dict(session=sid,scope=scope,generation='',model_observations='|'.join(models) or model,source=m['source'],parent_ids='|'.join(sorted(m['parents'])),**stats,preedit_calls=early['calls'],preedit_input=early['input_tokens'],preedit_cached=early['cached_input_tokens'],preedit_output=early['output_tokens'],preedit_result_bytes=early['result_bytes'],first_edit_detected=int(seen_edit)))
        for tr,ts in turnstats.items(): tw.writerow(dict(session=sid,scope=scope,turn=tr,**ts))
    for path in (root/'long-jobs-quota'/'jobs').glob('*/state.json'):
        try: j=json.loads(path.read_text()); owner=j.get('owner_thread_id'); status=str(j.get('status','unknown'));jobcounts['all:'+status]+=1
        except (OSError,ValueError,AttributeError): quality['unreadable_job_state']+=1;continue
        if owner in selected: jobcounts['project:'+status]+=1
    for f,w in handles:f.close()
    with (out/'categories.csv').open('w',newline='') as f:
        fields=['scope','tags','calls','argument_bytes','result_bytes','repeated_arguments','repeated_result_bytes','requested_lines','overlap_lines','parallel'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for (s,t),c in sorted(cat.items()):w.writerow(dict(scope=s,tags=t,**c))
    with (out/'transitions.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['scope','from_tags','to_tags','count']);w.writerows((s,a,b,n) for (s,a,b),n in transitions.most_common())
    with (out/'models.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['scope','model','records',*FIELDS]);w.writeheader()
        for (s,m),c in sorted(model_usage.items()):w.writerow(dict(scope=s,model=m,**c))
    report=['AGENTLEAN CODEX OFFLINE AUDIT','Scope: persisted sessions and archived_sessions; no model calls.','Project scope = cwd match and explicit descendant links; without --project all sessions are selected.','No raw prompt, command or result bodies exported. Local reports contain identifiers and fingerprints; review before sharing.','Usage = deduplicated adjacent cumulative observations, summing last_token_usage; inspect mismatch counts.','Routing labels are candidates, not authorization or proven savings.','']
    for s in ('all','project'):
        c=aggregates[s];report += [f'=== {s.upper()} ===',f'Sessions: {c["sessions"]:,}; tool calls: {c["calls"]:,}; results: {c["results"]:,}; unmatched results: {c["unmatched_results"]:,}',f'Inference records: {c["inference_records"]:,}; compactions: {c["compactions"]:,}',f'Input: {c["input_tokens"]:,}; cached: {c["cached_input_tokens"]:,}; uncached: {c["input_tokens"]-c["cached_input_tokens"]:,}',f'Output: {c["output_tokens"]:,}; reasoning (included in output when provider reports it): {c["reasoning_output_tokens"]:,}',f'Explicit parent links: {c["explicit_parent_links"]}; subagent-source sessions: {c["subagent_source_sessions"]}',f'Polled process groups: {c["polled_process_groups"]}; static poll operations: {c["poll_operations_static"]}; groups elapsed >=20s: {c["groups_elapsed_ge20s"]}; polls in those groups: {c["polls_for_groups_elapsed_ge20s"]}', 'MODELS (observed, not inferred from requested aliases)']
        for (sc,m),u in sorted(model_usage.items(),key=lambda item:item[1]['input_tokens'],reverse=True):
            if sc==s:report.append(f'{m}: records={u["records"]:,} input={u["input_tokens"]:,} cached={u["cached_input_tokens"]:,} output={u["output_tokens"]:,} reasoning={u["reasoning_output_tokens"]:,}')
        report.append('ROUTING CANDIDATES (mutually exclusive outer-call classification)')
        for (sc,r),u in sorted(routes.items(),key=lambda item:item[1]['calls'],reverse=True):
            if sc==s:report.append(f'{r}: calls={u["calls"]:,}; result KiB={u["result_bytes"]/1024:,.1f}')
        report.append('ROUTING BY MODEL')
        for (sc,m,r),u in sorted(model_routes.items(),key=lambda item:item[1]['calls'],reverse=True):
            if sc==s:report.append(f'{m} / {r}: calls={u["calls"]:,}; result KiB={u["result_bytes"]/1024:,.1f}')
        report.append('TOP STATIC COMMAND TAG COMBINATIONS')
        for (sc,t),n in [(key,n) for key,n in command_totals.most_common() if key[0]==s][:20]:report.append(f'{t}: {n:,}')
        report.append('OPERATION TAGS (nonexclusive; mixed calls retain all detected tags)')
        tag_totals=C.defaultdict(C.Counter)
        for (sc,t),u in cat.items():
            if sc==s:
                for tag in t.split('|'):tag_totals[tag].update(u)
        for t,u in sorted(tag_totals.items(),key=lambda item:item[1]['calls'],reverse=True):report.append(f'{t}: calls={u["calls"]:,}; inclusive result KiB={u["result_bytes"]/1024:,.1f}; repeated args={u["repeated_arguments"]:,}')
        report.append('TOP STATIC TOOL INVOCATIONS (literal call sites, not runtime counts)')
        for (sc,t),n in [(key,n) for key,n in nested_counts.most_common() if key[0]==s][:25]:report.append(f'{t}: {n:,}')
        report.append('ORIENTATION PREFIX (before first detected edit; includes whole no-edit sessions)')
        report.append(txt(dict(orientation[s])))
        for (sc,m),u in sorted(model_orient.items(),key=lambda item:item[1]['input_tokens'],reverse=True):
            if sc==s:report.append(f'{m}: pre-first-detected-edit input={u["input_tokens"]:,}; cached={u["cached_input_tokens"]:,}')
        report.append('TOP CONSECUTIVE TOOL TAG PAIRS (not proven independent)')
        for (sc,a,b),n in [(key,n) for key,n in transitions.most_common() if key[0]==s][:12]:report.append(f'{a} -> {b}: {n:,}')
        report.append('')
    report+=['=== DATA QUALITY ===',txt(dict(quality)),'=== EXACT CROSS-SESSION RESULT MATCHES (all scopes, >=128 bytes) ===',txt(dict(cross)),'=== PERSISTED QUOTA LONG JOB STATES ===',txt(dict(jobcounts)),'','Detailed CSVs: operations, usage, polling, sessions, turns, commands, categories, transitions, models.','Limitations: static JavaScript/shell parsing misses dynamic dispatch; mixed result bytes cannot be attributed to individual nested calls; source-range overlap is literal sed ranges within a conservative epoch, not semantic redundancy; process elapsed is not measured runtime; explicit parent links may be absent; no private reasoning reconstruction or cache-price/quota attribution.']
    result='\n'.join(report)+'\n';(out/'report.txt').write_text(result);print(result);print('Local output directory:',out)
    if not paths: print('WARNING: no persisted transcripts found',file=sys.stderr)
    (out/'manifest.json').write_text(json.dumps({'schema_version':1,'tool':'agentlean-codex-audit','project_filter':bool(project),'selected_sessions':len(selected),'transcript_files':len(paths),'unique_sessions':len(byid),'quality':dict(quality),'counting_policy':'last_token_usage; adjacent cumulative dedup; required input/cache/output counters; invalid counters skipped'},indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',default='~/.codex');p.add_argument('--project');p.add_argument('--out',required=True);run(p.parse_args())
