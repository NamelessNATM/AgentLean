#!/usr/bin/env python3
"""Conservative local AgentLean installer. No network, model calls or third-party execution."""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import grp
import pwd
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid
from dataclasses import dataclass

REPO = Path(__file__).resolve().parents[1]
COMPONENTS = {
    'core': 'Core execution and verification policy',
    'context': 'Conditional context-tool policy (install upstream tools separately)',
    'handoff': 'Compact Handoff policy (validated hooks required)',
    'quota-controller': 'Recovered quota controller executable',
    'quota-policy': 'Quota governance instructions (live controller must be validated)',
    'routing': 'Native Luna/Sol role definitions and delegation policy',
    'long-jobs-launcher': 'Recovered launcher (pinned, patched upstream checkout required)',
    'hibernation': 'Experimental G5.1 policy (validated completion path required)',
}
POLICIES = {'core':'00-core.md','context':'10-context.md','handoff':'20-handoff.md',
            'quota-policy':'30-quota.md','routing':'40-routing.md','hibernation':'50-hibernation-experimental.md'}
DEPS = {'quota-policy':('quota-controller',), 'long-jobs-launcher':('quota-controller',),
        'hibernation':('quota-policy','long-jobs-launcher')}
ACK = {'handoff','quota-policy','routing','hibernation'}
CONTROLLER = 'integrations/quota-controller/codex-quota-check'
LAUNCHER = 'integrations/quota-aware-long-jobs/launcher/codex-long-jobs-quota'
QG = '086c74e8a61b702c5f8a9666a7b6c11b2b3dc6dd'
LJ = '4a31fa2982f6724fdf4b00b651c610e08278cd2b'
LJ_HASHES = {
    'scripts/codex_long_jobs.py':'4e5cf07fd030b872d907e2894bbf810ca3d8a8229102ef9f3e1b40e13a2cb5d2',
    'scripts/queue_wake.py':'3d876a26e36ab2b1936c08560ab7c966498a6acbe20692a2d348bdccbd58e12d',
    'scripts/quota_gate.py':'fa13e20365941f065fd51e1c9742dda926a32f06e8b9a2da069c0041c218a552',
    'tests/test_quota_queue.py':'4a8873afe794f99627817826e0b6ff0633e13c4367f21b6055258d1d0e27e3f6',
}

class Refusal(Exception):
    pass

def digest(b):
    return hashlib.sha256(b).hexdigest() if b is not None else None

def marker(component, end=False):
    return f'<!-- AgentLean {component} {"END" if end else "BEGIN"} -->'.encode()

def atomic(path, data, mode):
    """Single-file replacement; caller checks ownership, symlinks and expected state."""
    if data is None:
        if path.exists():
            path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.agentlean-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            os.fchmod(f.fileno(), mode)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)

@dataclass
class Change:
    path: str
    before: bytes | None
    mode_before: int | None
    after: bytes
    mode_after: int
    kind: str

