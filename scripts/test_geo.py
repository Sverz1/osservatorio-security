"""Offline GeoNews contract and continuity tests."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from build_geo import build, publish
from geo_events import classify, cluster
from geo_feeds import canonical, check, iso, parse, timestamp

NOW = timestamp("2026-12-18T16:00:00Z")
SOURCE = dict(id='ansa', publisher='ANSA', group='ANSA', publisher_country='IT',
              feed_url='https://news.example.org/feed', region_hint='', language='it',
              type='agency', policy='extract', hours='6', host='news.example.org',
              terms='https://news.example.org/terms', review='test', max_days='3')


def story(title, key='a', source=SOURCE, by='', added=NOW):
    return classify(dict(title=title, guid=key, url='https://news.example.org/'+key,
                         added=added, author=by, description='', tags=''), source)


def rss(date='Fri, 18 Dec 2026 14:01:00 +0100'):
    items = ''.join(f'<item><title>News {i}</title><guid>n{i}</guid>'
                    f'<link>https://news.example.org/{i}?id={i}&amp;utm_source=rss</link>'
                    f'<description>&lt;b&gt;Text&lt;/b&gt;&lt;script&gt;bad&lt;/script&gt;</description>'
                    f'<pubDate>{date}</pubDate></item>' for i in range(2))
    return f'<rss><channel>{items}</channel></rss>'.encode()


def fetch(url, prev):
    return rss(), {'etag':'abc'}


class FeedTests(unittest.TestCase):
    def setUp(self):
        mock = patch('geo_feeds.public_host', side_effect=lambda h: h == 'news.example.org')
        mock.start()
        self.addCleanup(mock.stop)

    def test_rss_cleanup_and_utc(self):
        rows, info = parse(rss(), SOURCE, NOW)
        self.assertEqual(info['valid'], 2)
        self.assertEqual(rows[0]['description'], 'Text')
        self.assertEqual(rows[1]['url'], 'https://news.example.org/1?id=1')
        self.assertEqual(info['latest'], '2026-12-18T13:01:00Z')

    def test_atom(self):
        xml = b'''<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>x</id>
            <title>News</title><link rel="self" href="/feed"/>
            <link href="/story"/><updated>2026-12-18T13:00:00Z</updated></entry></feed>'''
        rows, _ = parse(xml, SOURCE, NOW)
        self.assertEqual(rows[0]['url'], 'https://news.example.org/story')

    def test_malformed_dates_html_stale_and_future(self):
        for date in ['yesterday','2026-12-19T13:15:00Z','2026-12-18']:
            self.assertFalse(parse(rss(date), SOURCE, NOW)[0])
        for xml in [b'<html/>', b'<!DOCTYPE rss><rss/>', rss('2024-01-01T10:01:00Z')]:
            items, info = check(SOURCE, {}, NOW, lambda *_: (xml, {}))
            self.assertFalse(items)
            self.assertNotEqual(info['status'], 'ok')

    def test_canonical(self):
        url = 'https://news.example.org/n?key=A+B&key=a%20b#more'
        self.assertEqual(canonical(url), url)
        for u in ['javascript:alert(0)','http://localhost/','http://127.0.0.1/',
                  'https://test@news.example.org/a','//news.example.org/article']:
            self.assertFalse(canonical(u))

    def test_updates_and_recovery(self):
        reader = lambda r, p, n: check(r, p, n, fetch)
        second = dict(SOURCE,id='other',publisher='Other')
        first = build([SOURCE], {}, NOW, reader)
        def one_down(row, old, now):
            if row == SOURCE:
                return [], dict(checked=iso(now),status='timeout')
            items, info = reader(row, old, now)
            for a in items:
                a['url'] += '&new=1'
            return items, info
        partial = build([SOURCE, second], first, NOW+86400, one_down)
        self.assertEqual(partial['checks']['ansa']['success'], iso(NOW))
        self.assertTrue(any(a['feed']=='ansa' for e in partial['items'] for a in e['articles']))
        def unchanged(row, old, now):
            self.assertEqual(old['etag'],'abc')
            return check(row, old, now, lambda *_:(None,{}))
        recovered = build([SOURCE], partial, NOW+2*86400, unchanged)
        self.assertEqual(recovered['items'], first['items'])
        self.assertEqual(recovered['checks']['ansa']['status'], 'unchanged')
        with self.assertRaises(ValueError):
            build([SOURCE], first, NOW+86400, one_down)
        with self.assertRaises(ValueError):
            build([dict(SOURCE,policy='deny')], first, NOW+86400, reader)
        with tempfile.TemporaryDirectory() as out:
            folder = Path(out)
            publish(folder, first)
            with patch('build_geo.os.replace',side_effect=InterruptedError):
                with self.assertRaises(InterruptedError):
                    publish(folder, recovered)
            self.assertEqual(json.loads((folder/'news.json').read_text()),first)
            with self.assertRaises(ValueError):
                publish(folder,dict(items=[]))

    def test_restricted_cache_within_refresh_interval(self):
        def reader(row, previous, now):
            batch, state = check(row, previous, now, fetch)
            for article in batch:
                article['description'] = 'Description of the article'
            return batch, state
        first = build([SOURCE], {}, NOW, reader)
        next_data = build([dict(SOURCE,policy='headline')], first, NOW+5,
                          lambda *_: self.fail('unexpected download'))
        self.assertTrue(first['items'][0]['articles'][0]['summary'])
        self.assertFalse(next_data['items'][0]['articles'][0]['summary'])
        self.assertIsNone(next_data['items'][0]['summary_source'])


class GroupingTests(unittest.TestCase):
    def test_same_agency_two_channels(self):
        a = story('Roma, apre una nuova biblioteca comunale')
        b = story(a['title'],'b',dict(SOURCE,id='ansa-lazio'))
        self.assertEqual(len(cluster([a,b])[0]['articles']),1)
        for key in ['guid','url']:
            c = dict(b,title='Altra formulazione')
            c[key] = a[key]
            self.assertEqual(len(cluster([a,c])),1)

    def test_same_protagonist_different_events(self):
        a = story('Roma, Mattarella incontra gli studenti')
        b = story('Mattarella incontra a Napoli il sindaco','b',dict(SOURCE,publisher='Other'))
        self.assertEqual(len(cluster([a,b])),2)
        c = dict(b,title=a['title'],added=NOW-50*3600)
        self.assertEqual(len(cluster([a,c])),2)

    def test_wire_reprint(self):
        a = story('Roma, rinnovata la linea dei treni regionali')
        b = story(a['title'],'b',dict(SOURCE,publisher='Other',group='Other'),by='ANSA')
        e, = cluster([a,b])
        self.assertEqual(e['origins'],1)
        self.assertEqual(e['reasons'],['reprint'])
        self.assertEqual(len(e['articles']),2)

    def test_location_independent_of_newsroom(self):
        paris = dict(SOURCE,publisher_country='FR',language='fr',type='newsroom')
        a = story('Rome inaugure un nouveau musée',source=paris)
        b = story('Parigi inaugura un nuovo museo','b')
        self.assertTrue(cluster([a])[0]['foreign'])
        self.assertFalse(cluster([b])[0]['foreign'])
        self.assertEqual(a['event_countries'],['IT'])
        self.assertEqual(b['event_countries'],['FR'])
        self.assertFalse(story('Le marché du travail',source=paris)['regions'])
        self.assertFalse(story('Arts news',source=dict(SOURCE,language='en'))['event_countries'])

    def test_matching_numbers_and_stable_id(self):
        a = story('Salário mínimo deve chegar a R$ 1.743 em 2027', source=dict(SOURCE,language='pt'))
        b = story('Salário mínimo será de R$ 1.743 em 2027, com alta de 7,5%', 'b',
                  dict(SOURCE,language='pt',publisher='Other',group='Other'),added=NOW+9)
        first = cluster([a])
        merged, = cluster([a,b], first)
        self.assertEqual(merged['id'],first[0]['id'])
        self.assertEqual(merged['origins'],2)
        self.assertEqual(len(cluster([a,dict(b,title=b['title'].replace('2027','2028'))])),2)

    def test_street_names(self):
        self.assertEqual(story('Nuove fermate in via Roma a Torino')['regions'], ['Piemonte'])
        self.assertEqual(story('Soccorsi a Lampedusa')['regions'], ['Sicilia'])
        self.assertEqual(story('A Roma riaprono le scuole')['regions'], ['Lazio'])

    def test_multilingual_channel(self):
        row = dict(SOURCE,id='the-conversation-africa',language='en',publisher_country='ZA',type='analysis')
        by = 'Author, Department of Politics'
        a = story('Les sondages pour la présidence en Gambie',source=row,by=by)
        b = story('Presidential polls in The Gambia','b',row,by)
        self.assertEqual((a['language'],b['language']),('fr','en'))
        merged, = cluster([a,b])
        self.assertEqual(merged['origins'],0)
        self.assertEqual(merged['reasons'],['poll_translation'])
        self.assertEqual(len(cluster([a,dict(b,author='Another author')])),2)

    def test_revised_headline(self):
        a = story('Via alla campagna di raccolta fondi per la mostra a Torino',by='Author')
        a['summary'] = 'A detailed account of the campaign. ' * 4
        b = dict(a,url=a['url']+'/revised',guid='revised',title=a['title']+' e dintorni',added=NOW+60)
        event, = cluster([a,b])
        self.assertEqual(event['articles'], [b])


if __name__ == '__main__':
    unittest.main()
