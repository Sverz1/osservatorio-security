"""Generate GeoNews, with one atomic reader snapshot and a small polling index."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import tempfile
import time

from geo_events import REGIONS, classify, cluster
from geo_feeds import ROOT, check, iso, read_csv, timestamp


def atomic(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', encoding='utf8', dir=path.parent, delete=False) as f:
        try:
            json.dump(value, f, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
            f.write('\n')
            f.close()
            os.chmod(f.name, 0o644)
            os.replace(f.name, path)
        finally:
            Path(f.name).unlink(missing_ok=True)


def collect(row, prev, old, now, reader):
    key = row['id']
    batch, meta = reader(row, prev if old else {}, now)
    state = {**prev, **meta}
    if meta['status'] in ('ok', 'unchanged'):
        articles = []
        for raw in batch:
            if raw['added'] < now - 30*86400:
                continue
            a = classify(raw, row)
            if row['publisher_country'] == 'BR' and a['agency'] not in ('', 'agencia brasil'):
                continue
            articles.append(a)
        if articles or (old and meta['status'] == 'unchanged'):
            state['success'] = iso(now)
            if articles:
                state['updated'] = iso(now)
            urls = {a['url'] for a in articles}
            batch = articles + [a for a in old if a['url'] not in urls and a['added'] >= now-30*86400]
            return key, batch[:75], state
        state['status'] = 'empty'
    return key, old, state


def build(rows, previous, now, reader=check):
    sources = {}
    for row in rows:
        key = row['id']
        if row['policy'] not in ('headline', 'extract') or not row['terms'] or not row['review']:
            continue
        if key in sources or int(row['hours']) < 6:
            raise ValueError(key)
        sources[key] = row

    saved = defaultdict(list)
    policy_changed = False
    for event in previous.get('items', []):
        for a in event['articles']:
            row = sources.get(a['feed'])
            if not row:
                policy_changed = True
                continue
            # A restriction also applies to retained items and HTTP 304s.
            if row['policy'] == 'headline' and a['summary']:
                policy_changed = True
                a = dict(a, summary='')
            saved[a['feed']].append(a)

    def refresh(key):
        row = sources[key]
        old = saved[key]
        prev = previous.get('checks', {}).get(key, {})
        if old and timestamp(prev.get('checked','')) > now-int(row['hours'])*3600+300:
            return key, old, prev
        return collect(row, prev, old, now, reader)

    checks, articles, successful = {}, [], False
    with ThreadPoolExecutor(6) as pool:
        for key, batch, state in pool.map(refresh, sources):
            checks[key] = state
            successful |= bool(batch and state.get('success') == iso(now))
            articles.extend(batch)
            print(key, state['status'], len(batch), flush=True)
    skipped = articles and not successful and all(v.get('checked') != iso(now) for v in checks.values())
    if skipped and not policy_changed:
        return previous
    if not articles or not successful and not (skipped and policy_changed):
        raise ValueError('Nessuna fonte aggiornata. Snapshot precedente conservato.')
    items = cluster(articles, previous.get('items', []))
    used = {a['feed'] for i in items for a in i['articles']}
    info = {}
    for key in sorted(used):
        row = sources[key]
        info[key] = {k: row[k] for k in ('publisher','terms','review','type','max_days')}
        info[key]["regional"] = bool(row["region_hint"])
        if (ROOT / f'assets/sources/geo-{key}.png').is_file():
            info[key]['icon'] = f'geo-{key}.png'
    return dict(generatedAt=iso(now), newest=max(i['added'] for i in items), checks=checks,
                regions=list(REGIONS), outlets=info, items=items)


def publish(path, data):
    if not data['items']:
        raise ValueError('Snapshot vuoto')
    summary = dict(generatedAt=data['generatedAt'], count=len(data['items']), newest=data['newest'])
    for name in ['regions','event_countries']:
        summary[name] = dict(sorted(Counter(c for e in data['items'] for c in e[name]).items()))
    summary['publisher_country'] = dict(sorted(Counter(
        c for e in data['items'] for c in {a['publisher_country'] for a in e['articles']}).items()))
    atomic(path / 'news.json', data)
    atomic(path / 'index.json', summary)
    print(summary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=ROOT / 'geo')
    args = parser.parse_args()
    file = args.out / 'news.json'
    old = json.loads(file.read_text()) if file.exists() else {}
    output = build(read_csv('geo/sources.csv'), old, int(time.time()))
    publish(args.out, output)
