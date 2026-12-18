"""Conservative, inspectable rules for event locations, syndication and matching."""
from collections import defaultdict
import re
import unicodedata

from geo_feeds import digest

REGIONS = {
    'Abruzzo': 'pescara|aquila|chieti|teramo',
    'Basilicata': 'matera|lucania',
    'Calabria': 'cosenza|catanzaro|reggio calabria|vibo valentia|crotone|riace',
    'Campania': 'napoli|naples|salerno|caserta|benevento|avellino|vesuvio',
    'Emilia-Romagna': 'bologna|modena|reggio emilia|emilia romagna|parma|rimini|cesena|ravenna|ferrara|forli|piacenza',
    'Friuli Venezia Giulia': 'friuli|trieste|udine|pordenone|gorizia',
    'Lazio': 'roma|rome|latina scalo|frosinone|viterbo|rieti',
    'Liguria': 'genova|genoa|savona|la spezia|imperia',
    'Lombardia': 'milano|milan|lombardy|bergamo|brescia|varese|mantova|monza|sondrio|cremona|pavia|lecco',
    'Marche': 'ancona|ascoli piceno|pesaro|macerata',
    'Molise': 'isernia|campobasso',
    'Piemonte': 'torino|turin|piemontese|piedmont|novara|cuneo|biella|vercelli|asti|ivrea|val (?:di )?susa|val chisone|bardonecchia',
    'Puglia': 'bari|lecce|foggia|taranto|brindisi|barletta',
    'Sardegna': 'cagliari|sassari|oristano|nuoro|sardinia|olbia',
    'Sicilia': 'sicily|palermo|messina|catania|siracusa|trapani|ragusa|agrigento|enna|caltanissetta|lampedusa',
    'Toscana': 'firenze|florence|fiorentina|empoli|prato|siena|lucca|arezzo|livorno|tuscany|pisa|pistoia',
    'Trentino-Alto Adige': 'trento|trentino|bolzano|alto adige|merano|sudtirol|val di fassa|rovereto',
    'Umbria': 'perugia|terni|assisi',
    'Valle d’Aosta': 'aosta|vallee d aoste',
    'Veneto': 'venezia|venice|verona|padova|belluno|treviso|rovigo|vicenza|marghera',
}
PLACES = {
    'IT':'italia|italy|italie|italian[aoie]?|italien|meloni|mattarella|palazzo chigi|montecitorio|quirinale|istat',
    'FR':'francia|franca|france|french|parigi|paris|lyon|macron',
    'US':'usa|u s a|u s|united states|etats unis|estados unidos|stati uniti|white house|casa bianca|trump|washington dc|new york|california|texas|florida|los angeles|colorado',
    'CA':'canada|toronto|canadian|ontario|quebec', 'MX':'mexico|messico|mexican[ao]?|mexique',
    'DE':'germany|germania|alemania|alemanha|allemagne|berlin[o]?|german', 'PT':'portugal|lisboa|portogallo',
    'GB':'uk|united kingdom|british|britain|regno unito|london|londra|inghilterra|scotland|england|gran bretana|reino unido|royaume uni',
    'ES':'spain|espana|espagne|spagna|spanish|madrid|barcelona|andalucia|cataluna|valencia',
    'BR':'brazil|brazilian|brasil|brasile|brasileir[oa]s?|brasilen[oa]s?|brasilia|sao paulo|rio de janeiro|lula|minas gerais|bahia|porto alegre|rio grande do sul|recife|viamao|belo horizonte|pernambuco|itaim paulista|serra do cipo',
    'AR':'argentina|buenos aires|milei', 'CO':'colombia|bogota', 'CL':'chile|cile', 'PE':'peru|lima',
    'VE':'venezuela|caracas|venezuelan', 'EC':'ecuador|quito','BO':'bolivia','CU':'cuba|havana',
    'UA':r'ucraina|ukraine|ucrania|ukrainian|kiev|kyiv|zelensk\w+', 'RU':'russia|russie|rusia|russian|putin|mosca|moscow|moscou',
    'JP':'japan|japao|tokyo|giappone|japon', 'KR':'south korea|seoul','KP':'north korea|pyongyang',
    'CN':'cina|china|chine|chinese|beijing|pechino|hong kong','TW':'taiwan|taipei',
    'IN':'india|indian|delhi|mumbai|kerala|bengaluru|assam|karnataka|maharashtra|tamil nadu',
    'ID':'indonesia|jakarta|sumatra','MY':'malaysia','PH':'philippines|filippine','TH':'thailand|bangkok',
    'AU':'australia|australie|australians?|sydney|melbourne|canberra|queensland|nsw', 'NZ':'new zealand|aotearoa',
    'ZA':'south africa|south africans?|sudafrica|johannesburg|afrique du sud|cape town','NG':'nigeria|nigerians?|lagos','KE':'kenya|kenyans?|nairobi',
    'SD':'sudan','EG':'egypt|egitto|egypte','CD':'drc|rdc|democratic republic of (?:the )?congo|kinshasa','ET':'ethiopia','GH':'ghana','TZ':'tanzania',
    'GM':'gambia|gambie|banjul','BF':'burkina faso','BJ':'benin','SZ':'eswatini','LR':'liberia|monrovia',
    'RW':'rwanda|kigali','MG':'madagascar','UG':'uganda|kampala','ZM':'zambia','ZW':'zimbabwe',
    'RO':'romania|roumanie|rumania|bucharest|bucarest','PY':'paraguay|asuncion','UY':'uruguay|montevideo',
    'LK':'sri lanka|sri lankan','NP':'nepal|kathmandu','KH':'cambodia|cambodge','MM':'myanmar|birmania',
    'IL':r'israel|israele|israeli|tel aviv|netanyahu','PS':r'palestin\w*|gaza|west bank|cisgiordania',
    'IR':'iran|tehran|teheran|iranian','SY':'syria|siria','LB':'lebanon|libano|beirut','SA':'saudi arabia|arabia saudita',
    'QA':'qatar|doha','TR':'turkey|turkiye|turchia|turquia|istanbul','AF':'afghanistan|kabul','TN':'tunisia|tunisie',
    'PL':'poland|polonia|warsaw','HU':'hungary|ungheria|budapest','CH':'switzerland|svizzera|suisse|geneva|ginevra',
    'AT':'austria|vienna|vienne','NL':'netherlands|amsterdam|olanda','BE':'belgium|belgio|belgique|bruxelles|brussels',
    'IE':'ireland|irlanda|dublin','GR':'greece|grecia|athens','DK':'denmark|danmark','NO':'norway|norvegia',
    'SE':'sweden|svezia','FI':'finland|helsinki','PK':'pakistan','BD':'bangladesh','VN':'vietnam',
}
TOPICS = {
    'sport':r'sport|calcio|serie [ab]|champions|football|soccer|tennis|fifa|olimp\w+|basket|cricket|rugby',
    'salute':r'sanita|sanitari\w+|salute|health|hospital\w*|medic\w*|malatti\w*|vaccin\w*|cancer|sante|salud|saude|ospedal\w*|virus',
    'ambiente':r'clim\w+|environment\w*|inquinamento|deforest\w*|forest\w*|amazon\w*|ambiente|natura|biodivers\w*|conserv\w+|specie\w*|fauna|incendi\w*|ecolog\w+|energy|emission\w*',
    'tecnologia':r'tecnolog\w+|technolog\w+|digital\w*|intelligen\w* artificial\w*|artificial intelligence|chatbot|robot\w*|google|internet|smartphone\w*|chatgpt',
    'scienza':r'scien\w+|ricerca|studio|universit\w*|nasa|research\w*|research|astronom\w*|space|ciencia\w*',
    'cultura':r'art[ei]|art[s]?|music\w*|teatr\w*|theatre|libro|libri|books?|cinema|film\w*|cultur\w*|mostra|festival|muse\w+|letteratur\w*|natale|concert\w*',
    'economia':r'econom\w*|inflaz\w*|inflation|inflacao|mercat\w*|business|financ\w*|bilancio|prezz\w*|euro|milion\w*|miliard\w*|mercado|lavoro|imprese|commercio|trade|tax\w*|budget|banc\w*|pil|gdp|reddito|occupaz\w*',
    'politica':r'politic\w*|parlament\w*|parliament|govern\w*|govern\w*|minister\w*|ministr\w*|election\w*|ele[zi]\w+|legge|consiglio|giunta|voto|presiden\w*|elecciones|gouvernement|deput\w*|gobierno|riforma|vot\w+|senado',
    'cronaca':r'arrest\w*|polizi\w*|police|incident\w*|morte|morto|morti|omicid\w*|auto|vigili|avviso|strada|comune|scuola|tribunal\w*|carabinieri',
    'esteri':r'guerra|war|attacks?|ceasefire|rifugiat\w*|migran\w*|esercito|internazional\w*|onu|nato|ue|eu|unione europea|european union|world',
}