class Installer:
    def __init__(self, home=None, repo=REPO):
        self.home = Path(home or Path.home()).resolve()
        self.repo = Path(repo).resolve()
        self.state = self.home / '.local/state/agentlean/installer-v1'
        self.virtual = {}
        user = pwd.getpwuid(os.getuid())
        group = grp.getgrgid(user.pw_gid)
        self.private_gid = (user.pw_gid if group.gr_name == user.pw_name
                            and set(group.gr_mem) <= {user.pw_name}
                            and all(p.pw_uid == user.pw_uid for p in pwd.getpwall() if p.pw_gid == user.pw_gid)
                            else None)

    def path(self, rel):
        p = Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts:
            raise Refusal('Invalid target path')
        cur = self.home
        for part in p.parts:
            cur = cur / part
            if cur.is_symlink():
                raise Refusal(f'Symlink target or ancestor: {cur}')
            if cur.exists():
                st = cur.stat()
                if st.st_uid != os.getuid():
                    raise Refusal(f'Not owned by current user: {cur}')
                if st.st_mode & 0o002 or (st.st_mode & 0o020 and st.st_gid != self.private_gid):
                    raise Refusal(f'Shared writable target: {cur}')
                if cur != self.home / p and not cur.is_dir():
                    raise Refusal(f'Non-directory ancestor: {cur}')
        return cur

    def read(self, rel):
        p = self.path(rel)
        if not p.exists():
            return None, None
        if not p.is_file() or p.stat().st_nlink != 1:
            raise Refusal(f'Not a single-link regular file: {rel}')
        return p.read_bytes(), stat.S_IMODE(p.stat().st_mode)

    def source(self, rel):
        p = self.repo / rel
        if not p.is_file():
            raise Refusal(f'Missing repository file: {rel}; use full AgentLean checkout')
        return p.read_bytes()

    def get(self, rel):
        return self.virtual[rel] if rel in self.virtual else self.read(rel)

    def manifests(self):
        self.path('.local/state/agentlean/installer-v1')
        if not self.state.exists():
            return {}
        if not self.state.is_dir() or stat.S_IMODE(self.state.stat().st_mode) & 0o077:
            raise Refusal('Installer state directory must be private (0700)')
        active = {}
        for folder in sorted(self.state.glob('txn-*')):
            p = self.path(str((folder/'manifest.json').relative_to(self.home)))
            if not p.is_file():
                continue
            if stat.S_IMODE(p.stat().st_mode) & 0o077 or stat.S_IMODE(folder.stat().st_mode) & 0o077:
                raise Refusal('Installer manifest or backup directory is not private')
            data = json.loads(p.read_text())
            if data.get('schema') != 1 or data.get('component') not in COMPONENTS:
                raise Refusal('Unrecognized manifest')
            if data['state'] in ('pending','installed','rollback-pending'):
                c = data['component']
                if c in active:
                    raise Refusal(f'Multiple active transactions for {c}')
                active[c] = (folder, data)
        return active

    @contextlib.contextmanager
    def lock(self):
        self.path('.local/state/agentlean/installer-v1')
        self.state.mkdir(parents=True, mode=0o700, exist_ok=True)
        if stat.S_IMODE(self.state.stat().st_mode) & 0o077:
            raise Refusal('Installer state directory must be private (0700)')
        lock = self.path('.local/state/agentlean/installer-v1/lock')
        fd = os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode) or os.fstat(fd).st_nlink != 1:
                raise Refusal('Invalid installer lock')
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield
        finally:
            os.close(fd)

    def pinned(self, rel, expected, clean=False):
        p = self.path(rel)
        if not p.is_dir() or not shutil.which('git'):
            raise Refusal(f'Prepare pinned upstream checkout first: {rel}')
        env = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null')
        # Do not use inherited GIT_DIR/GIT_WORK_TREE to inspect a different checkout.
        for key in list(env):
            if key.startswith('GIT_') and key not in ('GIT_OPTIONAL_LOCKS','GIT_CONFIG_NOSYSTEM','GIT_CONFIG_GLOBAL'):
                del env[key]
        def git(*args):
            result = subprocess.run(['git','-c','core.fsmonitor=false','-C',str(p),*args],
                                    env=env, capture_output=True, text=True, timeout=15, check=True)
            return result.stdout.strip()
        if Path(git('rev-parse','--show-toplevel')).resolve() != p or git('rev-parse','HEAD') != expected:
            raise Refusal(f'Wrong upstream checkout/revision: {rel}')
        # diff --no-ext-diff avoids executing user-configured diff helpers.
        if clean and (git('diff','--no-ext-diff','--no-textconv','--name-only','HEAD','--') or
                      git('ls-files','--others','--exclude-standard')):
            raise Refusal(f'Unexpected changes in pinned checkout: {rel}')
        if not clean:
            changed = set(git('diff','--no-ext-diff','--no-textconv','--name-only','HEAD','--').splitlines())
            untracked = set(git('ls-files','--others','--exclude-standard').splitlines())
            if changed | untracked != set(LJ_HASHES):
                raise Refusal('Long Jobs checkout has unexpected changed/untracked files')

    def executable(self, rel):
        p = self.path(rel)
        if not p.is_file() or not os.access(p, os.X_OK):
            raise Refusal(f'Required executable missing: {rel}')

    def require_binary(self, target, source):
        b, mode = self.read(target)
        if b != self.source(source) or mode is None or not mode & 0o100:
            raise Refusal(f'Expected recovered executable not available: {target}')

    def preflight(self, component, args):
        if component in ACK and component not in args.validated:
            raise Refusal(f'{component} requires explicit --validated {component} after manual checks')
        if component in ('quota-controller','quota-policy','long-jobs-launcher','hibernation'):
            if sys.version_info < (3,11):
                raise Refusal('Quota integrations require Python 3.11+')
            self.pinned('tools/QuotaGuard', QG, clean=True)
            self.executable('tools/QuotaGuard/.venv/bin/quotaguard')
        if component in ('quota-policy','long-jobs-launcher','hibernation'):
            self.require_binary('.local/bin/codex-quota-check', CONTROLLER)
        if component in ('long-jobs-launcher','hibernation'):
            if not shutil.which('bash'):
                raise Refusal('Bash is required')
            self.executable('.local/bin/codex')
            self.pinned('tools/codex-long-jobs-quota', LJ)
            for p, sha in LJ_HASHES.items():
                data, _ = self.read('tools/codex-long-jobs-quota/'+p)
                if digest(data) != sha:
                    raise Refusal(f'Patched source does not match recovered fingerprint: {p}')
            self.executable('tools/codex-long-jobs-quota/scripts/codex-long-jobs')
        if component == 'hibernation':
            self.require_binary('.local/bin/codex-long-jobs-quota', LAUNCHER)

    def changes(self, component, args):
        changes = []
        def create(rel, content, mode):
            before, oldmode = self.get(rel)
            if before is not None:
                if before == content and (oldmode & 0o100 if mode & 0o100 else True):
                    print(f'  Already present, left unmanaged: {rel}')
                    return
                raise Refusal(f'Existing different file; refusing overwrite: {rel}')
            changes.append(Change(rel,before,oldmode,content,mode,'file'))
        if component in ('quota-controller','long-jobs-launcher'):
            src = CONTROLLER if component == 'quota-controller' else LAUNCHER
            content=self.source(src)
            expected = ('81495773bca1f1e5f3b41a74534a886f363ab3c7be58eb4942328af0582e09d0' if component=='quota-controller' else '4aa07df8cede2f103737ebafdc0c1a66e714cc940d3c74ca565a4858010f8cca')
            if digest(content)!=expected:
                raise Refusal('Recovered executable fingerprint mismatch; review installer release')
            create('.local/bin/'+Path(src).name,content,0o755)
        if component == 'routing':
            for role, model in [('luna_worker',args.luna_model),('sol_advisor',args.sol_model)]:
                if not model or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}',model):
                    raise Refusal('Routing requires explicit supported --luna-model and --sol-model aliases')
                content = self.source(f'configurations/templates/agents/{role}.toml.example').decode()
                needle = '# model = "SELECT_A_SUPPORTED_MODEL"'
                if content.count(needle)!=1:
                    raise Refusal('Unexpected agent template; inspect repository version')
                content = content.replace(needle,'model = '+json.dumps(model))
                create(f'.codex/agents/{role}.toml', content.encode(),0o600)
        if component in POLICIES:
            rel = '.codex/AGENTS.md'
            before, mode = self.get(rel)
            old = before or b''
            # Refuse ambiguous marker ownership, rather than adopting an existing block.
            if marker(component) in old or marker(component,True) in old:
                raise Refusal(f'Existing unmanaged policy block: {component}')
            policy = self.source('configurations/templates/policies/'+POLICIES[component]).strip()
            if policy and policy in old:
                raise Refusal(f'Equivalent unmanaged policy already present: {component}; review manually')
            if component == 'quota-policy':
                policy = policy.replace(b'The public configuration package does not supply the custom controller yet. Do not enable this policy against a missing command or substitute upstream fail-open behavior.',
                    b'Use the validated host command $HOME/.local/bin/codex-quota-check and --estimate-five-hour N for stage forecasts. Inspect decision and task_forecast.admission, not merely exit status. Do not substitute upstream fail-open behavior.')
            if component == 'hibernation':
                policy += b'\n- Use the verified host launcher $HOME/.local/bin/codex-long-jobs-quota start NAME -- COMMAND [ARGS...] in the owning session; never fabricate CODEX_THREAD_ID.'
            block = b'\n\n'+marker(component)+b'\n'+policy+b'\n'+marker(component,True)+b'\n'
            changes.append(Change(rel,before,mode,old+block,mode if mode is not None else 0o600,'block'))
        return changes

    def plan(self, args):
        self.virtual = {}
        active = self.manifests()
        if any(d['state']!='installed' for _,d in active.values()):
            raise Refusal('Interrupted transaction exists; inspect status and roll back first')
        selected = set(args.components)
        if not selected:
            raise Refusal('Select at least one component')
        plans = []
        for c in COMPONENTS:  # topological order, independent of CLI order
            if c not in selected:
                continue
            if c in active:
                raise Refusal(f'{c} is already managed; inspect status or roll back first')
            for dep in DEPS.get(c,()):
                if dep not in selected and dep not in active:
                    raise Refusal(f'{c} requires selected or managed component {dep}')
            self.preflight(c,args)
            changes = self.changes(c,args)
            for change in changes:
                self.virtual[change.path]=(change.after,change.mode_after)
            plans.append((c,changes))
        return plans

    def write_manifest(self, folder, data):
        atomic(folder/'manifest.json',(json.dumps(data,indent=2)+'\n').encode(),0o600)

    def install(self, args, apply=False):
        with self.lock() if apply else contextlib.nullcontext():
            plans = self.plan(args)
            for c, changes in plans:
                print(f'{c}:')
                for ch in changes:
                    print(f'  {"Append policy" if ch.kind=="block" else "Create file"}: {ch.path}')
                if not changes:
                    print('  No changes; no ownership claimed.')
            if not apply:
                print('DRY RUN — nothing written. Repeat with --apply to install.')
                return
            for c, changes in plans:
                if not changes:
                    # Register an empty dependency record, never claim pre-existing files.
                    print(f'{c}: prerequisite files already present; recording selection only.')
                folder = self.state / ('txn-'+uuid.uuid4().hex)
                folder.mkdir(mode=0o700)
                data = {'schema':1,'component':c,'state':'pending','entries':[]}
                for i,ch in enumerate(changes):
                    if self.read(ch.path)!=(ch.before,ch.mode_before):
                        raise Refusal(f'Target changed during planning: {ch.path}')
                    if ch.before is not None:
                        atomic(folder/f'{i}.before',ch.before,0o600)
                    atomic(folder/f'{i}.after',ch.after,0o600)
                    data['entries'].append({'path':ch.path,'kind':ch.kind,'before':digest(ch.before),
                          'after':digest(ch.after),'mode_before':ch.mode_before,'mode_after':ch.mode_after})
                self.write_manifest(folder,data)
                # A pending journal is retained if a write fails or process is interrupted.
                for ch in changes:
                    if self.read(ch.path)!=(ch.before,ch.mode_before):
                        raise Refusal(f'Target changed before write: {ch.path}; inspect pending transaction')
                    atomic(self.path(ch.path),ch.after,ch.mode_after)
                data['state']='installed'
                self.write_manifest(folder,data)
                print(f'Installed {c}; private transaction {folder.name}')

    def snapshots(self, folder, i, entry):
        before = None
        if entry['before'] is not None:
            before,_ = self.read(str((folder/f'{i}.before').relative_to(self.home)))
        after,_ = self.read(str((folder/f'{i}.after').relative_to(self.home)))
        if digest(before)!=entry['before'] or digest(after)!=entry['after']:
            raise Refusal('Backup fingerprint mismatch; stop for manual recovery')
        return before,after

    def rollback(self, component, apply=False):
        with self.lock() if apply else contextlib.nullcontext():
            active = self.manifests()
            if component not in active:
                raise Refusal(f'No managed transaction for {component}')
            dependents = [c for c in active if component in DEPS.get(c,())]
            if dependents:
                raise Refusal('Roll back dependent components first: '+', '.join(dependents))
            folder,data = active[component]
            actions = []
            for i,e in enumerate(data['entries']):
                # Manifest contents are local/private, but still restrict allowed destinations.
                permitted = {'.codex/AGENTS.md','.codex/agents/luna_worker.toml','.codex/agents/sol_advisor.toml',
                             '.local/bin/codex-quota-check','.local/bin/codex-long-jobs-quota'}
                rel=e['path']
                if rel not in permitted:
                    raise Refusal('Unexpected rollback destination')
                before,after = self.snapshots(folder,i,e)
                current,mode = self.read(rel)
                if (current,mode)==(before,e['mode_before']):
                    continue  # not yet applied, or already reverted
                if (current,mode)==(after,e['mode_after']):
                    target, target_mode = before,e['mode_before']
                elif e['kind']=='block' and current is not None:
                    block=after[len(before or b''):]
                    if not after.startswith(before or b'') or current.count(block)!=1 or current.count(marker(component))!=1 or current.count(marker(component,True))!=1:
                        # A prior interrupted rollback may have removed this exact block.
                        if data['state']=='rollback-pending' and marker(component) not in current and marker(component,True) not in current:
                            continue
                        raise Refusal(f'Policy modified or ambiguous: {rel}; manual review required')
                    target=current.replace(block,b'',1)
                    target_mode=mode
                    if not target and before is None:
                        target,target_mode=None,None
                else:
                    raise Refusal(f'Modified managed file: {rel}; refusing to overwrite user changes')
                actions.append((rel,current,mode,target,target_mode))
            for rel,_,_,target,_ in actions:
                print(f'  {"Remove" if target is None else "Restore/remove managed block"}: {rel}')
            if not apply:
                print('DRY RUN — nothing written. Repeat with --apply to roll back.')
                return
            data['state']='rollback-pending'
            self.write_manifest(folder,data)
            for rel,current,mode,target,target_mode in actions:
                if self.read(rel)!=(current,mode):
                    raise Refusal(f'Target changed during rollback: {rel}')
                atomic(self.path(rel),target,target_mode)
            data['state']='rolled-back'
            self.write_manifest(folder,data)
            print(f'Rolled back {component}; private backups retained.')

    def status(self):
        active=self.manifests()
        for c,desc in COMPONENTS.items():
            if c not in active:
                print(f'{c}: not managed — {desc}')
                continue
            folder,data=active[c]
            checks=[]
            for i,e in enumerate(data['entries']):
                before,after=self.snapshots(folder,i,e)
                current,mode=self.read(e['path'])
                if e['kind']=='block' and current is not None:
                    block=after[len(before or b''):]
                    checks.append(current.count(block)==1 and current.count(marker(c))==1 and current.count(marker(c,True))==1)
                else:
                    checks.append((current,mode)==(after,e['mode_after']))
            detail='managed entries intact' if all(checks) else 'drift/incomplete; inspect before use'
            if not checks: detail='selection only; prerequisite files unmanaged'
            print(f'{c}: {data["state"]} ({detail})')


