#!/usr/bin/env python3
"""Mine landed work without confusing rewritten history with a squash tail.

Reads a pinned Git revision and writes aggregate weeks plus per-commit audit data.
A capped squash requires a separately reviewed JSON receipt whose listed_ids,
subject and source_ids identify its original source population. Preserved branches
must not be subtracted from rewritten main history to infer that population.
Private receipt files are explicit inputs and are never embedded in this tool.
"""
from __future__ import annotations
import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo('America/Indiana/Indianapolis')
BOOKKEEPING = ('sentinel:', 'sentinel-2:', 'tombstone:', 'chore(worktree):', 'quiesce:', 'merge-train ')
START = re.compile(r'^(?:sentinel:\s*(agent-[\w-]+)\s+startup|(agent-[\w-]+):\s*startup sentinel)', re.I)
LEGACY_TOMBSTONE = re.compile(r'^agent-[\w-]+: tombstone')


def git(repo, *args, data=None):
    return subprocess.run(['git', '-C', str(repo), *args], input=data,
                          stdout=subprocess.PIPE, check=True).stdout


def date(ts):
    return dt.datetime.fromtimestamp(int(ts), TZ).date()


def log(repo, *refs):
    raw = git(repo, 'log', '--format=%H%x00%ct%x00%at%x00%T%x00%P%x00%s%x00%b%x1e', *refs)
    records = []
    for part in raw.decode(errors='replace').split('\x1e'):
        if not part.strip(): continue
        sha, ct, at, tree, parents, subject, body = part.strip('\n').split('\x00', 6)
        records.append(dict(sha=sha, ct=int(ct), at=int(at), tree=tree,
                            parents=parents.split(), subject=subject, body=body))
    return records


def objects(repo, ids):
    ids = sorted(set(ids))
    if not ids: return {}
    raw = git(repo, 'cat-file', '--batch', data=('\n'.join(ids)+'\n').encode())
    result = {}; pos = 0
    while pos < len(raw):
        end = raw.index(b'\n', pos); header = raw[pos:end].decode().split(); pos = end+1
        if header[-1] == 'missing': result[header[0]] = None; continue
        size = int(header[2]); result[header[0]] = raw[pos:pos+size].decode(errors='replace'); pos += size+1
    return result


def csv_write(path, rows, fields):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n"); w.writeheader(); w.writerows(rows)