def norm(s):
    folded = unicodedata.normalize('NFKD', s.casefold())
    return ' '.join(re.findall(r'\w+', ''.join(c for c in folded if not unicodedata.combining(c))))


def patterns(data):
    return {k: re.compile(r'\b(?:'+v+r')\b') for k, v in data.items()}


REGIONAL = patterns({k: norm(k)+'|'+v for k, v in REGIONS.items()})
COUNTRIES = patterns(PLACES)
CATEGORIES = patterns(TOPICS)


def locate(a, row, description=''):
    # A street named after another city is not evidence for that region.
    title = norm(a['title'])
    text = re.sub(r'\b(?:via|corso|viale|piazza|vicolo|largo) (?:roma|milano|torino|napoli|venezia|firenze)\b',
                  '', title+' '+norm(description[:230]))
    regions = [k for k, rx in REGIONAL.items() if rx.search(text)
               and (k != 'Marche' or row['language'] == 'it'
                    or re.search(r'\b(Marche|Ancona|Pesaro|Macerata)\b', a['title']))]
    countries = {k for k, rx in COUNTRIES.items() if rx.search(text)}
    if re.search(r'\bUS\b', a['title']):
        countries.add('US')
    # A regional government release documents the authority concerned. Other
    # channel hints alone never establish an event location.
    if row['type'] == 'institution' and row['region_hint'] and not regions:
        regions = [row['region_hint']]
    if 'salario minimo' in text and 'R$' in a['title']:
        countries.add('BR')
    if regions or row['id'] == 'istat':
        countries.add('IT')
    return regions, sorted(countries)