def parser():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('list',help='list components and prerequisites')
    sub.add_parser('status',help='inspect managed transactions (read-only)')
    for name in ('plan','install','interactive'):
        a=sub.add_parser(name)
        a.add_argument('--components',nargs='+',choices=COMPONENTS,default=[])
        a.add_argument('--validated',action='append',choices=sorted(ACK),default=[])
        a.add_argument('--luna-model')
        a.add_argument('--sol-model')
        if name!='plan': a.add_argument('--apply',action='store_true')
    a=sub.add_parser('rollback')
    a.add_argument('component',choices=COMPONENTS)
    a.add_argument('--apply',action='store_true')
    a.add_argument('--quiescent',action='store_true',help='confirm dependent sessions/jobs are safely stopped or finished')
    return p


def main():
    args=parser().parse_args()
    if sys.platform!='linux':
        raise Refusal('Initial installer supports Linux hosts only')
    if os.path.exists('/.flatpak-info'):
        raise Refusal('Run from a regular host terminal, not inside Flatpak')
    if os.getuid()==0:
        raise Refusal('Do not run the installer as root or with sudo')
    i=Installer()
    if args.command=='list':
        for c,d in COMPONENTS.items():
            print(c,'—',d,'; dependencies:',', '.join(DEPS.get(c,())) or 'none')
        print('Upstream tools: follow docs/README.md; not installed automatically.')
        return
    if os.getenv('CODEX_HOME') and Path(os.environ['CODEX_HOME']).expanduser().resolve()!=i.home/'.codex':
        raise Refusal('Nondefault CODEX_HOME; use reviewed manual instructions')
    if args.command=='status':
        i.status(); return
    if args.command=='rollback':
        if args.apply and not args.quiescent:
            raise Refusal('Stop affected sessions/jobs safely, then acknowledge --quiescent before rollback')
        i.rollback(args.component,args.apply); return
    if args.command=='interactive':
        if not sys.stdin.isatty():
            raise Refusal('Interactive selection requires a terminal')
        for n,(c,d) in enumerate(COMPONENTS.items(),1): print(f'{n}. {c}: {d}')
        try:
            values=[int(x.strip()) for x in input('Select numbers separated by commas (no defaults): ').split(',')]
            if any(v<1 or v>len(COMPONENTS) for v in values): raise ValueError()
            args.components=[list(COMPONENTS)[v-1] for v in values]
        except ValueError:
            raise Refusal('Invalid selection')
        for c in args.components:
            if c in ACK and c not in args.validated:
                if input(f'Have you manually validated all prerequisites for {c}? Type yes: ')=='yes':
                    args.validated.append(c)
        if 'routing' in args.components:
            args.luna_model=args.luna_model or input('Supported Luna model alias: ').strip()
            args.sol_model=args.sol_model or input('Supported Sol model alias: ').strip()
        i.install(args,False)
        if getattr(args,'apply',False) and input('Apply displayed plan? Type yes: ')=='yes':
            i.install(args,True)
        return
    i.install(args, args.command=='install' and args.apply)

if __name__=='__main__':
    try:
        main()
    except (Refusal,OSError,ValueError,KeyError,subprocess.SubprocessError,EOFError) as exc:
        print(f'AgentLean: {exc}',file=sys.stderr)
        sys.exit(1)