def recover_capped_manifest(listed, subject, receipts):
    """Replay a reviewed capped receipt; reject unrelated or ambiguous history."""
    matches = [r for r in receipts if r['listed_ids'] == listed and r['subject'] == subject]
    if len(matches) != 1:
        return list(listed), False
    full = matches[0]['source_ids']
    if len(listed) != 10 or full[:10] != listed or len(set(full)) != len(full):
        raise ValueError('Invalid capped-squash receipt')
    return full, True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--ref', required=True, help='Pinned commit or ref to resolve once')
    ap.add_argument('--capped-receipts', type=Path, required=True, help='Reviewed JSON source-ID receipts; use [] when there are no capped squashes')
    ap.add_argument('--out', type=Path, default=Path('data/engineering'))
    args = ap.parse_args(); args.out.mkdir(parents=True, exist_ok=True)
    head = git(args.repo, 'rev-parse', args.ref).decode().strip()
    if git(args.repo, 'rev-parse', '--is-shallow-repository').strip() != b'false':
        raise SystemExit('Full history required.')
    commits = log(args.repo, head); by_sha = {c['sha']: c for c in commits}
    inception = min(date(c['ct']) for c in commits)
    cutoff = max(date(c['ct']) for c in commits)
    def week(d): return (d-inception).days//7+1
    weekly = {}
    for n in range(1, week(cutoff)+1):
        start = inception+dt.timedelta(days=7*(n-1)); end = start+dt.timedelta(days=6)
        weekly[n] = dict(project_week=n, start=start.isoformat(), end=end.isoformat(),
                         complete=int(end < cutoff),
                         work_commits=0, squash_landings=0, missing_source_objects=0,
                         unresolved_squashes=0, epics_first_closed=0, retained_agent_starts=0,
                         registry_only_starts=0, system_model_files=0, model_modules=0, multi_model_consumers=0, static_verifier_files=0, dynamic_verifier_files=0, declared_models=0, lint_scripts=0, snapshot='')
    refs = git(args.repo, 'for-each-ref', '--format=%(refname) %(objectname)', 'refs/preserved').decode()
    (args.out/'preserved_refs.txt').write_text(refs)
    work = {}; squashes = []; audit = Counter(); all_source_ids = set()
    # First main integration wins. A source commit and its squash are never both counted.
    for c in sorted(commits, key=lambda x: (x['ct'], x['sha'])):
        if len(c['parents']) > 1: audit['merge_commits_excluded'] += 1; continue
        if c['subject'].startswith('merge-train squash:'):
            m = re.search(r'^Contains commits:([^\n]*)', c['body'], re.M)
            ids = re.findall(r'\b[0-9a-f]{40}\b', m.group(1)) if m else []
            original_count = len(ids); recovered = []; cap_resolved = len(ids) < 10
            # The production writer truncates the list at 10; recover only if the
            # original reviewed receipt begins with that exact list.
            if len(ids) == 10:
                # Repository history was rewritten after the original study. A
                # preserved branch minus new main can therefore contain thousands
                # of old commits. Reuse a pinned, reviewed receipt only when its
                # complete manifest prefix and subject agree; never guess a tail.
                receipt_path = args.capped_receipts
                receipts = json.loads(receipt_path.read_text())
                full_ids, cap_resolved = recover_capped_manifest(ids, c['subject'], receipts)
                if cap_resolved:
                    recovered = full_ids[10:]; ids = full_ids
                audit['capped_manifests_checked'] += 1
                if not cap_resolved:
                    raise ValueError(f'Capped squash lacks an unambiguous reviewed receipt: {c["sha"]}')
            squashes.append(dict(landing_sha=c['sha'], date=date(c['ct']).isoformat(),
                                 listed=original_count, recovered=len(recovered), source_count=len(ids), cap_resolved=int(cap_resolved)))
            weekly[week(date(c['ct']))]['squash_landings'] += 1
            if not ids:
                weekly[week(date(c['ct']))]['unresolved_squashes'] += 1
            for sha in ids:
                all_source_ids.add(sha)
                work.setdefault(sha, dict(source_sha=sha, landing_sha=c['sha'],
                    landing_date=date(c['ct']).isoformat(), source='squash_manifest'))
        elif not c['subject'].startswith(BOOKKEEPING) and not START.match(c['subject']) and not LEGACY_TOMBSTONE.match(c['subject']):
            if c['parents'] and by_sha.get(c['parents'][0], {}).get('tree') == c['tree']:
                audit['empty_commits_excluded'] += 1; continue
            work.setdefault(c['sha'], dict(source_sha=c['sha'], landing_sha=c['sha'],
                           landing_date=date(c['ct']).isoformat(), source='direct'))
        else: audit['bookkeeping_commits_excluded'] += 1
    source_objects = objects(args.repo, all_source_ids)
    # Source manifests can include empty work commits too: apply the same
    # nonempty rule to direct and squashed work, using commit-tree equality.
    source_meta={}
    for sha,raw in source_objects.items():
        if raw is None: continue
        header=raw.split('\n\n',1)[0].splitlines()
        tree=next(line[5:] for line in header if line.startswith('tree '))
        parents=[line[7:] for line in header if line.startswith('parent ')]
        source_meta[sha]=(tree,parents)
    parent_objects=objects(args.repo,[parents[0] for tree,parents in source_meta.values() if parents])
    excluded=[]
    for sha,(tree,parents) in source_meta.items():
        reason=None
        if len(parents)>1: reason='source_merge'
        elif parents and parent_objects.get(parents[0]):
            parent_tree=parent_objects[parents[0]].splitlines()[0].removeprefix('tree ')
            if tree==parent_tree: reason='source_empty'
        if reason and sha in work:
            row=work.pop(sha); audit[reason+'_excluded']+=1
            excluded.append(dict(source_sha=sha,landing_sha=row['landing_sha'],reason=reason))
    csv_write(args.out/'excluded_sources.csv',excluded,['source_sha','landing_sha','reason'])
    for sha, row in work.items():
        row['object_available'] = int(row['source']=='direct' or source_objects.get(sha) is not None)
        row['project_week'] = week(dt.date.fromisoformat(row['landing_date']))
        weekly[row['project_week']]['work_commits'] += 1
        if not row['object_available']: weekly[row['project_week']]['missing_source_objects'] += 1
    csv_write(args.out/'work_commits.csv', work.values(),
              ['source_sha','landing_sha','landing_date','source','object_available','project_week'])
    csv_write(args.out/'squash_audit.csv', squashes,
              ['landing_sha','date','listed','recovered','source_count','cap_resolved'])
    print('Work commits extracted', len(work), flush=True)

    work_fields = ['project_week','start','end','complete','work_commits','squash_landings','missing_source_objects','unresolved_squashes']
    csv_write(args.out/'weekly-work-only.csv', [{k:r[k] for k in work_fields} for r in weekly.values()], work_fields)
    (args.out/'work-only-audit.json').write_text(json.dumps(dict(ref=head,timezone=str(TZ),receipt_sha256=hashlib.sha256(args.capped_receipts.read_bytes()).hexdigest(),miner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),work_commits=len(work),audit=dict(audit),squashes=len(squashes)),indent=2)+'\n')

if __name__=='__main__':main()
