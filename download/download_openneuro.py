"""Download the OpenNeuro data used by the reanalysis, at the exact versions, and verify every file.

Datasets (CC0, OpenNeuro):
  ds006036  version 1.1.0  photic stimulation EEG (88 .set/.fdt recordings, events, channels), about 1.09 GB
  ds004504  version 1.0.9  resting-state EEG with eyes closed (88 .set recordings, channels), about 2.83 GB
  ds006036_derivatives     preprocessed files distributed with ds006036 1.1.0 (derivatives/eeglab), about 1.07 GB;
                           needed only for step 3 of reanalysis/correr_todo.sh, which also reads the raw ds006036

The file list of each version comes from openneuro_listings/, saved from the OpenNeuro API on 10-12-2026, or from
the API itself with --live-listing. Large files are stored with git-annex and their OpenNeuro id carries their
SHA-256; small files live in git and their id is the git blob hash. Every file is checked against that id after
download and again with --verify, so the content is checked even when OpenNeuro serves a file from an older path.

Usage, from the repository root:
    python download/download_openneuro.py ds006036
    python download/download_openneuro.py ds004504
    python download/download_openneuro.py ds006036_derivatives
    python download/download_openneuro.py ds006036 --light        # small files only (events, channels, participants)
    python download/download_openneuro.py ds006036 --subjects sub-001 sub-002
    python download/download_openneuro.py ds006036 --verify       # check local files, download nothing
Files go to data/openneuro/<dataset>/ (or --dest). Files already present and identical are skipped.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTINGS = os.path.join(ROOT, 'openneuro_listings')
GRAPHQL = 'https://openneuro.org/crn/graphql'
HEADERS = {'User-Agent': 'openneuro-download-script/1.0'}

DATASETS = {
    'ds006036': dict(ds='ds006036', tag='1.1.0', folder='ds006036', prefix='sub-', top_level=True,
                     suffixes=('_eeg.set', '_eeg.fdt', '_events.tsv', '_eeg.json', '_channels.tsv')),
    'ds004504': dict(ds='ds004504', tag='1.0.9', folder='ds004504', prefix='sub-', top_level=True,
                     suffixes=('_eeg.set', '_eeg.json', '_channels.tsv')),
    'ds006036_derivatives': dict(ds='ds006036', tag='1.1.0', folder='ds006036', prefix='derivatives/',
                                 top_level=False, suffixes=('_eeg.set', '_eeg.fdt')),
}
TOP_LEVEL_FILES = ('README', 'CHANGES', 'dataset_description.json', 'participants.tsv', 'participants.json',
                   'task-photomark_events.json')
LARGE = ('_eeg.set', '_eeg.fdt')


def listing(ds, tag, live):
    path = os.path.join(LISTINGS, f'{ds}_{tag}.json')
    if os.path.exists(path) and not live:
        return json.load(open(path))
    q = ('query($ds: ID!, $tag: String!){ snapshot(datasetId: $ds, tag: $tag){ '
         'files(recursive: true){ id filename size directory urls } } }')
    r = requests.post(GRAPHQL, json={'query': q, 'variables': {'ds': ds, 'tag': tag}}, headers=HEADERS, timeout=180)
    r.raise_for_status()
    return [f for f in r.json()['data']['snapshot']['files'] if not f['directory']]


def fingerprints(path):
    """Size, SHA-256 and git blob hash (SHA-1 of 'blob <size>\\0<content>') of a local file."""
    s256, size = hashlib.sha256(), os.path.getsize(path)
    s1 = hashlib.sha1(b'blob %d\x00' % size)
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(1 << 20), b''):
            s256.update(block)
            s1.update(block)
    return size, s256.hexdigest(), s1.hexdigest()


def identical(path, entry):
    size, s256, s1 = fingerprints(path)
    m = re.match(r'SHA256E?-s(\d+)--([0-9a-f]{64})', entry['id'])
    if m:
        return size == int(m.group(1)) == entry['size'] and s256 == m.group(2)
    return size == entry['size'] and s1 == entry['id']


def fetch(entry, path, attempts=3):
    part = path + '.part'
    for k in range(1, attempts + 1):
        try:
            with requests.get(entry['urls'][0], stream=True, headers=HEADERS, timeout=(30, 300)) as r:
                r.raise_for_status()
                with open(part, 'wb') as fh:
                    for block in r.iter_content(1 << 20):
                        fh.write(block)
            break
        except requests.RequestException as e:
            if k == attempts:
                return f'FAILED ({e.__class__.__name__})'
            time.sleep(10 * k)
    if not identical(part, entry):
        return f'DIFFERENT (kept as {os.path.basename(part)})'
    os.replace(part, path)
    return 'DOWNLOADED'


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('dataset', choices=sorted(DATASETS))
    ap.add_argument('--dest', default=os.path.join(ROOT, 'data', 'openneuro'))
    ap.add_argument('--subjects', nargs='+', help='only these participants, e.g. sub-001 sub-002')
    ap.add_argument('--light', action='store_true', help='skip the .set and .fdt recordings')
    ap.add_argument('--verify', action='store_true', help='check local files and download nothing')
    ap.add_argument('--live-listing', action='store_true', help='read the file list from the OpenNeuro API')
    a = ap.parse_args()

    c = DATASETS[a.dataset]
    files = listing(c['ds'], c['tag'], a.live_listing)
    chosen = [f for f in files if f['filename'].startswith(c['prefix']) and f['filename'].endswith(c['suffixes'])]
    if a.subjects:
        chosen = [f for f in chosen if any(f'{s}/' in f['filename'] for s in a.subjects)]
    if c['top_level']:
        chosen += [f for f in files if '/' not in f['filename'] and f['filename'] in TOP_LEVEL_FILES]
    if a.light:
        chosen = [f for f in chosen if not f['filename'].endswith(LARGE)]
    folder = os.path.join(a.dest, c['folder'])
    print(f"{a.dataset}: version {c['tag']}, {len(chosen)} files, {sum(f['size'] for f in chosen) / 1e6:,.1f} MB "
          f"-> {folder}", flush=True)

    count, problems = {}, []
    for f in sorted(chosen, key=lambda x: x['filename']):
        path = os.path.join(folder, f['filename'])
        if os.path.exists(path):
            status = 'IDENTICAL' if identical(path, f) else 'DIFFERENT'
        elif a.verify:
            status = 'MISSING'
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            status = fetch(f, path)
        key = status.split(' ')[0]
        count[key] = count.get(key, 0) + 1
        if key not in ('IDENTICAL', 'DOWNLOADED'):
            problems.append(f"  {status}: {f['filename']}")
    print(f'{a.dataset}: ' + ', '.join(f'{k} {v}' for k, v in sorted(count.items())))
    print('\n'.join(problems))
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