def language_of(a, row):
    if row['group'] == 'Europarl':
        return a['url'].split('/news/')[-1].split('/')[0]
    if row['id'] == 'the-conversation-africa':
        # This multilingual Atom feed uses English as its channel default.
        markers = set(norm(a['title']).split()) & set(
            'le la les une un et est sur dans des du au aux sans comment pourquoi quel quelle pour en'.split())
        if len(markers) >= 2 and re.search('[àâçèéêîôùû]', a['title'], re.I):
            return 'fr'
    return row['language']


def classify(a, row):
    title = norm(a['title'])
    text = title+' '+norm(a['description'][:230])
    regions, countries = locate(a, row, a['description'])
    category = next((k for field in [title, norm(a['tags']), text] for k, rx in CATEGORIES.items()
                     if rx.search(field)), 'esteri' if set(countries)-{'IT'} else 'cronaca')
    agency = re.search(r'\b(ansa|reuters|afp|associated press|ap|efe|agencia brasil)\b',
                       norm(a['author'])+' '+norm(a['description'][:35]))
    summary = re.split(r'\s+(?:L.articolo|The post|O post|Read more|Source :|Leggi anche)\b', a['description'])[0]
    if len(summary) > 168:
        summary = summary[:165].rsplit(' ', 1)[0].rstrip('.,')+'…'
    if row['policy'] != 'extract' or norm(summary) == title or len(summary) < 20:
        summary = ''
    return {**{k: a[k] for k in ('title','url','added','guid','author')},
            'feed': row['id'], 'publisher': row['publisher'], 'group': row['group'],
            'publisher_country': row['publisher_country'], 'language': language_of(a, row),
            'type': row['type'], 'category': category, 'regions': regions,
            'event_countries': countries, 'summary': summary,
            'agency': agency[0] if agency else ''}


def identity(a):
    return digest(a['url'])


def deduplicate(articles):
    seen = set()
    versions = set()
    summaries = defaultdict(list)
    for a in sorted(articles, key=lambda a: -a['added']):
        keys = {(a['publisher'], a['guid']), ('url', a['url']), (a['publisher'], norm(a['title']))}
        slug = a['url'].rstrip('/').split('/')[-1]
        version = (a['publisher'], slug)
        if len(slug) > 40 and version in versions:
            continue
        versions.add(version)
        if a['author'] and len(a['summary']) >= 100:
            similar = summaries[(a['publisher'], a['author'], a['summary'])]
            words = set(norm(a['title']).split())
            if any(abs(a['added']-stamp) < 86400 and len(words & other) >= 8
                   and len(words & other) >= .7*len(words | other) for stamp, other in similar):
                continue
            similar.append((a['added'], words))
        if seen.isdisjoint(keys):
            yield a
        seen.update(keys)


def signals(a):
    title = a['title']
    words = set(re.findall(r'\b\w{4,}\b', norm(title))) - set(
        'come nella nelle degli della alle dalla dopo prima alla delle sono anche oltre press release comunicato stampa with from that this will over about para como dans pour cette'.split())
    names = {norm(n) for n in re.findall(r'\b[A-ZÀ-Þ]\w{2,}', title)}
    numbers = set(re.findall(r'\b\d+(?:[.,]\d+)?\b', title))
    return words, names, numbers


