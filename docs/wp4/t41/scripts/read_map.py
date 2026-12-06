#!/usr/bin/env python3
"""Read and validate the T4.1 research map. Never invokes Bernese or parses GNSS data."""
import argparse
import csv
import json
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[1]


def load_package(root=DEFAULT_ROOT):
    root = Path(root)
    def read(name):
        with (root / 'data' / name).open(encoding='utf-8') as stream:
            return json.load(stream)
    return {'files': read('file_catalogue.json')['files'],
            'workflow': read('workflow_map.json'),
            'decisions': read('decisions.json'),
            'sources': read('sources.json')['sources']}


def validate_package(root=DEFAULT_ROOT):
    """Check document consistency, not scientific validity or live-file availability."""
    root = Path(root)
    package = load_package(root)
    files = package['files']
    workflow = package['workflow']
    steps = workflow['steps']
    issues = []
    file_ids = [f['file_type_id'] for f in files]
    step_ids = [s['step_id'] for s in steps]
    source_ids = [s['source_id'] for s in package['sources']]
    contexts = {s['step_id'] for s in workflow['external_contexts']}
    for label, ids in [('file', file_ids), ('step', step_ids), ('source', source_ids)]:
        if len(ids) != len(set(ids)):
            issues.append(f'Duplicate {label} IDs')
    if contexts & set(step_ids):
        issues.append('Context IDs overlap mapped stage IDs')
    for record in files + steps:
        label = record.get('file_type_id', record.get('step_id'))
        if record['source_id'] not in source_ids:
            issues.append(f'{label}: unknown source')
        pages = record['source_printed_pages']
        if not pages or not all(isinstance(p, int) and p > 0 for p in pages):
            issues.append(f'{label}: invalid source page list')
        if record['source_id'] == 'S2' and record['source_pdf_pages'] != [p + 4 for p in pages]:
            issues.append(f'{label}: incorrect tutorial PDF page offset')
    for file in files:
        for field in ['consumed_by', 'produced_by']:
            for stage in file[field]:
                if stage not in set(step_ids) | contexts:
                    issues.append(f"{file['file_type_id']}: unknown {field} stage {stage}")
    for step in steps:
        for kind in ['inputs', 'outputs']:
            for file_id in step[kind]:
                if file_id not in file_ids:
                    issues.append(f"{step['step_id']}: unknown {kind} ID {file_id}")
        for parent in step['depends_on']:
            if parent not in step_ids:
                issues.append(f"{step['step_id']}: unknown dependency {parent}")
    graph = {s['step_id']: s['depends_on'] for s in steps}
    visiting, visited = set(), set()
    def visit(node):
        if node in visiting:
            raise ValueError(f'Cyclic research dependencies at {node}')
        if node in visited or node not in graph:
            return
        visiting.add(node)
        for dependency in graph[node]:
            visit(dependency)
        visiting.remove(node)
        visited.add(node)
    try:
        for node in graph:
            visit(node)
    except ValueError as exc:
        issues.append(str(exc))
    # CSV mirrors JSON: arrays/objects are JSON strings within each CSV cell.
    for filename, rows in [('file_catalogue.csv', files), ('workflow_steps.csv', steps)]:
        with (root / 'data' / filename).open(encoding='utf-8-sig', newline='') as stream:
            actual = list(csv.DictReader(stream))
        expected = [{k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)
                     for k, v in record.items()} for record in rows]
        if actual != expected:
            issues.append(f'{filename}: CSV differs from canonical JSON')
    # The demonstration must never present fictitious files as checked real inputs.
    with (root / 'examples' / 'handoff_example.json').open(encoding='utf-8') as stream:
        example = json.load(stream)
    for record in example['inventory']:
        if record['file_type_id'] not in file_ids:
            issues.append('Example references unknown file type')
        if record['acquisition_status'] != 'not_checked' or record['check_status'] != 'not_checked':
            issues.append('Illustrative inventory must remain not_checked')
    if example['validation']['can_generate_configuration']:
        issues.append('Illustrative data must not be declared ready for generation')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=DEFAULT_ROOT)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('validate', help='Check catalogue/step references and CSV consistency only')
    sub.add_parser('summary')
    sub.add_parser('list-files')
    sub.add_parser('list-steps')
    item = sub.add_parser('file'); item.add_argument('id')
    item = sub.add_parser('step'); item.add_argument('id')
    args = parser.parse_args()
    if args.command == 'validate':
        issues = validate_package(args.root)
        for issue in issues:
            print('ERROR:', issue)
        if issues:
            return 1
        print('PASS: research-map structure, IDs, DAG, source-page links and CSV mirrors are consistent.')
        print('NOT checked: GNSS content, actual input files, Bernese configuration, team approval or execution.')
        return 0
    package = load_package(args.root)
    if args.command == 'summary':
        print(json.dumps({'file_types': len(package['files']),
                          'stages': len(package['workflow']['steps']),
                          'workflow_id': package['workflow']['workflow_id'],
                          'team_approved': package['workflow']['team_approved'],
                          'runtime_verified': package['workflow']['runtime_verified']}, indent=2))
    elif args.command == 'list-files':
        for record in package['files']:
            print(record['file_type_id'], '-', record['name_en'])
    elif args.command == 'list-steps':
        for record in package['workflow']['steps']:
            print(record['step_id'], '-', record['title_zh'], '-', ', '.join(record['programs']))
    else:
        records, key = ((package['files'], 'file_type_id') if args.command == 'file'
                        else (package['workflow']['steps'], 'step_id'))
        record = next((r for r in records if r[key] == args.id), None)
        if record is None:
            parser.error(f'Unknown ID: {args.id}')
        print(json.dumps(record, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
