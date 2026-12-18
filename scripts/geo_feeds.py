"""Bounded RSS, RDF and Atom reader. The public registry alone chooses feed origins."""
import csv
import hashlib
import html
import ipaddress
import re
import socket
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from functools import lru_cache
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit, urlunsplit, unquote_plus
from urllib.request import build_opener, Request, HTTPRedirectHandler
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
UTC = timezone.utc
LIMIT = 4_000_000
LOCKS = defaultdict(threading.Lock)


def read_csv(path):
    with (ROOT / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def timestamp(value):
    value = re.sub(r"\b(Ene|Abr|Ago|Dic)\b", lambda m: {"Ene":"Jan", "Abr":"Apr", "Ago":"Aug", "Dic":"Dec"}[m[0]], value)
    try:
        try:
            d = datetime.fromisoformat(value.replace('Z', '+00:00'))
        except ValueError:
            d = parsedate_to_datetime(value)
        if d.tzinfo:
            return int(d.timestamp())
    except (ValueError, TypeError, OverflowError):
        pass
    return 0


def iso(t):
    return datetime.fromtimestamp(t, UTC).isoformat().replace('+00:00', 'Z')


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:20]


@lru_cache(maxsize=512)
def public_host(host):
    try:
        addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        return bool(addresses) and all(ipaddress.ip_address(a[4][0]).is_global for a in addresses)
    except (OSError, UnicodeError, ValueError):
        return False


def canonical(url, host=''):
    try:
        p = urlsplit(url)
        if (p.scheme not in ('http', 'https') or p.username is not None or not p.hostname
                or p.port not in (None, 80, 443) or re.search(r'[\s\\\x00-\x1f]', url)
                or len(url) > 2048 or (host and p.hostname != host)
                or not public_host(p.hostname)):
            return ''
        query = '&'.join(pair for pair in p.query.split('&') if not re.fullmatch(
            r'utm_(source|medium|campaign|content|term|id)|fbclid|gclid|mc_cid|mc_eid',
            unquote_plus(pair.split('=')[0]), re.I))
        return urlunsplit(p._replace(query=query))
    except (ValueError, UnicodeError):
        return ''


class Redirect(HTTPRedirectHandler):
    max_redirections = 4

    def redirect_request(self, req, fp, code, msg, headers, url):
        if not canonical(url):
            raise ValueError('redirect')
        return super().redirect_request(req, fp, code, msg, headers, url)


def download(url, previous):
    if not canonical(url):
        raise ValueError('URL/DNS')
    headers = {'User-Agent': 'GeoNews/1.0 (+https://sverz1.github.io/zerodaynews/geo/)'}
    for key, name in [('etag', 'If-None-Match'), ('modified', 'If-Modified-Since')]:
        if previous.get(key):
            headers[name] = previous[key]
    with LOCKS[urlsplit(url).hostname]:
        for attempt in range(2):
            try:
                with build_opener(Redirect()).open(Request(url, headers=headers), timeout=12) as res:
                    body = res.read(LIMIT+1)
                    if len(body) > LIMIT:
                        raise ValueError('size')
                    return body, dict(etag=res.headers.get('ETag'), modified=res.headers.get('Last-Modified'))
            except HTTPError as e:
                if e.code == 304 and previous:
                    return None, {}
                if e.code < 500 or attempt:
                    raise
            except (TimeoutError, URLError):
                if attempt:
                    raise
            time.sleep(1.5)


def clean(text):
    text = html.unescape(text or '')[:12000]
    text = re.sub(r'<(script|style)\b.*?</\1>', '', text, flags=re.I | re.S)
    return ' '.join(re.sub('<[^>]*>', ' ', text).split())


def parse(body, row, now):
    if len(body) > LIMIT or b'\x00' in body or re.search(br'<!ENTITY\b|<!DOCTYPE\b', body, re.I):
        raise ValueError('unsafe XML / HTML')
    root = ET.fromstring(body.strip())
    for el in root.iter():
        el.tag = el.tag.rsplit('}', 1)[-1].lower()
    if root.tag not in ('rss', 'rdf', 'feed'):
        raise ValueError('format')
    channel = root.find('channel')
    if channel is None:
        channel = root
    result = []
    for el in list(root.iter('entry' if root.tag == 'feed' else 'item'))[:350]:
        def get(*names):
            return next((clean(''.join(n.itertext())) for name in names for n in el.findall(name)
                         if ''.join(n.itertext()).strip()), '')
        title = get('title')
        url = next((x.get('href') or (x.text or '').strip() for x in el.findall('link')
                    if x.get('rel', 'alternate') == 'alternate' and (x.get('href') or x.text)), '')
        if not url or url.startswith('#'):
            continue
        url = canonical(urljoin(row['feed_url'], url), row.get('host', ''))
        date = timestamp(get('published', 'pubdate', 'date', 'updated'))
        if (not title or len(title) > 360 or not url or url == row['feed_url']
                or urlsplit(url).path in ('', '/') and not urlsplit(url).query
                or not 0 < date <= now+300):
            continue
        summary = get('summary', 'description')
        by = get('creator', 'author', 'source')[:90]
        aid = digest(get('guid', 'id') or url)
        result.append(dict(guid=aid, title=title, url=url, added=date, author=by,
                           description=summary[:420], tags=','.join(clean(x.text) for x in el.findall('category'))[:160]))
    info = dict(format=root.tag, valid=len(result), latest=iso(max(i['added'] for i in result)) if result else '',
                channel=clean(channel.findtext('title'))[:85])
    return sorted(result, key=lambda a: -a['added']), info


def check(row, previous, now, fetch=download):
    info = dict(checked=iso(now), status='error')
    try:
        body, validators = fetch(row['feed_url'], previous)
        if body is None:
            articles, meta = [], previous
        else:
            articles, meta = parse(body, row, now)
        info.update({k: meta[k] for k in ('latest', 'valid', 'channel', 'format')})
        if info['valid'] < 2:
            raise ValueError('incomplete')
        if timestamp(info['latest']) < now - int(row.get('max_days', 3))*86400:
            raise ValueError('stale')
        info.update(status='ok' if body is not None else 'unchanged', **validators)
        return articles, info
    except Exception as error:
        info['status'] = (str(error) if type(error) is ValueError else
                          'HTTP '+str(error.code) if isinstance(error, HTTPError) else type(error).__name__)
        return [], info


def audit():
    now = int(time.time())
    rows = read_csv('geo/sources.csv') + read_csv('docs/catalogs.csv')
    unique = {r['feed_url']: r for r in reversed(rows)}
    with ThreadPoolExecutor(8) as pool:
        results = dict(zip(unique, pool.map(lambda r: check(r, {}, now), unique.values())))
    fields = ['id','catalog','feed_url','checked','status','format','valid','latest','channel','alto_adige']
    with (ROOT / 'docs/feed-audit.csv').open('w', encoding='utf-8') as f:
        out = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
        out.writeheader()
        for row in rows:
            articles, info = results[row['feed_url']]
            hits = sum(bool(re.search(r'Bolzano|Alto Adige|Merano|Südtirol', a['title']+' '+a['description'], re.I))
                       for a in articles) if row.get('region_hint') == 'Trentino-Alto Adige' else ''
            out.writerow({**row, **info, 'alto_adige': hits})
            print(row.get('id',row.get('catalog')), info['status'], info.get('valid'), info.get('channel'))


if __name__ == '__main__':
    audit()