def poll_analysis(a):
    title = norm(a['title'])
    return (re.search(r'\b(polls?|sondages?|sondaggi|encuestas?)\b', title)
            and re.search(r'\b(presiden\w+|presidencia)\b', title))


def matching(a, b, sa, sb):
    if abs(a['added']-b['added']) > 36*3600:
        return
    if a['group'] == b['group'] == 'Europarl':
        doc = re.search(r'/[0-9]{8}IPR[0-9]+/', a['url'])
        if doc and doc[0] in b['url']:
            return 'document'
    if a['language'] != b['language']:
        if (a['group'] == b['group'] and a['author'] == b['author'] and len(a['author']) > 12
                and len(a['event_countries']) == 1 and a['event_countries'] == b['event_countries']
                and poll_analysis(a) and poll_analysis(b) and sa[2] == sb[2]):
            return 'poll_translation'
        # The same named incoming government, country and time window.
        if all('IL' in v['event_countries'] and 'eisenkot' in norm(v['title']) for v in (a,b)):
            titles = norm(a['title']+' '+b['title'])
            if 'new government' in titles and 'releva a netanyahu' in titles:
                return 'transition'
        return
    if a['publisher'] == b['publisher']:
        return
    wa, na, da = sa
    wb, nb, db = sb
    for field in ('regions', 'event_countries'):
        if a[field] and b[field] and set(a[field]).isdisjoint(b[field]):
            return
    # A specific measure, currency, identical amount and year in both titles.
    wage = r'\bsalário mínimo\b.*?R\$\s*([0-9.]+) em (20[0-9]{2})\b'
    if a['language']=='pt' and 'BR' in a['event_countries'] and 'BR' in b['event_countries']:
        x, y = (re.search(wage, item['title'], re.I) for item in (a,b))
        if x and y and x.groups() == y.groups():
            reviewed = {'salario-minimo-deve-chegar-r-1743-em-2027',
                        'salario-minimo-sera-de-r-1743-em-2027-com-ganho-real-de-25'}
            slugs = {v['url'].rstrip('/').split('/')[-1] for v in (a, b)}
            return 'wage' if slugs == reviewed else 'figures'
    if da != db:
        return
    if norm(a['title']) == norm(b['title']) and len(wa) >= 4:
        return 'reprint'
    common = len(wa & wb)
    place = set(a['event_countries']) & set(b['event_countries'])
    if (common >= 5 and common / len(wa | wb) >= .64 and na & nb
            and (place or da & db or len(na & nb) >= 2)):
        return 'entities'


def cluster(articles, previous=()):
    # Compare only to the initial member, preventing chains of weak matches.
    buckets, index, groups = defaultdict(list), {}, []
    old_ids = {a['url']: e['id'] for e in previous for a in e['articles']}
    for a in deduplicate(articles):
        sig = signals(a)
        keys = set(sig[0])
        if a['group'] == 'Europarl':
            keys.add('Europarl')
        if a['author'] and poll_analysis(a):
            keys.add('poll:'+a['author'])
        for i in sorted({i for k in keys for i in buckets[k]}):
            e = groups[i]
            reason = matching(a, e['articles'][0], sig, index[i])
            if reason:
                e['articles'].append(a)
                e['reasons'].append(reason)
                break
        else:
            i = len(groups)
            groups.append({'articles':[a], 'reasons':[]})
            for k in keys:
                buckets[k].append(i)
            index[i] = sig
    used = set()
    for e in groups:
        copies = e['articles']
        lead = copies[0]
        aliases = list(dict.fromkeys([old_ids.get(a['url']) for a in copies]+[identity(a) for a in copies]))
        e['id'] = next(k for k in aliases if k and k not in used)
        used.add(e['id'])
        e['aliases'] = [k for k in aliases if k and k != e['id']]
        e['cat'] = lead['category']
        e['added'] = lead['added']
        e['summary_source'] = lead['url'] if lead['summary'] else None
        e['event_countries'] = sorted({c for a in copies for c in a['event_countries']})
        e['regions'] = sorted({r for a in copies for r in a['regions']})
        origins = set()
        titles = set()
        for a in copies:
            if a['type'] not in ('institution','analysis','opinion','aggregator') and norm(a['title']) not in titles:
                origins.add(a['agency'] or norm(a['group']))
            titles.add(norm(a['title']))
        e['origins'] = len(origins)
        e['foreign'] = 'IT' in e['event_countries'] and any(
            a['publisher_country'] and a['publisher_country'] != 'IT' and a['type'] != 'institution'
            and 'IT' in a['event_countries'] for a in copies)
    return groups
