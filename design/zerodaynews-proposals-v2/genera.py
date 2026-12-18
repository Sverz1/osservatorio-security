"""ASTRA • ZeroDayNews, sei studi di interfaccia. FigCraft CLI 0.11.2."""
from pathlib import Path
import zipfile, datetime as dt, base64, io, math, json, subprocess, sys, re, collections
ROOT = Path(__file__).resolve().parent
CLI = 'figcraft-cli'
class Session:

    def __init__(self):
        self.p = subprocess.Popen([CLI,'mcp','--automation-write-root',str(ROOT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.seq = 0
        self.request('initialize',protocolVersion='2024-11-05',capabilities={},clientInfo=dict(name='ASTRA',version='1.0'))
        self.request('notifications/initialized')

    def request(self,method,**params):
        self.seq += 1
        data = dict(jsonrpc='2.0',method=method,params=params)
        if not method.startswith('notifications'): data['id']=self.seq
        print(json.dumps(data),file=self.p.stdin,flush=True)
        if 'id' not in data: return
        for line in self.p.stdout:
            reply=json.loads(line)
            if reply.get('id')==self.seq:
                if 'error' in reply: raise ValueError(reply['error'])
                return reply['result']
        raise RuntimeError('Sessione FigCraft interrotta')

    def call(self,op,**params):
        reply=self.request('tools/call',name='run_command',arguments=dict(command=op,params=params))
        out=''.join(c.get('text','') for c in reply['content'])
        if reply.get('isError'): raise ValueError((op,str(params)[:250],out[:500]))
        try: return json.loads(out)
        except ValueError: return out

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=20)

def gradient(*colors,a=(0,0),b=(1,1),radial=False):
    return {'type':'radialGradient' if radial else 'linearGradient','stops':list(colors),'from':list(a),'to':list(b)}
def shade(col,y,blur,spread=0,x=0):
    v=[int(col[i:i+2],16)/255 for i in (1,3,5,7)]
    return dict(type='dropShadow',offset=[x,y],radius=blur,spread=spread,color=dict(zip('rgba',v)))
def frost(n=14): return dict(type='backgroundBlur',radius=n)
def glass(d=7): return dict(type='glass',frost=4,depth=d,refraction=.25,splay=0,lightAngle=-48,lightIntensity=.38,dispersion=.06)
def soft(n): return dict(type='layerBlur',radius=n)
def opacity(col,a): return col[:7]+f'{round(255*a):02X}'
def transform(path,x,y,k):
    # Unicamente M, L, Q, C, Z assoluti per i simboli.
    it=iter(re.findall(r'[MLCQZ]|[-+]?(?:\d+(?:\.\d*)?|\.\d+)',path))
    result=[]
    for n in it:
        if n in 'MLCQZ': result.append(n)
        else: result.append(f'{x+float(n)*k:.2f} {y+float(next(it))*k:.2f}')
    return ' '.join(result)
SYMBOLS={
'heart':'M12 20.8 L3.7 12.5 C-1.6 6.7 6.4 -.8 12 5.85 C17.6 -.8 25.6 6.7 20.3 12.5 Z',
'search':'M17 17 L21 21 M18.3 10.7 C18.3 20.9 3.1 20.9 3.1 10.7 C3.1 .6 18.3 .6 18.3 10.7 Z',
'filter':'M3 7 L7 7 M12 7 L21 7 M3 17 L12 17 M17 17 L21 17 M12 7 C12 10.4 7 10.4 7 7 C7 3.6 12 3.6 12 7 M17 17 C17 20.4 12 20.4 12 17 C12 13.6 17 13.6 17 17',
'down':'M6 9 L12 15 L18 9','up':'M6 15 L12 9 L18 15','next':'M9 5 L16 12 L9 19','prev':'M15 5 L8 12 L15 19',
'open':'M5 19 L19 5 M6 5 L19 5 L19 18','go':'M3 12 L21 12 M14 5 L21 12 L14 19',
'calendar':'M6 5 L18 5 Q21 5 21 8 L21 18 Q21 21 18 21 L6 21 Q3 21 3 18 L3 8 Q3 5 6 5 Z M3 10 L21 10 M8 3 L8 7 M16 3 L16 7 M8 14 L9 14 M12 14 L13 14 M16 14 L17 14 M8 17 L9 17 M12 17 L13 17',
'sun':'M12 7.5 C18 7.5 18 16.5 12 16.5 C6 16.5 6 7.5 12 7.5 Z M12 1.5 L12 4 M12 20 L12 22.5 M1.5 12 L4 12 M20 12 L22.5 12 M4.5 4.5 L6.3 6.3 M17.7 17.7 L19.5 19.5 M4.5 19.5 L6.3 17.7 M17.7 6.3 L19.5 4.5',
'moon':'M21 14 C19 22 7 24 3.9 15.2 C1.7 9 5.4 3.4 11 2.8 C8.6 10 14 15.8 21 14 Z',
'shield':'M12 2 L20 5.3 L20 11 Q20 18 12 22 Q4 18 4 11 L4 5.3 Z M12 7 L12 12 M12 16 L12.01 16',
'code':'M7 7 L2.5 12 L7 17 M17 7 L21.5 12 L17 17 M14.5 4 L9.5 20',
'sort':'M7 3 L7 21 M3 7 L7 3 L11 7 M17 3 L17 21 M13 17 L17 21 L21 17',
'copy':'M11 8 L19 8 Q21 8 21 10 L21 19 Q21 21 19 21 L11 21 Q9 21 9 19 L9 10 Q9 8 11 8 Z M5.5 16 L5 16 Q3 16 3 14 L3 5 Q3 3 5 3 L13 3 Q15 3 15 5 L15 5.1',
'bolt':'M14 2 L3.7 13.5 L10.8 13.5 L10 22 L20.3 10 L13 10 Z',
'story':'M5 7 L5 16 Q5 19 8 19 L16 19 M12 15 L16 19 L12 23 M2.3 4.3 C2.3 .7 7.7 .7 7.7 4.3 C7.7 7.9 2.3 7.9 2.3 4.3 Z M5 10 L14 10 Q18 10 18 6 L18 4',
'pen':'M4 15 L16 3 Q17.5 1.5 19 3 L21 5 Q22.5 6.5 21 8 L9 20 L3 21 Z M14 5 L19 10 M3 21 L9 20 M13 21 L21 21',
'news':'M5 20 L19 20 Q22 20 22 17 L22 8 L18 8 M18 17 L18 4 L2 4 L2 17 Q2 20 5 20 M6 8 L14 8 M6 12 L14 12 M6 16 L10 16',
'grid':'M3 3 L10 3 L10 10 L3 10 Z M14 3 L21 3 L21 10 L14 10 Z M3 14 L10 14 L10 21 L3 21 Z M14 14 L21 14 L21 21 L14 21 Z',
'stack':'M12 2 L22 7 L12 12 L2 7 Z M2 12 L12 17 L22 12 M2 17 L12 22 L22 17',
'time':'M12 2.5 C24.7 2.5 24.7 21.5 12 21.5 C-.7 21.5 -.7 2.5 12 2.5 Z M12 6 L12 12 L16 14',
'info':'M12 2.5 C24.7 2.5 24.7 21.5 12 21.5 C-.7 21.5 -.7 2.5 12 2.5 Z M12 11 L12 16 M12 7.3 L12.01 7.3',
'bars':'M4 18 L4 10 M9 18 L9 5 M14 18 L14 8 M19 18 L19 3',
'archive':'M3 8 L21 8 L21 4 L3 4 Z M5 8 L5 20 L19 20 L19 8 M10 12 L14 12',
'database':'M4 6 C4 1.5 20 1.5 20 6 C20 10.5 4 10.5 4 6 Z M4 6 L4 18 C4 22.5 20 22.5 20 18 L20 6 M4 12 C4 16.5 20 16.5 20 12',
'bug':'M6 11 Q6 7 12 7 Q18 7 18 11 L18 15 C18 23 6 23 6 15 Z M10 7 L7 3 M14 7 L17 3 M6 11 L3 9 M6 14 L2 14 M6 17 L3 19 M18 11 L21 9 M18 14 L22 14 M18 17 L21 19 M12 13 L12 20',
'chip':'M5 5 L19 5 L19 19 L5 19 Z M9 9 L15 9 L15 15 L9 15 Z M9 2 L9 5 M15 2 L15 5 M9 19 L9 22 M15 19 L15 22 M2 9 L5 9 M2 15 L5 15 M19 9 L22 9 M19 15 L22 15',
'signal':'M3 9 C8 4 16 4 21 9 M6.5 12.5 C10 9 14 9 17.5 12.5 M10 16 C11 15 13 15 14 16 M12 19 L12.01 19',
'pulse':'M2 12 L7 12 L10.5 3 L14 21 L17 12 L22 12',
'folder':'M2 7 Q2 5 4 5 L9 5 L12 8 L20 8 Q22 8 22 10 L22 18 Q22 20 20 20 L4 20 Q2 20 2 18 Z',
'chat':'M20 14 Q20 17 17 17 L9 17 L4 21 L4 7 Q4 4 7 4 L17 4 Q20 4 20 7 Z',
'more':'M5 12 L5.1 12 M12 12 L12.1 12 M19 12 L19.1 12',
'check':'M4 12 L10 18 L20 6',
'route':'M6 3 L6 21 M10 5 L21 5 M10 12 L18 12 M10 19 L15 19',
}
def gear():
    z=[]
    for i in range(8):
        for off,r in ((-.5,8),(-.28,8.35),(-.19,10.6),(.19,10.6),(.28,8.35)):
            a=math.pi*(i+off)/4
            z.append(f'{12+r*math.cos(a):.3f} {12+r*math.sin(a):.3f}')
    return 'M'+' L'.join(z)+' Z M12 8.5 C16.67 8.5 16.67 15.5 12 15.5 C7.33 15.5 7.33 8.5 12 8.5 Z'
SYMBOLS['gear']=gear()

FONTS=['Inter','IBM Plex Mono','Source Serif 4']
STYLES={4:'Regular',5:'Medium',6:'SemiBold',7:'Bold',8:'ExtraBold'}

NAMES={1:'Glass Edge',2:'Editoriale',3:'Newsroom Densità',4:'Apple Soft',5:'Carta Quiete',6:'Segnale'}
THEMES=['Chiaro','Scuro']
SYMBOLS.update({
    'ruler':'M19 3 L19 21 M5 5 L19 5 M11 9.5 L19 9.5 M7 14 L19 14 M13 18.5 L19 18.5',
    'flask':'M9 3 L15 3 M10 3 L10 10 L4 19 Q3 21 5 21 L19 21 Q21 21 20 19 L14 10 L14 3 M7 15 L17 15',
    'guard':'M12 2 L20 5.3 L20 11 Q20 18 12 22 Q4 18 4 11 L4 5.3 Z M8.7 11.6 L11.1 14.2 L15.8 9',
    'cloud':'M6 19 C-.5 19 0 10 5 10 C6 1 17 2 18 10 C24 10 24 19 18.5 19 Z',
    'key':'M3 16 C3 10 12 10 12 16 C12 22 3 22 3 16 Z M11 13 L20 4 M18 6 L21 9 M15 9 L17 11',
    'balance':'M12 3 L12 21 M7 21 L17 21 M3 6 L21 6 M5 6 L1.7 15 Q5 19 8.3 15 Z M19 6 L15.7 15 Q19 19 22.3 15 Z',
    'hash':'M9 3 L6 21 M18 3 L15 21 M3 9 L21 9 M2 15 L20 15',
    'file':'M5 21 L5 3 L14 3 L19 8 L19 21 Z M14 3 L14 8 L19 8 M12 11 L12 14 M12 17 L12 17.1',
    'target':'M4 12 C4 1.33 20 1.33 20 12 C20 22.67 4 22.67 4 12 Z M12 1 L12 6 M12 18 L12 23 M1 12 L6 12 M18 12 L23 12 M10 12 C10 9.33 14 9.33 14 12 C14 14.67 10 14.67 10 12 Z',
    'tool':'M14 4 C21 1 24 10 19 13 Q17 14 14 13 L6 21 Q4 22 2.8 20 Q2 19 3 17.5 L11 10 Q10 6 14 4 M14 4 L14 8 L17 10 L21 7',
    'broadcast':'M9 12 C9 8 15 8 15 12 C15 16 9 16 9 12 Z M7.3 7 Q3 12 7.3 17 M16.7 7 Q21 12 16.7 17 M4.5 4 Q-2 12 4.5 20 M19.5 4 Q26 12 19.5 20',
    'fold':'M5 15 L12 8 L19 15',
    'plus':'M5 12 L19 12 M12 5 L12 19',
    'tag':'M4 3 L13 3 L21 11 L11 21 L3 13 L3 4 Z M8 8 L8.1 8',
    'link':'M10 8 L14 4 C18 0 24 6 20 10 L16 14 M8 10 L4 14 C0 18 6 24 10 20 L14 16 M8 16 L16 8',
    'list':'M3 5 L5 5 M9 5 L21 5 M3 12 L5 12 M9 12 L21 12 M3 19 L5 19 M9 19 L21 19',
    'bookmark':'M5 3 L19 3 L19 21 L12 16 L5 21 Z',
})
CATIC=['shield','bug','database','flask','guard','cloud','key','balance','chip','hash']
GENIC=['news','file','flask','target','tool','pen']
# Istantanea ridotta del data.js del 18 dicembre 2026, ore 13:31 UTC.
# La rigenerazione non dipende dal feed in evoluzione.
FEED=[2, 0, 1, 3, 4, 5, 6, 7, 8, 9, 11, 12]
IT={
 2: {'id': '11258c65', 'source': 'record', 'cat': 'policy', 'date': '2026-12-18', 'added': 1797552000},
 0: {'id': '45172595', 'source': 'record', 'cat': 'breach', 'date': '2026-12-18', 'added': 1797552000},
 1: {'id': 'a0a101b5', 'source': 'record', 'cat': 'breach', 'date': '2026-12-18', 'added': 1797552000},
 3: {'id': '855d9ef8', 'source': 'hackread', 'cat': 'breach', 'date': '2026-12-17', 'added': 1797550997, 'story': 'booking', 'note': True},
 4: {'id': '5369009e', 'source': 'securityaffairs', 'cat': 'identita', 'date': '2026-12-17', 'added': 1797550852, 'cve': ['CVE-2026-133146', 'CVE-2026-151754'], 'poc': {'available': False}},
 5: {'id': '8688e33e', 'source': 'theregister', 'cat': 'vulnerabilita', 'date': '2026-12-17', 'added': 1797550340, 'cve': ['CVE-2026-131524'], 'story': 'cisco', 'poc': {'available': True, 'count': 3}},
 6: {'id': '0384ba7e', 'source': 'cyberscoop', 'cat': 'malware', 'date': '2026-12-17', 'added': 1797549614},
 7: {'id': 'a9caa928', 'source': 'darkreading', 'cat': 'breach', 'date': '2026-12-17', 'added': 1797546932},
 8: {'id': '5ff4667f', 'source': 'theregister', 'cat': 'malware', 'date': '2026-12-17', 'added': 1797546530, 'story': 'iis-nemesiis'},
 9: {'id': '8b3deeca', 'source': 'theregister', 'cat': 'malware', 'date': '2026-12-17', 'added': 1797544920, 'story': 'predator', 'note': True},
 11: {'id': '77c7b07a', 'source': 'microsoft_security', 'cat': 'vulnerabilita', 'date': '2026-12-17', 'added': 1797541636},
 12: {'id': '25df70bb', 'source': 'theregister', 'cat': 'ricerca', 'date': '2026-12-17', 'added': 1797541560, 'story': 'ai-attacks'},
 18: {'id': '8f87254c', 'source': 'thn', 'cat': 'vulnerabilita', 'date': '2026-12-17', 'added': 1797536901, 'note': True},
 73: {'id': '7c351251', 'source': 'thn', 'cat': 'breach', 'date': '2026-12-17', 'added': 1797494486, 'story': 'iis-nemesiis'},
}
DATA={'categories': [{'id': 'vulnerabilita', 'label': 'Vulnerabilità'}, {'id': 'malware', 'label': 'Malware & Ransomware'},
                {'id': 'breach', 'label': 'Data breach'}, {'id': 'ricerca', 'label': 'Ricerca'}, {'id': 'difesa', 'label': 'Difesa'},
                {'id': 'cloud', 'label': 'Cloud & Infra'}, {'id': 'identita', 'label': 'Identità & Accessi'},
                {'id': 'policy', 'label': 'Policy & Privacy'}, {'id': 'ot', 'label': 'OT & ICS'}, {'id': 'altro', 'label': 'Altro'}],
 'genres': [{'id': 'media', 'label': 'Media'}, {'id': 'advisory', 'label': 'Advisory'}, {'id': 'ricerca', 'label': 'Ricerca'},
            {'id': 'threatintel', 'label': 'Threat Intel'}, {'id': 'strumenti', 'label': 'Strumenti'},
            {'id': 'analisi', 'label': 'Analisi'}]}
CATEGORIES={c['id']:c['label'] for c in DATA['categories']}
SOURCES={'record': 'The Record',
 'hackread': 'Hackread',
 'securityaffairs': 'Security Affairs',
 'theregister': 'The Register',
 'cyberscoop': 'CyberScoop',
 'darkreading': 'Dark Reading',
 'microsoft_security': 'Microsoft Security',
 'wired': 'Wired Security',
 'hackernews': 'Hacker News',
 'bleeping_gnews': 'BleepingComputer',
 'thn': 'The Hacker News',
 'talos': 'Cisco Talos',
 'securityweek_gnews': 'SecurityWeek',
 'agendadigitale': 'Agenda Digitale Sicurezza',
 'malwarebytes': 'Malwarebytes Labs',
 'rapid7': 'Rapid7',
 'infosecuritymag': 'Infosecurity Magazine',
 'securelist': 'Securelist',
 'portswiggerresearch': 'PortSwigger Research',
 'cisa': 'CISA',
 'kev': 'CISA KEV',
 'sansisc': 'SANS ISC',
 'thecyberexpress': 'The Cyber Express',
 'unit42': 'Unit 42',
 'certagid': 'CERT-AGID',
 'githubsecurity': 'GitHub Security',
 'trailofbits': 'Trail of Bits',
 'projectzero': 'Google Project Zero',
 'cloudflareblog': 'Cloudflare Blog',
 'krebsonsecurity': 'KrebsOnSecurity',
 'cisanews': 'CISA News',
 'welivesecurity': 'ESET WeLiveSecurity',
 'sentinellabs': 'SentinelLabs'}
STORIES={'booking': 3, 'cisco': 6, 'iis-nemesiis': 6, 'predator': 6, 'ai-attacks': 6}
FACETS={'cat': {'breach': 16,
         'policy': 12,
         'identita': 6,
         'vulnerabilita': 58,
         'malware': 49,
         'ricerca': 11,
         'cloud': 4,
         'difesa': 9,
         'ot': 10,
         'altro': 3},
 'genre': {'media': 113, 'ricerca': 13, 'threatintel': 12, 'analisi': 12, 'advisory': 23, 'strumenti': 5},
 'source': {'record': 5,
            'hackread': 2,
            'securityaffairs': 3,
            'theregister': 15,
            'cyberscoop': 6,
            'darkreading': 11,
            'microsoft_security': 2,
            'wired': 2,
            'hackernews': 2,
            'bleeping_gnews': 26,
            'thn': 21,
            'talos': 2,
            'securityweek_gnews': 11,
            'agendadigitale': 2,
            'malwarebytes': 2,
            'rapid7': 2,
            'infosecuritymag': 8,
            'securelist': 2,
            'portswiggerresearch': 5,
            'cisa': 11,
            'kev': 8,
            'sansisc': 2,
            'thecyberexpress': 3,
            'unit42': 7,
            'certagid': 2,
            'githubsecurity': 2,
            'trailofbits': 4,
            'projectzero': 2,
            'cloudflareblog': 1,
            'krebsonsecurity': 1,
            'cisanews': 2,
            'welivesecurity': 3,
            'sentinellabs': 1}}
SOURCECOUNT=FACETS['source']
OUT=28
POC=18
COUNTS=collections.Counter({'2026-12-18': 3,
 '2026-12-17': 71,
 '2026-12-16': 44,
 '2026-12-15': 13,
 '2026-12-14': 9,
 '2026-12-12': 1,
 '2026-12-11': 4,
 '2026-12-10': 7,
 '2026-12-09': 3,
 '2026-12-08': 3,
 '2026-12-07': 4,
 '2026-12-03': 1,
 '2026-12-02': 2,
 '2026-11-26': 1,
 '2026-11-23': 1,
 '2026-11-19': 1,
 '2026-11-18': 1,
 '2026-11-09': 1,
 '2026-11-06': 1,
 '2026-11-03': 2,
 '2026-10-26': 1,
 '2026-10-22': 1,
 '2026-10-21': 1})
# Le coppie esprimono la gravità (0 critica, 1 alta, 2 media, 3 bassa) e il punteggio.
CVES=collections.defaultdict(dict,{'2026-12-17': {'CVE-2026-133146': (0, 9.5),
                'CVE-2026-151754': (0, 9.2),
                'CVE-2026-131524': (0, 10.0),
                'CVE-2026-147536': (0, 9.8),
                'CVE-2026-146833': (1, 7.1),
                'CVE-2026-154269': (2, 5.3),
                'CVE-2026-149932': (0, 10.0),
                'CVE-2026-149933': (0, 10.0),
                'CVE-2026-149934': (0, 10.0),
                'CVE-2026-149935': (0, 9.3),
                'CVE-2026-134905': (0, 9.8),
                'CVE-2026-146410': (1, 7.1),
                'CVE-2026-147700': (1, 8.3),
                'CVE-2026-134590': (1, 7.0),
                'CVE-2026-134906': (1, 8.7),
                'CVE-2026-134911': (0, 9.8),
                'CVE-2026-140328': (1, 8.8),
                'CVE-2026-125131': (2, 6.9),
                'CVE-2026-44031': (1, 8.7),
                'CVE-2026-147761': (0, 9.4),
                'CVE-2026-142383': (0, 9.8)},
 '2026-12-16': {'CVE-2026-145930': (1, 7.8),
                'CVE-2026-131524': (0, 10.0),
                'CVE-2026-142383': (0, 9.8),
                'CVE-2026-120017': (0, 10.0),
                'CVE-2024-3157': (1, 8.3),
                'CVE-2022-0342': (0, 9.8),
                'CVE-2022-26771': (1, 8.4),
                'CVE-2022-32793': (1, 7.5),
                'CVE-2023-45648': (2, 5.3),
                'CVE-2025-29927': (0, 9.1),
                'CVE-2026-151084': (0, 9.8),
                'CVE-2026-127507': (0, 9.8),
                'CVE-2026-127506': (0, 9.9),
                'CVE-2026-123903': (0, 9.8)},
 '2026-12-15': {'CVE-2026-123903': (0, 9.8), 'CVE-2026-141110': (0, 9.4), 'CVE-2026-142119': (0, 9.8)},
 '2026-12-11': {'CVE-2026-142748': (0, 9.8), 'CVE-2026-145705': (1, 7.5), 'CVE-2026-105519': (1, 8.1)},
 '2026-12-10': {'CVE-2026-111182': (1, 8.2), 'CVE-2026-111186': (1, 8.4), 'CVE-2026-111189': (2, 6.8), 'CVE-2026-120505': (0, None)},
 '2026-10-26': {'CVE-2026-109618': (0, 9.2), 'CVE-2026-109619': (0, 9.2)}})
DATES=[dt.date.fromisoformat(max(COUNTS))-dt.timedelta(days=i) for i in range((dt.date.fromisoformat(max(COUNTS))-dt.date.fromisoformat(min(COUNTS))).days+1)]
LABELS=['Critica','Alta','Media','Bassa']
FOCUS='2026-12-17'
CURRENT=sorted(CVES[FOCUS].items(),key=lambda kv:(kv[1][0],-kv[1][1]))
assert len(CURRENT)==21 and len(DATES)==59 and sum(COUNTS.values())==176 and all(sum(a.values())==178 for a in FACETS.values())
TITLES={
 18:('Node.js 26, falla critica nella funzione JSON.parse()','La falla in JSON.parse() potrebbe consentire l’esecuzione di codice senza autenticazione.'),
 73:('USA, violato il sistema di allerta del Dipartimento di Giustizia','La violazione riguarda gli avvisi di emergenza. Il caso è collegato alla vicenda NemesIIS.'),
 2:('Attacchi alle reti energetiche in Europa e negli USA, condannato un hacker','La pena è di 100 mesi per gli attacchi a infrastrutture energetiche e hotel.'),
 0:('Regno Unito, violati i sistemi di oltre 20 marchi in dieci giorni','Tra i dati a rischio ci sono indirizzi di casa e prescrizioni mediche.'),
 1:('Furti di criptovalute, nel 2026 superati i 10 miliardi di dollari','Secondo Chainalysis, gruppi nordcoreani sono responsabili di gran parte delle perdite.'),
 3:('Booking.com, a rischio i documenti dei clienti dopo un attacco a un fornitore','La violazione riguarda i dati usati per verificare l’identità, inclusi i passaporti.'),
 4:('CISA aggiunge al catalogo KEV tre falle di Barracuda, Drupal e Ping Identity','Le tre vulnerabilità risultano già sfruttate.'),
 5:('Cisco, già sotto attacco i firewall ASA e FTD','La vulnerabilità nei firewall ha un punteggio CVSS di 10 su 10.'),
 6:('Attacchi a gas e petrolio, condanna a 100 mesi per un cittadino russo','La sentenza riguarda attacchi negli Stati Uniti e in Europa.'),
 7:('Abbott, violati i dati di oltre 14 milioni di persone','L’azienda affronta due incidenti in divisioni diverse.'),
 8:('Anche il gruppo Inception usa ARTEX','Unit 42 ha osservato l’uso del software in una campagna di estorsione.'),
 9:('WeChat, secondo i ricercatori Candiru ha usato l’IA per sviluppare uno spyware','La ricerca riguarda un attacco che non richiede interazioni.'),
 11:('Microsoft analizza un problema di memoria nel kernel Linux','Lo studio riguarda il server SMB del kernel.'),
 12:('Un test con l’IA ricostruisce il PIN dai movimenti del pollice','La prova ha coinvolto un piccolo numero di video.'),
}
assert TITLES.keys()==IT.keys()
SHORT={2:'Attacchi alle reti energetiche in Europa e negli USA, hacker condannato',3:'Booking.com, a rischio i documenti dopo una violazione presso un fornitore',4:'CISA, tre nuove voci nel catalogo delle vulnerabilità sfruttate',9:'WeChat, secondo i ricercatori Candiru ha usato l’IA per lo spyware'}
PRODUCT={'131524':'Cisco ASA e FTD','149932':'Tycon Systems','149933':'Tycon Systems','149934':'Tycon Systems','147536':'Crebri ERP','134905':'Tenda HG15','134911':'DPS NetGuardian','142383':'FortiWeb','147761':'ZLT X300','133146':'PingAM','149935':'Tycon Systems','151754':'Barracuda ESG','140328':'DPS NetGuardian','134906':'DPS NetGuardian','44031':'OFFIS DCMTK','147700':'Lantronix EDS5000','146410':'Tenda HG15','146833':'Ignition','134590':'DPS NetGuardian','125131':'OFFIS DCMTK','154269':'Drupal Core'}
# Colori per fondo, piano di lettura, rilievo, accento e relativi testi.
NIGHT={
 1:('#102328','#182F34','#28434A','#91DDCE','#EAF5F2','#C6D9D9','#A6BEC0'),
 2:('#191F2A','#202937','#303A49','#F5BAA5','#F5F0E9','#D9DFE5','#B3BECE'),
 3:('#1B232F','#202C3A','#354356','#A2CAFF','#F0F5FB','#D5DFEC','#ACBED3'),
 4:('#251E2C','#322938','#4C394F','#F4BDD6','#FBF2F9','#EADCE8','#CBB9CD'),
 5:('#192621','#202F29','#33453D','#B5DBC0','#F0F4E9','#D3E1D8','#AFBFB6'),
 6:('#101C32','#182943','#2D4364','#92C6FF','#F0F4FF','#D7E2F8','#A7BDD8')}
LIGHTACC=['#005E5A','#8E362B','#244F88','#85375A','#335844','#184C94']
def palette(k):
    bg,plane,raised,accent,ink,body,muted=NIGHT[k]
    return dict(powder=('#F5D0C5',bg),petal=('#F0C5B8',plane),rose=('#E8B5A5',raised),
      paper=(['#FFF1EC','#FFF4ED','#FCE9E3','#FFF1EE','#FCF0E9','#FDEAE5'][k-1],plane),
      ink=(['#262227','#2F211E','#212431','#31202D','#282820','#171F36'][k-1],ink),
      body=('#493B3A',body),muted=('#695050',muted),link=(LIGHTACC[k-1],accent),
      hair=('#68342C32','#ECF1FF26'),edge=('#FFFFFFDA','#FFFFFF42'),
      soft=('#FFFFFF6B','#FFFFFF0D'),chipbg=('#5C2C2611','#FFFFFF12'),
      pop=(LIGHTACC[k-1],accent),onpop=('#FFFFFF',bg),
      fav=('#B32844','#FF93A6'),live=('#006848','#67DCAB'),pulse=('#A32133','#FFACA5'),
      toggle=('#B39A93','#5E6876'),mark=('#553C38','#B3C9C6'),
      s0=('#8050D7','#B994FF'),s1=('#CB3549','#FF8088'),s2=('#CE6517','#FFAC63'),s3=('#AD8200','#E4C452'),
      s0tx=('#6331A2','#D9C1FF'),s1tx=('#A51D38','#FFABB1'),s2tx=('#8C4008','#FFC485'),s3tx=('#765500','#F7D979'))

class Board:

    def __init__(self,k,s):
        self.k=k
        self.inks=[]
        self.scrolls=[]
        self.overflow=None
        self.call=s.call
        self.pal=palette(k)
        self.bindings=collections.defaultdict(list)
        self.abs={}
        self.tops=[]
        self.themes=[]
        self.stats=collections.Counter()
        self.warnings=[]
        self.texts=[]
        self.call('file.new',name='ZeroDayNews · '+NAMES[k])
        pg=self.call('page.list')[0]['id']
        self.call('page.rename',id=pg,name="V"+str(k)+' · '+NAMES[k])
        self.call('page.setBackground',id=pg,color='#6B696D')

    def start(self,i):
        self.i=i
        self.root=self.call('frame.create',name=THEMES[i],x=1560*i,y=0,width=1440,height=1000,props=dict(fill=self.c('powder'),clip=True))['id']
        self.tops.append(self.root)
        self.abs[self.root]=0,0,1440,1000,THEMES[i]
        self.texts=[]
        self.overflow=None

    def pair(self,a,b):return b if self.i else a

    def c(self,key): return self.pal[key][self.i] if isinstance(key,str) and key in self.pal else key

    def tint(self,key,alpha):return opacity(self.c(key),alpha)

    def create(self,typ,p,x,y,name,fill='none',w=None,h=None,st='none',sw=1,fx=None,other=None,**props):
        d=dict(type=typ,parent=p,x=round(x,3),y=round(y,3),select=False,name=name)
        if w is not None:d.update(width=w,height=h)
        for key,value in [('fill',fill),('stroke',st)]:
            if isinstance(value,dict):props[key+'s']=[value]
            else:props[key]=self.c(value)
        if st!='none':props.update(strokeWeight=sw,strokeAlign='center' if typ=='vector' else 'inside')
        if fx:props['effects']=fx
        d.update(other or {})
        d['props']=props
        node=self.call('node.create',**d)['id']
        self.stats[typ]+=1
        for field,v in [('fill',fill),('stroke',st)]:
            if isinstance(v,str) and v in self.pal:self.bindings[field,v].append(node)
        if typ=='frame':
            px,py,*_=self.abs[p]
            self.abs[node]=px+x,py+y,w,h,name
        return node

    def frame(self,p,x,y,w,h,name,fill='none',r=0,st='none',sw=1,fx=None,clip=False):
        return self.create('frame',p,x,y,name,fill,w,h,st,sw,fx,cornerRadius=r,cornerSmoothing=.62,clip=clip)

    def box(self,p,x,y,w,h,fill,r=0,st='none',sw=1,fx=None,name='Fondo'):
        return self.create('rectangle',p,x,y,name,fill,w,h,st,sw,fx,cornerRadius=r,cornerSmoothing=.6)

    def dot(self,p,x,y,size,fill,st='none',sw=1,fx=None,name='Indicatore'):
        return self.create('ellipse',p,x-size/2,y-size/2,name,fill,size,size,st,sw,fx)

    def rule(self,p,x,y,w,h=1,color='hair'):
        return self.box(p,x,y,w,h,color,min(w,h)/2,name='Divisore')

    def path(self,p,d,name,fill='none',st='none',sw=1,fx=None):
        return self.create('vector',p,0,0,name,fill,st=st,sw=sw,fx=fx,other=dict(path=d),strokeCap='round',strokeJoin='round')

    def icon(self,p,key,x,y,size=18,color='ink',weight=1.85,solid=False):
        d=transform(SYMBOLS[key],x-size/2,y-size/2,size/24)
        return self.path(p,d,'Icona · '+key,color if solid else 'none',color,weight*size/24)

    def txt(self,p,x,cy,ss,size=14,w=5,color='ink',limit=None,align='l',ls=None,font=0,lh=None,name=None):
        if ls is None:ls=0 if font else (-.009*size if size<16 else -.022*size if size<25 else -.036*size)
        lh=lh or math.ceil(size*1.25)
        y=cy-lh/2
        n=self.create('text',p,x,y,name or ss.replace('\n',' ')[:74],color,other=dict(text=ss),fontFamily=FONTS[font],fontStyle=STYLES[w],fontSize=size,lineHeight=lh,letterSpacing=round(ls,3),textAutoResize='widthAndHeight',features=dict(tnum=True))
        bounds=self.call('node.get',id=n)
        tw,th=bounds['width'],bounds['height']
        if align!='l':
            x-=tw if align=='r' else tw/2
            self.call('node.set',ids=[n],props=dict(x=x))
        px,py,pw,ph,pname=self.abs[p]
        if (limit and tw>limit+.5) or x<-.5 or y<-.5 or x+tw>pw+.5 or y+th>ph+.5:
            self.warnings.append(('limiti',pname,ss,tw,limit,round(x,1),y,pw,ph))
        a,b=px+x,py+y
        if self.overflow:
            start,end=self.overflow
            if (a+tw)>1440 or a<0: self.warnings.append(('lato',ss))
            if b>=end: return tw
            if b+th>end+.1 or b<start-.1: self.warnings.append(('scroll',ss,b,b+th,end))
        for l,t,r,bot,other in self.texts:
            if min(a+tw,r)-max(a,l)>0 and min(b+th,bot)-max(b,t)>0:
                self.warnings.append(('collisione',other,ss))
        if a<0 or b<0 or a+tw>1440 or b+th>1000: self.warnings.append(('frame',ss))
        self.texts.append((a,b,a+tw,b+th,ss))
        self.inks.append((self.i,n,(int(a),int(b),int(a+tw),int(b+th)),ss,self.c(color),size,w))
        return tw

    def scroll(self,p,x,y,w,h,label):
        f=self.create('frame',p,x,y,label,'none',w,h,clip=True,overflow='vertical')
        self.scrolls.append(f)
        self.overflow=(self.abs[f][1],self.abs[f][1]+h)
        return f

    def v(self,*args):return args[self.k-1]

    def surface(self,p,x,y,w,h,name,r,kind='card',active=False):
        # Bordo lucido, riflesso inclinato e profondità solo nei punti scelti.
        search=kind=='search'
        heavy=search or kind in ('alert','sidebar')
        bg=self.c('paper')
        if self.i:
            rgba=[opacity(self.c('rose'),.77 if heavy else .45),opacity(bg,.96),opacity(bg,.8)]
            edge=gradient('#EDFCFF56' if heavy else '#EDFCFF3B','#EFF1FF10','#D9F1FF2C',a=(.02,0),b=(.28,1))
        else:
            rgba=['#FFFDF9DA' if heavy else '#FFFCF8C0','#FFF3EFC2','#FFF9F7AE']
            edge=gradient('#FFFFFFFF','#FFFFFF8F','#FFFFFFE6',a=(.01,0),b=(.28,1))
        if kind=='sidebar':
            rgba=self.pair(['#FFF9FAAA','#FFF2EF63','#FFFFFF91'],['#6B51746B','#372E4187','#5444617D'])
        bg=gradient(*rgba,a=(.06,0),b=(.88,.9))
        if active:edge=gradient(self.tint('link',.82),self.tint('link',.34),self.tint('link',.54))
        fx=[shade(self.pair('#85413916','#0507142F'),5 if heavy else 2,16 if heavy else 7,-3)]
        if heavy or active:fx[:0]=[glass(6 if self.k!=4 else 9),frost(12)]
        return self.frame(p,x,y,w,h,name,bg,r,edge,1.3 if active or self.k==4 else 1,fx)

    def back(self):
        k=self.k
        self.left=self.v(42,48,38,42,49,38)
        self.x=self.v(326,322,308,330,322,306)
        self.right=self.v(1114,1114,1126,1110,1110,1118)
        self.w=self.right-self.x
        self.ty=self.v(116,116,106,118,116,112)
        p=self.root
        if k in (1,4):
            self.box(p,0,0,1440,1000,gradient(self.c('petal'),self.c('powder'),self.c('petal'),a=(0,.13),b=(.9,1)),name='Fondale')
            if k==1:
                fills=[('#FFF5EBB5','#203E41B0',(.14,.08),(.81,.8)),('#FFEBE3A7','#18353778',(.85,.96),(.25,.36))]
            else:
                fills=[('#FFFAEEB8','#7C486477',(.22,.03),(.78,.68)),('#FFF0EDBF','#49496F7D',(.88,.7),(.07,.96)),('#E8B5A580','#1B14294F',(.08,.81),(.45,.5))]
            for i,(l,d,a,b) in enumerate(fills):
                color=self.pair(l,d)
                self.box(p,0,0,1440,1000,gradient(color,opacity(color,0),a=a,b=b,radial=True),name='Luce diffusa '+str(i+1))
        elif k in (2,3,5,6):
            if k==2:
                self.box(p,0,0,1440,1000,self.pair('#FFF3E949','#FFFFFF00'),name='Carta')
                self.rule(p,300,27,1,946)
                self.rule(p,1136,27,1,946)
            elif k==5:
                self.box(p,0,0,1440,1000,self.pair('#FFF7EE61','#FFFFFF00'),name='Carta naturale')
                self.box(p,0,0,294,1000,self.pair('powder','#1E2D27'),name='Margine')
                self.rule(p,294,0,1,1000)
            else:
                self.box(p,0,0,284,1000,self.pair('powder',self.v(None,None,'#202B39',None,None,'#14223A')),name='Colonna filtri')
                self.box(p,284,0,1156,1000,self.pair('paper','powder'),name='Superficie di lettura')
                self.rule(p,284,0,1,1000)
                self.rule(p,1148 if k==3 else 1141,0,1,1000)
                if k==6:self.box(p,0,0,5,1000,'link',name='Margine di sezione')

    def brand(self,x,cy):
        q=self.frame(self.root,x,cy-20,236,40,'ZeroDayNews · marchio')
        k=self.k
        a=self.frame(q,0,2,36,36,'Scudo e radar',self.pair('ink','rose'),self.v(10,6,6,12,9,7))
        self.path(a,'M18 5 L28 9 L28 17 C28 23 24 28 18 30 C12 28 8 23 8 17 L8 9 Z','Scudo','none','#FFF9F5',1.65)
        self.dot(a,18,17,11.8,'none',self.pair('#F5D0C5','link'),1.4,name='Quadrante')
        self.path(a,'M18 17 L25 12','Raggio','none','#FFEEE3',1.55)
        self.dot(a,18,17,4.1,'#FF927A',name='Segnale')
        self.txt(q,47,20,'ZeroDayNews',self.v(24,27,22,24,23,23),7,'ink',189,ls=-1.05 if k!=2 else -1.2,font=2 if k==2 else 0)

    def header(self):
        k=self.k
        x,w=self.x,self.w
        cy=self.v(48,48,43,50,48,46)
        self.brand(self.left,cy)
        p=self.frame(self.root,x,0,w,self.ty,'Testata fissa · ricerca, risultati e stato')
        h=self.v(50,48,42,52,48,48)
        r=self.v(15,9,5,26,8,11)
        if k in (3,5):
            q=self.frame(p,0,cy-h/2,w,h,'Ricerca',self.pair('#FFF9F3C7','petal'),r,'hair',1,[frost(3)] if k==5 else [])
        else:q=self.surface(p,0,cy-h/2,w,h,'Ricerca',r,'search')
        self.icon(q,'search',25,h/2,22,'body',2.05)
        self.txt(q,47,h/2,'Cerca tra notizie, CVE e fonti…',self.v(15.5,16,15,16,16,15.5),4,'muted')
        self.box(q,w-42,h/2-12,25,24,'chipbg',self.v(6,5,4,8,4,5),'hair',1,name='Scorciatoia')
        self.txt(q,w-29.5,h/2,'/',14,5,'body',align='c',font=1)
        yy=self.ty-22
        mono=int(k==3)
        if k==6:
            self.icon(p,'list',10,yy,18,'link',2.2)
        a=self.txt(p,25 if k==6 else 2,yy,'176 notizie',self.v(14,15,13,14,14,14),6,'ink',font=mono)
        b=a+ (25 if k==6 else 2)
        self.txt(p,b+9,yy,'+ 2 Breaking',12.5,5,'muted',font=mono)
        a=self.txt(p,w-2,yy,'Aggiornato il 18 dic alle 14:31',13 if k!=3 else 12,5,'body',align='r',font=mono)
        self.rule(p,w-a-15,yy-6,1,12,self.tint('muted',.42))
        a=w-a-28-self.txt(p,w-a-28,yy,'Live',13,6,'live',align='r',font=mono)
        self.dot(p,a-11,yy,15,self.tint('live',.15))
        self.dot(p,a-11,yy,7,'live')
        # Comandi fissi sopra la timeline.
        t=self.frame(self.root,1152,cy-22,245,44,'Lingua e aspetto')
        rr=self.v(10,7,5,19,7,8)
        langs=self.frame(t,0,3,86,38,'Lingua','chipbg',rr,'hair')
        self.box(langs,3,3,40,32,self.pair('#FFFAF5D9','#FFFFFF24'),rr-3,name='Lingua corrente')
        self.txt(langs,23,19,'IT',13,7,'ink',align='c')
        self.txt(langs,64,19,'EN',13,5,'muted',align='c')
        self.rule(t,104,11,1,22)
        bt=self.frame(t,121,3,124,38,'Cambia tema',self.pair('#FFFFFF68','#FFFFFF0D'),rr,'hair')
        self.icon(bt,'sun' if self.i else 'moon',21,19,18,'ink')
        self.txt(bt,38,19,'Tema chiaro' if self.i else 'Tema scuro',12.5,6,'body',83)
        self.themes.append(bt)

    def sidebar(self):
        k=self.k
        x=self.left
        w=self.x-x-self.v(40,47,48,46,49,46)
        if k==4:self.surface(self.root,22,86,283,897,'Pannello filtri',28,'sidebar')
        base=self.frame(self.root,x,0,w+18,982,'Filtri · navigazione e preferenze')
        sr=self.v(10,7,6,19,6,7)
        y=self.v(91,91,84,102,91,88)
        a=self.frame(base,0,y,w,38,'Vista e filtri personali',self.pair(self.tint('rose',.46),'chipbg'),sr,'hair')
        sel=(w-39)/2
        self.box(a,3,3,sel+2,32,('pop' if k in (1,3,4,6) else self.pair('#FFF7F0','rose')),sr-3,name='Vista attiva')
        active='onpop' if k in (1,3,4,6) else 'ink'
        self.txt(a,sel/2+4,19,'Selezione',13,6,active,sel-4,'c')
        self.icon(a,'heart',sel+20,19,15,'body',2)
        self.txt(a,sel+32,19,'Preferiti',12.5,5,'body',sel-28)
        self.rule(a,w-38,10,1,18)
        self.icon(a,'filter',w-19,19,17,'body')
        y+=61
        self.txt(base,1,y,'178 su 206',13,6,'ink')
        self.icon(base,'bolt',w-118,y,14,'pulse',1.9,True)
        self.txt(base,w,y,'21 da non perdere',12.3,6,'pulse',109,'r')
        y+=36
        # I controlli rapidi restano sopra all'area a scorrimento.
        calendar=self.frame(base,0,y-18,w,36,'Periodo · sempre','soft',sr,'hair')
        self.icon(calendar,'calendar',18,18,17,'muted')
        self.txt(calendar,33,18,'Periodo',13.5,5,'body')
        self.txt(calendar,w-32,18,'Sempre',13,6,'ink',align='r')
        self.icon(calendar,'down',w-16,18,14,'body',2.2)
        for j,(label,val) in enumerate([('Mostra scartate',OUT),('Solo con PoC',POC)]):
            yy=y+40+j*32
            toggle=self.frame(base,0,yy-14,w,28,label)
            self.box(toggle,1,5,32,18,'toggle',9,name='Interruttore spento')
            self.dot(toggle,10,14,14,'#FFFDFC',fx=[shade('#15132035',1,3)],name='Cursore')
            b=self.txt(toggle,43,14,label,13.7,5,'ink')
            self.icon(toggle,'info',43+b+14,14,14,'muted')
            self.txt(toggle,w-1,14,str(val),12.5,5,'muted',align='r',font=int(k==3))
        y+=100
        self.rule(base,0,y-4,w)
        step=self.v(27,25,24,28,27,25)
        start=y+2
        category=19
        genre=category+step*10+38
        sources=genre+step*6+38
        n=int((915-start-sources)/step)
        height=sources+n*step+int(step/2)
        side=self.scroll(base,0,start,w,height,'Categorie, generi e fonti · scroll indipendente')
        rows=self.frame(side,0,0,w,sources+(len(SOURCECOUNT)+1)*step,'Tutti i filtri')
        for index,(key,title,top,labels) in enumerate([('cat','Categorie',category,DATA['categories']),('genre','Genere',genre,DATA['genres']),('source','Fonti',sources,[dict(id=t,label=SOURCES[t]) for t in sorted(SOURCECOUNT,key=lambda t:(-SOURCECOUNT[t],SOURCES[t]))])]):
            if index:self.rule(rows,0,top-20,w)
            is_source=key=='source'
            self.txt(rows,0,top,title.upper() if k!=4 else title,11.5 if k!=4 else 14,7,'muted' if k!=4 else 'ink',ls=.93 if k!=4 else -.25,font=int(k==3))
            self.txt(rows,w-23,top,'Per numero' if is_source else 'Tutte' if not index else 'Tutti',12,6,'link',align='r')
            self.icon(rows,'sort' if is_source else 'up',w-7,top,15,'muted',2)
            totals=FACETS[key]
            for i,row in enumerate(labels):
                yy=top+step*(i+1)
                name=row['label']
                f=self.frame(rows,0,yy-step/2,w,step,name)
                yy=step/2
                if k==4:
                    self.dot(f,8,yy,15,'pop',name='Selezionata')
                else:
                    self.box(f,1,yy-6.75,13.5,13.5,'pop' if k in (1,3,6) else 'mark',self.v(4,3,2,7,3,3),name='Selezionata')
                self.icon(f,'check',7.9,yy,11,'onpop',3.3)
                if not is_source and k not in (2,3):
                    self.icon(f,(CATIC if index==0 else GENIC)[i],32,yy,16,'body',1.75)
                    tx=47
                else:tx=25
                size=self.v(13.6,13.5,13.3,13.5,13.3,13.1)
                self.txt(f,tx,yy,name,size,5 if k in (1,3,4,6) else 4,'ink',w-tx-23)
                self.txt(f,w-1,yy,str(totals[row['id']]),12.5,5,'muted',align='r',font=int(k==3))
        self.overflow=None
        self.box(base,w+11,start+4,3,height-8,self.tint('muted',.11),1.5,name='Guida di scorrimento')
        self.box(base,w+11,start+4,3,round(height**2/(sources+(len(SOURCECOUNT)+1)*step)),self.tint('muted',.52),1.5,name='Posizione nei filtri')
        self.rule(base,0,935,w)
        self.icon(base,'info',9,960,17,'body')
        self.txt(base,24,960,'Come funziona',12.3,5,'body',100)
        self.icon(base,'gear',w-99,960,17,'body')
        self.txt(base,w,960,'Impostazioni',12.3,5,'body',86,'r')
    def timeline(self):
        k=self.k
        dense=k in (3,5)
        x=self.v(1146,1156,1165,1140,1146,1160)
        w=self.v(254,244,244,262,252,248)
        q=self.frame(self.root,x,self.ty,w,982-self.ty,'Timeline CVE · 21 ottobre – 18 dicembre 2026')
        self.icon(q,'ruler',10,14,22,'ink',2.1)
        self.txt(q,29,14,'Timeline CVE',self.v(17,19,16,17,16,17),6 if k in (2,5) else 7,'ink',170,font=2 if k==2 else 0)
        self.txt(q,w-1,14,'2026',12.5,5,'muted',align='r',font=1)
        if k in (2,3,5,6):self.rule(q,0,35,w)
        spine=w-3
        t0=55
        last=876-self.ty
        self.rule(q,spine-1,t0,1,last-t0,self.tint('muted',.36))
        # La lente dilata i giorni adiacenti al 17 e lascia continui i 59 giorni.
        gaps=[30,30,26,23,20,19,18,17,16,15,14,13] if k!=5 else [24,24,20,20,18,18,18,18,18,16,16,16]
        base=(last-t0-sum(gaps))/(len(DATES)-len(gaps)-1)
        detail=self.v(184,170,169,190,173,176)
        for i,d in enumerate(DATES):
            day=d.isoformat()
            count=COUNTS[day]
            values=CVES[day]
            sev=min((e[0] for e in values.values()),default=None)
            yy=round(t0+sum(gaps[:i])+max(0,i-len(gaps))*base)
            selected=day==FOCUS
            label=i in [0,2,3,4,7,8,len(DATES)-1] or d.day==1 or (d.weekday()==0 and i>13 and d.day not in (2,30,26,31)) or day=='2026-10-26'
            length=9 if d.weekday()!=0 else 15
            if label:length=17 if d.day!=1 else 19
            if sev!=None:length+=5
            if selected:length=spine-detail+1
            color=('s'+str(sev)) if sev!=None else self.tint('muted',.86 if count else .35)
            hh=4 if selected else 3 if sev!=None or i==0 else 1.8 if count or d.day==1 else 1
            self.box(q,spine-length,yy-hh/2,length,hh,color,hh/2 if k not in (3,5) else 0,name=f'{day} · {count} notizie · {len(values)} CVE')
            if selected:
                self.dot(q,spine-2,yy,7,'s0',name='Giorno attivo')
                self.dot(q,spine-2,yy,13,self.tint('s0',.18))
            if label and not selected:
                mn={10:'ott',11:'nov',12:'dic'}[d.month]
                s=f'{d.day} {mn}' if i==0 or d.day==1 or i==len(DATES)-1 else str(d.day)
                self.txt(q,spine-length-6,yy,s,11.3,6 if count else 5,'body' if count else 'muted',52,'r',font=1)
        yy=t0+gaps[0]-21
        height=last-yy-4
        if k in (1,4):
            card=self.frame(q,0,yy,detail,height,'Lente · giovedì 17 dicembre',self.pair('#FFF8F498','#FFFFFF09'),15 if k==1 else 22,'hair',.8)
        else:
            card=self.frame(q,0,yy,detail,height,'Lente · giovedì 17 dicembre')
        pad=12 if k in (1,4) else 1
        right=detail-pad
        self.txt(card,pad,21,'Gio 17 dicembre',self.v(15,18,14.5,15,15,15),6 if k==2 else 7,'ink',detail-2*pad,font=2 if k==2 else 0)
        self.txt(card,pad,44,'71 notizie  ·  21 CVE',12.6,5,'body')
        self.rule(card,pad,64,right-pad)
        if dense:
            self.txt(card,pad,84,'Identificativo',11.8,5,'muted',font=int(k==3))
            self.txt(card,right,84,'CVSS',11.5,6,'muted',align='r',font=1)
            y=99
            step=(height-y-3*34-2)/21
            for level in range(3):
                items=[r for r in CURRENT if r[1][0]==level]
                self.dot(card,pad+4,y+17,7,'s'+str(level))
                self.txt(card,pad+15,y+17,LABELS[level]+'  ·  '+str(len(items)),12.5,6,'s'+str(level)+'tx')
                y+=34
                for cve,(_,score) in items:
                    self.txt(card,pad,y+step/2,cve,12.4,6 if cve.endswith('131524') else 5,'body',128,font=1,ls=-.22)
                    self.txt(card,right,y+step/2,f'{score:.1f}',12.5,6,'s'+str(level)+'tx',align='r',font=1)
                    y+=step
        else:
            # Estratto per gravità: un codice per prodotto in ciascuna fascia.
            y=73
            step=(height-y-55-3*42)/7
            for level in range(3):
                items=[r for r in CURRENT if r[1][0]==level]
                col='s'+str(level)
                tx=col+'tx'
                self.box(card,pad,y+15,12,3,col,1.5,name='Gravità')
                self.txt(card,pad+19,y+16.5,LABELS[level]+'  ·  '+str(len(items)),12.5,7,tx)
                self.txt(card,right,y+16.5,'CVSS',10.7,6,'muted',align='r',font=1)
                y+=37
                products=set()
                for code,(_,score) in items:
                    label=PRODUCT[code.split('-')[-1]]
                    if label in products:continue
                    products.add(label)
                    cy=y+10
                    self.txt(card,pad,cy,label,13,6,'ink',right-pad-40)
                    if k in (1,4,6):
                        self.box(card,right-36,cy-10,36,20,self.tint(col,.12 if k!=6 else .19),self.v(6,0,0,10,0,4),name='CVSS')
                    self.txt(card,right-(18 if k!=2 else 0),cy,f'{score:.1f}',12,6,tx,align='c' if k!=2 else 'r',font=1)
                    self.txt(card,pad,cy+21,code,12,5,'body',right-pad,font=1)
                    y+=step
                    if len(products)==(3 if level==0 else 2):break
                y+=5
                if level!=2:self.rule(card,pad,y-3,right-pad)
            self.rule(card,pad,height-51,right-pad)
            self.txt(card,pad,height-26,'Tutte le 21 CVE',13,6,'link')
            self.icon(card,'go',right-9,height-26,17,'link',2.15)
        foot=903-self.ty
        self.rule(q,0,foot,w)
        self.txt(q,0,foot+22,'Gravità massima del giorno',12.5,6,'body')
        for n,label in enumerate(LABELS):
            xx=[0,68,124,188][n]
            self.box(q,xx,foot+48,12,3.5,'s'+str(n),1.75,name='Legenda · '+label)
            self.txt(q,xx+17,foot+49.5,label,11.8,5,'body')
    def mark(self,p,idx,x,y,s):
        # Pittogrammi interamente vettoriali.
        v=idx if idx in [18,73,3,4,5,0,1,2] else -1
        color={18:('#D7EBD9','#27483C'),73:('#EBE1F7','#453C5B'),3:('#123C86','#1C4E9E'),4:('#D9E7F5','#273E5D'),5:('#D6ECF5','#264555'),0:('#272429','#ECEAEF'),1:('#272429','#ECEAEF'),2:('#272429','#ECEAEF'),-1:('#563E4C','#634A60')}
        q=self.frame(p,x-s/2,y-s/2,s,s,'Simbolo · '+SOURCES[IT[idx]['source']],self.pair(*color[v]),s*(.5 if self.k==4 and v in [18,73,4,5] else .26))
        z=s/36
        if v==18:
            self.path(q,transform('M18 4 L30 11 L30 25 L18 32 L6 25 L6 11 Z',0,0,z),'Esagono','none',self.pair('#276C37','#B2E6AF'),1.8*z)
            self.txt(q,s/2,s/2,'JS',12.4*z,7,self.pair('#235E33','#D4F6D3'),align='c',ls=-.45*z)
        elif v==73:self.icon(q,'balance',s/2,s/2,s*.64,self.pair('#684488','#E1CEFF'),1.75)
        elif v==3:
            self.txt(q,15.5*z,17.5*z,'B',22*z,7,'#FFFFFF',align='c')
            self.dot(q,25.5*z,24*z,4*z,'#63C7FA')
        elif v==4:self.icon(q,'guard',s/2,s/2,s*.7,self.pair('#21466B','#ABD5FF'))
        elif v==5:
            for n,h in enumerate((5,11,17,10,5,10,17,11,5)):
                self.box(q,(5+n*3)*z,(18-h/2)*z,1.9*z,h*z,self.pair('#0A628B','#7AD4FF'),z,name='Cisco')
        elif v in (0,1,2):
            self.txt(q,s*.446,s*.488,'R',25*z,8,self.pair('#FFFFFF','#242530'),align='c',lh=s*.9)
            self.dot(q,28*z,25*z,5*z,self.pair('#FF9D51','#BC4F15'))
        else:self.icon(q,'news',s/2,s/2,s*.7,'#FFFFFF')

    def right_actions(self,p,i,x,y,stack=False,light=False):
        color='#FDDFDD' if light else 'muted'
        loved=i in (5,0)
        self.icon(p,'heart',x,y,18,('fav' if loved else color),1.85,loved)
        comment=self.icon(p,'chat',x if stack else x-34,y+stack if stack else y,17,color,1.9)
        # Il comando contiguo al cuore porta al commento su MacchinaZero.
        self.call('node.set',ids=[comment],props={'name':'Commenta su MZ'})

    def breaking(self,p,y,h):
        k=self.k
        w=self.w
        outer=self.frame(p,0,y,w,h,'Breaking · 2 notizie fuori dai filtri')
        if k in (1,2,4):
            q=self.surface(outer,0,0,w,h,'Breaking',self.v(16,10,0,25,0,0),'alert')
            self.box(q,0,0,w,h,gradient(self.pair(self.tint('petal',.34),'#FF857817'),self.pair('#FFE8EA00','#F3B1CF00'),a=(0,.2),b=(.6,.64)),self.v(16,10,0,25,0,0),name='Riflesso caldo')
        elif k==3:
            q=self.frame(outer,0,0,w,h,'Breaking',self.pair('#F5D0C58A','#263342'),5,'hair')
            self.box(q,0,0,3,h,'pulse',1.5,name='Avviso')
        elif k==5:
            q=outer
            c=self.tint('pulse',.68)
            self.path(q,f'M0 29 L0 15 Q0 11 4 11 L{w/2-104} 11 M{w/2+104} 11 L{w-4} 11 Q{w} 11 {w} 15 L{w} 29 M0 {h-18} L0 {h-4} Q0 {h} 4 {h} L{w-4} {h} Q{w} {h} {w} {h-4} L{w} {h-18}','Cornice','none',c,1.1)
        else:
            q=self.frame(outer,0,0,w,h,'Breaking · radar',gradient(self.pair('#17283F','#223855'),self.pair('#213A5D','#203B60'),'#295881',a=(.35,.9),b=(1,.12)),14,'#BFDFFF61',1,[glass(6),shade('#12284336',4,12,-4)],True)
            radar=self.frame(q,w-263,0,263,h,'Quadrante · emissione',clip=True)
            cx=162
            cy=86
            for r in (27,52,77,102,127,152):
                self.dot(radar,cx,cy,r*2,'none','#95D7FF28',1,name='Eco')
            self.path(radar,'M162 86 L52 -16 L100 -40 Z','Scansione',gradient('#96D3FF01','#96D3FF33'))
            self.path(radar,'M162 86 L52 -16 M162 -12 L162 200 M12 86 L276 86','Puntamento','none','#95D7FF33',1)
            for x1,y1 in ((162,86),(117,34),(68,153),(101,111)):
                self.dot(radar,x1,y1,14,'#B1DEFF24')
                self.dot(radar,x1,y1,5,'#A9DCFF')

        ink='#FFFCF6' if k==6 else 'ink'
        body='#E2EEFE' if k==6 else 'body'
        accent='#FFB6A8' if k==6 else 'pulse'
        link='#A9DBFF' if k==6 else 'link'
        left=self.v(19,19,16,22,17,20)
        cy=self.v(24,22,18,25,11,25)
        lead=w/2-87 if k==5 else left
        if k==6:
            self.box(q,left,cy-12,121,24,'#FFB6A8',5,name='Breaking')
            self.icon(q,'broadcast',left+15,cy,17,'#352336',2)
            self.txt(q,left+32,cy,'BREAKING',12.4,8,'#352336',ls=1)
        else:
            self.icon(q,'broadcast' if k!=3 else 'pulse',lead+10,cy,20,accent,2.1)
            self.txt(q,lead+28,cy,'BREAKING',13,7,accent,ls=1.35,font=int(k==3))
        self.txt(q,lead+(133 if k==6 else 119),cy,'da 18 ore',12.2,5,body,font=int(k==3))
        if k!=5:
            source_right=w-left-(319 if k==6 else 14)
            t=self.txt(q,source_right,cy,('Orari UTC   ·   ' if k==3 else '')+'17 dic   ·   The Hacker News',12.5,5,body,align='r',font=int(k==3))
            self.icon(q,'open',source_right+10,cy,12,body)
            if k==6:self.rule(q,left+209,cy-7,1,14,'#FFFFFF55')
            if k in (1,4):
                end=w-left-35-t
                self.path(q,f'M{lead+190} {cy} L{lead+214} {cy} L{lead+219} {cy-5} L{lead+225} {cy+7} L{lead+232} {cy-10} L{lead+239} {cy+4} L{lead+244} {cy} L{end:.1f} {cy}','Impulso','none',gradient(self.tint('pulse',.65),self.tint('pulse',.1),a=(0,0),b=(1,0)),1.25)
            elif k in (2,3):self.rule(q,left,cy+17,w-2*left,1,self.tint('pulse',.3))
        else:
            self.txt(q,16,32,'17 dic   ·   The Hacker News',12.5,5,'muted')
            self.icon(q,'open',194,32,13,'muted')
        sep=self.v(117,118,88,119,119,119)
        self.rule(q,left,sep,w-left*2,1,'#FFFFFF36' if k==6 else 'hair')
        for n,i in enumerate((18,73)):
            yy=self.v(62,63,51,63,57,63) if not n else self.v(141,145,106,144,146,145)
            tx=left
            if k in (1,4):
                self.mark(q,i,left+19,yy+12,38)
                tx+=52
            if k in (3,5):
                self.txt(q,left,yy,('19:48' if not n else '08:01') if k==3 else ('20:48' if not n else '09:01'),12.5,5,'muted',font=1)
                tx+=60
            headline=TITLES[i][0]
            if k==2 and n:headline='USA, violato il sistema di allerta della Giustizia'
            sz=self.v(19,24,16,19,18.5,19)
            self.txt(q,tx,yy,headline,sz,6 if k!=6 else 7,ink,w-tx-left-67,font=2 if k==2 else 0,ls=-.48 if k!=3 else -.28)
            sub=yy+self.v(30,31,22,30,31,30)
            if not n:
                self.icon(q,'pen',tx+8,sub,16,link,2)
                name='Nota' if k==3 else 'Osservatore'
                a=self.txt(q,tx+22,sub,name,13,6,link)
                self.txt(q,tx+32+a,sub,'Il rischio riguarda anche le API che elaborano dati da fonti esterne.',13.5 if k!=3 else 13,4,body,w-tx-a-130)
            else:
                self.icon(q,'story',tx+8,sub,16,link,2)
                a=self.txt(q,tx+22,sub,'La vicenda',13,6,link)
                self.txt(q,tx+31+a,sub,'NemesIIS  ·  6 notizie',13,5,body)
                self.icon(q,'next',tx+179+a,sub,13,link,2.3)
            self.right_actions(q,i,w-left-9,yy,False,k==6)

    def datebar(self,p,y,h,day):
        w=self.w
        k=self.k
        name='Venerdì 18 dicembre' if day==18 else 'Giovedì 17 dicembre'
        n=COUNTS[f'2026-12-{day}']
        text=f'{n} notizie'
        f=self.frame(p,0,y,w,h,name)
        cy=h/2+1
        if k==5:
            self.rule(f,0,cy,w/2-136)
            self.rule(f,w/2+136,cy,w/2-136)
            t=self.txt(f,w/2,cy,name+'   ·   '+text,14,6,'body',263,'c')
        elif k==2:
            self.rule(f,0,h-2,w,1.35,'ink')
            self.txt(f,0,cy+1,name,19,6,'ink',font=2,ls=-.35)
            self.txt(f,w-1,cy+1,text,12.5,5,'muted',align='r')
        else:
            start=2
            if k==4:
                self.icon(f,'calendar',13,cy,17,'body')
                start+=27
            if k==6:
                self.box(f,1,cy-7,4,14,'link',1.5,name='Giorno')
                start+=13
            a=self.txt(f,start,cy,name.upper() if k==3 else name,13 if k==3 else 14.5,6 if k==3 else 7,'ink',font=int(k==3),ls=.6 if k==3 else -.25)
            b=self.txt(f,start+a+10,cy,text,12.5,5,'muted',font=int(k==3))
            self.rule(f,start+a+b+24,cy,w-start-a-b-26,1)
    def metadata(self,q,i,x,y,extra=True,show_source=True):
        k=self.k
        row=IT[i]
        mono=int(k==3)
        fsize=12 if mono else 12.5
        if show_source:
            if k in (1,5,6):
                self.mark(q,i,x+8.5,y,17)
                x+=24
            a=self.txt(q,x,y,SOURCES[row['source']],fsize,6,'link',font=mono)
            self.icon(q,'open',x+a+9,y,11.5,'link',2.2)
            x+=a+26
            self.dot(q,x,y,3,self.tint('muted',.62))
            x+=10
        x+=self.txt(q,x,y,CATEGORIES[row['cat']],fsize,5,'muted',font=mono)
        if extra:
            if row.get('note'):
                x+=19
                self.icon(q,'pen',x+6,y,14,'link',2)
                x+=19+self.txt(q,x+19,y,'Nota',fsize,6,'link',font=mono)
            if row.get('story'):
                x+=19
                n=STORIES[row['story']]
                self.icon(q,'story',x+6,y,15,'link',2)
                x+=19+self.txt(q,x+19,y,f'La vicenda · {n} notizie',fsize,6,'link',font=mono)
        return x

    def cvebar(self,p,i,x,y,w):
        k=self.k
        rec=IT[i]
        code=rec['cve'][0]
        sev,score=CVES[rec['date']][code]
        color='s'+str(sev)
        tx=color+'tx'
        dense=k==3
        r=self.v(6,4,4,12,3,5)
        height=22 if dense else 24
        gap=self.v(10,11,9,10,10,10)
        lab='Critica  '+f'{score:.1f}'
        wt=89
        def piece(x,width,name,fill='none',edge='none'):
            return self.frame(p,x,y-height/2,width,height,name,fill,r,edge,.85)
        if k==6:
            q=piece(x,wt+12,'Gravità e punteggio',self.pair('#62339E','#C7AEFF'))
            self.txt(q,(wt+12)/2,height/2,lab,12,7,self.pair('#FFFFFF','#221638'),align='c')
            x+=wt+12+gap
        ext=len(rec['cve'])-1
        identifier=code+('   +1' if ext else '')
        ww=155 if ext else 123
        q=piece(x,ww,'Identificativo CVE',self.tint(color,.095) if k!=5 else 'none',self.tint(color,.28) if k!=5 else 'none')
        self.txt(q,ww/2,height/2,identifier,12.2,6,tx,ww-8,'c',font=1,ls=-.16)
        x+=ww+gap
        if k!=6:
            q=piece(x,wt,'Gravità e punteggio',self.tint(color,.13) if k!=5 else 'none')
            self.txt(q,wt/2,height/2,lab,12,6,tx,wt-4,'c')
            x+=wt+gap
        if rec['poc']['available']:
            q=piece(x,76,'PoC disponibili',self.tint('link',.1))
            self.icon(q,'bolt',13,height/2,14,'link',1.8,True)
            self.txt(q,25,height/2,'PoC ×'+str(rec['poc']['count']),12.2,6,'link')
            x+=76
        else:
            x+=self.txt(p,x+2,y,'PoC non rilevata',12.1,5,'muted')+3
        self.rule(p,x+15,y-7,1,14,self.tint('muted',.35))
        self.icon(p,'copy',x+36,y,16,'link',2.05)
        end=x+50+self.txt(p,x+50,y,'Copia prompt fix',12.5,6,'link',font=int(dense))
        if end>w:self.warnings.append(('azioni',i,end,w))

    def item(self,p,i,y,h):
        k=self.k
        w=self.w
        has=i in (4,5)
        title,summary=TITLES[i]
        if k in (2,3,4,5) and i in SHORT:title=SHORT[i]
        if i==4 and k in (2,4,5):title='CISA inserisce tre falle di Barracuda, Drupal e Ping Identity nel KEV'
        if i==3 and k in (2,4,5):title='Booking.com, dati dei clienti esposti da un fornitore' if k==2 else 'Booking.com, a rischio i documenti dei clienti dopo una violazione'
        name='Notizia · '+SOURCES[IT[i]['source']]+' · '+IT[i]['id']
        active=i==5
        if k in (1,4) or (active and k in (3,6)):
            q=self.surface(p,0,y,w,h,name,self.v(14,0,6,23,0,12),'card',active and k in (3,6))
            if active and k in (3,6):
                self.box(q,0,8,3.5,h-16,'s0',1.7,name='CVE in evidenza')
        else:
            q=self.frame(p,0,y,w,h,name)
            if i not in (2,3):self.rule(q,0,0,w)
        if k==3:
            tm=dt.datetime.fromtimestamp(IT[i]['added'],dt.timezone.utc)
            self.txt(q,10,20,tm.strftime('%H:%M')+' UTC' if tm.hour else '18 dic',12.5,5,'muted',font=1)
            self.txt(q,10,h-20,SOURCES[IT[i]['source']],11.8,6,'link',140,font=1,ls=-.3)
            self.rule(q,145,12,1,h-24)
            tx=161
            self.txt(q,tx,20,title,15.7,6,'ink',w-tx-73,ls=-.31)
            if has:self.cvebar(q,i,tx,h-20,w-70)
            else:self.metadata(q,i,tx,h-20,show_source=False)
            self.right_actions(q,i,w-15,h/2)
            return
        if k==5:
            self.txt(q,2,21,('18 dic' if i in (0,1,2) else '17 dic'),13,5,'muted')
            self.icon(q,'heart',20,49,17,'fav' if i in (5,0) else 'muted',1.85,i in (5,0))
            comment=self.icon(q,'chat',w-126,h-19,16,'muted')
            self.txt(q,w-6,h-19,'Commenta su MZ',12,5,'muted',112,'r')
            self.call('node.set',ids=[comment],props={'name':'Commenta su MZ'})
            tx=65
        elif k==4:
            tx=73
            self.mark(q,i,37,h/2,38)
            self.right_actions(q,i,w-27,24,h-46)
        else:
            tx=self.v(19,1,0,0,0,16 if active else 2)
            ax=w-self.v(24,12,0,0,0,23 if active else 12)
            self.right_actions(q,i,ax,23,(h-45 if k in (1,2) else False))
        sz=self.v(17,21,16,17.2,17.3,17.6)
        top=self.v(21,22,0,21,21,44 if not has else 48)
        weight=self.v(6,6,6,6,6,7)
        self.txt(q,tx,top,title,sz,weight,'ink',w-tx-(20 if k in (5,6) else 55),font=int(k==2)*2,ls=-.42 if k!=2 else -.55)
        if has:
            self.metadata(q,i,tx,top+(26 if k==2 else 24) if k!=6 else 21)
            self.cvebar(q,i,tx,h-23,w-46)
        else:
            self.txt(q,tx,top+(24 if k!=6 else 23),summary,self.v(13.8,14,13,13.8,14.4,13.7),4,'body',w-tx-42)
            self.metadata(q,i,tx,h-19 if k!=6 else 18)

    def feed(self):
        # Altezza della finestra in base al ritmo tipografico.
        bh=self.v(192,194,144,194,201,196)
        dh=self.v(44,48,38,44,48,46)
        first=self.v(86,86,64,87,87,83)
        nextday=self.v([90,98,98],[99,101,103],[66,66,66],[91,96,96],[100,100,100],[92,108,110])
        gap=self.v(7,0,0,8,0,0)
        vis=10 if self.k==3 else 6
        blocks=[]
        y=bh
        for n,it in enumerate(FEED):
            if n in (0,3):
                blocks.append(('date',y,dh,18 if not n else 17))
                y+=dh
            elif n!=vis:y+=gap
            if n==vis:
                end=y
                y+=24
            hh=first if n<3 or n>=6 else nextday[n-3]
            if n>=6 and self.k==3:hh=66
            blocks.append(('item',y,hh,it))
            y+=hh
        self.bottom=end+self.ty
        assert 955<=self.bottom<=985,self.bottom
        feed=self.scroll(self.root,self.x-8,self.ty-8,self.w+16,end+19,'Notizie · scorrimento indipendente')
        p=self.frame(feed,8,8,self.w,y+13,'Breaking e notizie per giorno')
        self.breaking(p,0,bh)
        for t,yy,hh,value in blocks:
            if t=='date':self.datebar(p,yy,hh,value)
            else:self.item(p,value,yy,hh)
        self.overflow=None

    def build(self):
        for i in range(2):
            self.start(i)
            self.back()
            self.header()
            self.sidebar()
            self.timeline()
            self.feed()
            print(f'V{self.k} {THEMES[i]}, {len(self.texts)} testi visibili, {len(self.warnings)} problemi',flush=True)
            assert not self.warnings,self.warnings
        group=self.call('variable.createCollection',name='ZeroDayNews · '+NAMES[self.k],modes=THEMES)['id']
        for i,top in enumerate(self.tops):
            self.call('variable.setMode',ids=[top],collection=group,mode=THEMES[i])
        for token,(day,night) in self.pal.items():
            tokenname={'ink':'Testo/Primario','body':'Testo/Corpo','muted':'Testo/Secondario','link':'Testo/Link','pop':'Azione/Fondo','onpop':'Azione/Testo','edge':'Vetro/Bordo','soft':'Controlli/Fondo','hair':'Base/Divisore','chipbg':'Base/Tinta','powder':'Base/Cipria','petal':'Base/Petalo','rose':'Base/Rosa','paper':'Base/Lettura','pulse':'Stati/Breaking','live':'Stati/Live','fav':'Stati/Preferito','toggle':'Controlli/Interruttore','mark':'Controlli/Spunta'}.get(token,token)
            if re.match('s[0-3]',token):tokenname='Gravità/'+LABELS[int(token[1])]+(' testo' if 'tx' in token else '')
            v=self.call('variable.create',collection=group,name=tokenname,type='color',values={'Chiaro':day,'Scuro':night})['id']
            for field in ('fill','stroke'):
                nodes=self.bindings[field,token]
                if nodes:self.call('variable.bind',ids=nodes,field=field,variable=v)
        for i,node in enumerate(self.themes):
            self.call('proto.interaction.add',id=node,dest=self.tops[1-i])
            action=self.call('node.get',id=node)['interactions'][0]['actions'][0]
            assert action==dict(type='navigate',dest=self.tops[1-i])
        self.call('proto.flow.add',start=self.tops[0],name=NAMES[self.k]+' · Tema')
        self.call('proto.settings',device='Custom size',width=1440,height=1000,background='#24242A')
        self.call('select.none')
        slug=NAMES[self.k].replace(' ','-').replace('à','a')
        path=ROOT/f'ZeroDayNews-V{self.k}-{slug}.figcraft'
        print(self.stats,self.call('file.saveAs',path=str(path)),flush=True)
        return path

    def contrast(self):
        # Controllo in memoria dopo il salvataggio, sui fondi renderizzati senza testo.
        from PIL import Image,ImageColor
        lut=[(x/255/12.92 if x/255<0.04045 else ((x/255+.055)/1.055)**2.4) for x in range(256)]
        def lum(rgb):
            r,g,b=rgb[:3]
            return .2126*lut[r]+.7152*lut[g]+.0722*lut[b]
        failed=[]
        for i,top in enumerate(self.tops):
            rows=[r for r in self.inks if r[0]==i]
            self.call('node.set',ids=[r[1] for r in rows],props=dict(visible=False))
            raw=self.call('file.export',ids=[top],format='png')['data']
            im=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
            checks=[]
            for _,node,rect,label,color,sz,w in rows:
                l,t,r,bot=rect
                fg=lum(ImageColor.getrgb(color))
                def ratio(bg):
                    return (max(bg,fg)+.05)/(min(bg,fg)+.05)
                low=min(ratio(lum(im.getpixel((x,y)))) for x in range(l+1,r,2) for y in range(t+1,bot,2))
                checks.append((low,label,color,rect))
                if low<4.5:failed.append((THEMES[i],round(low,2),label,color,rect))
            print('Contrasto minimo',self.k,THEMES[i],min(checks),flush=True)
        return failed

def check_native(path,info):
    # Verifica sulla struttura risalvata, inclusi i layer fuori dall’area iniziale.
    with zipfile.ZipFile(path) as z:
        doc=json.loads(z.read('document.json'))
    assert doc['format']=='figcraft' and not doc['imageIndex']
    nodes=doc['nodes']
    def descendants(n):
        node=nodes[str(n)]
        yield node
        for child in node.get('children',[]):yield from descendants(child)
    tops=info['pages'][0]['frames']
    for i,root in enumerate(tops):
        flat=list(descendants(root['id']))
        scrolling=[n for n in flat if n.get('overflow')=='vertical']
        assert len(scrolling)==2 and all(n.get('clip') for n in scrolling)
        for area in scrolling:
            content=nodes[str(area['children'][0])]
            assert content['height']>area['height']
        interactions=[a for n in flat for a in n.get('interactions',[])]
        assert len(interactions)==1
        assert interactions[0]['actions']==[dict(type='navigate',dest=tops[1-i]['id'])]
        assert sum(n['type']=='text' for n in flat)>200
        assert sum(n['type']=='vector' for n in flat)>100
        days=[n for n in flat if re.match(r'^2026-\d\d-\d\d ·',n['name'])]
        assert [n['name'][:10] for n in days]==[d.isoformat() for d in DATES]
        assert all(a['transform'][5]<b['transform'][5] for a,b in zip(days,days[1:]))
        assert len([n for n in flat if n['name'].startswith('Notizia ·')])==12

def generate(k):
    from PIL import Image
    s=Session()
    try:
        board=Board(k,s)
        path=board.build()
        failed=board.contrast()
    finally:s.close()
    info=json.loads(subprocess.check_output([CLI,'info',str(path),'--json','--automation-write-root',str(ROOT)]))
    assert len(info['pages'])==1 and info['pages'][0]['topLevel']==2
    assert [(f['type'],f['name'],f['width'],f['height']) for f in info['pages'][0]['frames']]==[('FRAME',name,1440,1000) for name in THEMES]
    assert info['images']==0 and not info['missingFonts']
    check_native(path,info)
    print(path.name,info['nodes'],'nodi',info['variables'],'variabili',flush=True)
    for theme in THEMES:
        png=ROOT/f'V{k}-{theme.lower()}.png'
        subprocess.run([CLI,'export',str(path),'-o',str(png),'--node',theme,'--scale','1','--automation-write-root',str(ROOT)],check=True)
        with Image.open(png) as im:
            assert im.size==(1440,1000) and im.format=='PNG'
            im.verify()
    return failed
if __name__=='__main__':
    issues={}
    for key in sys.argv[1:] or NAMES:
        n=int(str(key).upper().removeprefix('V'))
        errors=generate(n)
        if errors:issues[n]=errors
    assert not issues,issues
