"""ASTRA · ZeroDayNews S1–S4. Generazione nativa via FigCraft MCP e verifica a 1×."""
from pathlib import Path
import base64, collections, datetime as dt, io, json, math, re, subprocess, sys, zipfile
import xml.etree.ElementTree as ET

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
def frost(n=14): return dict(type='backgroundBlur',radius=n)
def glass(d=7): return dict(type='glass',frost=4,depth=d,refraction=.25,splay=0,lightAngle=-48,lightIntensity=.38,dispersion=.06)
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
    'heart': 'M12 20.8 L3.7 12.5 C-1.6 6.7 6.4 -.8 12 5.85 C17.6 -.8 25.6 6.7 20.3 12.5 Z',
    'search': 'M17 17 L21 21 M18.3 10.7 C18.3 20.9 3.1 20.9 3.1 10.7 C3.1 .6 18.3 .6 18.3 10.7 Z',
    'filter': 'M3 7 L7 7 M12 7 L21 7 M3 17 L12 17 M17 17 L21 17 M12 7 C12 10.4 7 10.4 7 7 C7 3.6 12 3.6 12 7 M17 17 C17 20.4 12 20.4 12 17 C12 13.6 17 13.6 17 17',
    'down': 'M6 9 L12 15 L18 9',
    'up': 'M6 15 L12 9 L18 15',
    'next': 'M9 5 L16 12 L9 19',
    'go': 'M3 12 L21 12 M14 5 L21 12 L14 19',
    'sun': 'M12 7.5 C18 7.5 18 16.5 12 16.5 C6 16.5 6 7.5 12 7.5 Z M12 1.5 L12 4 M12 20 L12 22.5 M1.5 12 L4 12 M20 12 L22.5 12 M4.5 4.5 L6.3 6.3 M17.7 17.7 L19.5 19.5 M4.5 19.5 L6.3 17.7 M17.7 6.3 L19.5 4.5',
    'moon': 'M21 14 C19 22 7 24 3.9 15.2 C1.7 9 5.4 3.4 11 2.8 C8.6 10 14 15.8 21 14 Z',
    'check': 'M4 12 L10 18 L20 6',
    'broadcast': 'M9 12 C9 8 15 8 15 12 C15 16 9 16 9 12 Z M7.3 7 Q3 12 7.3 17 M16.7 7 Q21 12 16.7 17 M4.5 4 Q-2 12 4.5 20 M19.5 4 Q26 12 19.5 20',
}
FONTS = ['Inter', 'IBM Plex Mono']
STYLES = {4:'Regular', 5:'Medium', 6:'SemiBold', 7:'Bold'}
NAMES = {1:'Linea', 2:'Bordo', 3:'Aria', 4:'Compatta'}
THEMES = ['Chiaro','Scuro']
MZ = [(path.attrib['d'], path.attrib['fill']) for path in ET.parse(
    ROOT.parents[1] / 'assets' / 'macchinazero.svg').getroot()]
assert len(MZ) == 6

# Istantanea ridotta del data.js del 18 dicembre 2026, ore 13:31 UTC.
# La rigenerazione non dipende dal feed in evoluzione.
FEED=[2, 0, 1, 3, 4, 5, 6, 7, 8, 9, 11, 12]
IT = {
    2: {'id': '11258c65', 'source': 'record', 'cat': 'policy'},
    0: {'id': '45172595', 'source': 'record', 'cat': 'breach'},
    1: {'id': 'a0a101b5', 'source': 'record', 'cat': 'breach'},
    3: {'id': '855d9ef8', 'source': 'hackread', 'cat': 'breach', 'story': 'booking'},
    4: {'id': '5369009e', 'source': 'securityaffairs', 'cat': 'identita', 'cve': ['CVE-2026-133146', 'CVE-2026-151754']},
    5: {'id': '8688e33e', 'source': 'theregister', 'cat': 'vulnerabilita', 'story': 'cisco', 'cve': ['CVE-2026-131524']},
    6: {'id': '0384ba7e', 'source': 'cyberscoop', 'cat': 'malware'},
    7: {'id': 'a9caa928', 'source': 'darkreading', 'cat': 'breach'},
    8: {'id': '5ff4667f', 'source': 'theregister', 'cat': 'malware', 'story': 'iis-nemesiis'},
    9: {'id': '8b3deeca', 'source': 'theregister', 'cat': 'malware', 'story': 'predator'},
    11: {'id': '77c7b07a', 'source': 'microsoft_security', 'cat': 'vulnerabilita'},
    12: {'id': '25df70bb', 'source': 'theregister', 'cat': 'ricerca', 'story': 'ai-attacks'},
    18: {'id': '8f87254c', 'source': 'thn', 'cat': 'vulnerabilita'},
    73: {'id': '7c351251', 'source': 'thn', 'cat': 'breach', 'story': 'iis-nemesiis'},
}
DATA={'categories': [{'id': 'vulnerabilita', 'label': 'Vulnerabilità'}, {'id': 'malware', 'label': 'Malware & Ransomware'},
                {'id': 'breach', 'label': 'Data breach'}, {'id': 'ricerca', 'label': 'Ricerca'}, {'id': 'difesa', 'label': 'Difesa'},
                {'id': 'cloud', 'label': 'Cloud & Infra'}, {'id': 'identita', 'label': 'Identità & Accessi'},
                {'id': 'policy', 'label': 'Policy & Privacy'}, {'id': 'ot', 'label': 'OT & ICS'}, {'id': 'altro', 'label': 'Altro'}],
 'genres': [{'id': 'media', 'label': 'Media'}, {'id': 'advisory', 'label': 'Advisory'}, {'id': 'ricerca', 'label': 'Ricerca'},
            {'id': 'threatintel', 'label': 'Threat Intel'}, {'id': 'strumenti', 'label': 'Strumenti'},
            {'id': 'analisi', 'label': 'Analisi'}]}
CATEGORIES={c['id']:c['label'] for c in DATA['categories']}
SOURCES = {'record':'The Record', 'hackread':'Hackread', 'securityaffairs':'Security Affairs',
           'theregister':'The Register', 'cyberscoop':'CyberScoop', 'darkreading':'Dark Reading',
           'microsoft_security':'Microsoft Security', 'thn':'The Hacker News'}
STORIES={'booking': 3, 'cisco': 6, 'iis-nemesiis': 6, 'predator': 6, 'ai-attacks': 6}
CATEGORY_COUNTS = {'breach': 16,
         'policy': 12,
         'identita': 6,
         'vulnerabilita': 58,
         'malware': 49,
         'ricerca': 11,
         'cloud': 4,
         'difesa': 9,
         'ot': 10,
         'altro': 3}
GENRE_COUNTS = {'media': 113, 'ricerca': 13, 'threatintel': 12, 'analisi': 12, 'advisory': 23, 'strumenti': 5}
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
# La prima voce è il livello più grave registrato in quella data.
# (livello, numero CVE distinte). Nel campione i giorni con CVE hanno almeno una critica.
DAYS = {'2026-12-17':(0,21), '2026-12-16':(0,14), '2026-12-15':(0,3),
        '2026-12-11':(0,3), '2026-12-10':(0,4), '2026-10-26':(0,2)}
FEATURED = [('Cisco ASA e FTD','CVE-2026-131524','10.0'),
            ('Tycon Systems','CVE-2026-149932','10.0'),
            ('Crebri ERP','CVE-2026-147536','9.8')]
DATES=[dt.date.fromisoformat(max(COUNTS))-dt.timedelta(days=i) for i in range((dt.date.fromisoformat(max(COUNTS))-dt.date.fromisoformat(min(COUNTS))).days+1)]
LABELS=['Critica','Alta','Media','Bassa']
FOCUS='2026-12-17'
assert len(DATES) == 59 and sum(COUNTS.values()) == 176
assert sum(CATEGORY_COUNTS.values()) == sum(GENRE_COUNTS.values()) == 178
# Testi italiani ridotti per la lettura nel feed. Il campione è comune ai due temi.
TITLES = {
    18: ('Node.js 26, falla critica nella funzione JSON.parse()', ''),
    73: ('USA, violato il sistema di allerta del Dipartimento di Giustizia', ''),
    2: ('Condannato un hacker per gli attacchi alle reti energetiche', 'Ha colpito impianti e hotel negli Stati Uniti e in Europa. La pena è di 100 mesi.'),
    0: ('Regno Unito, colpiti oltre 20 marchi in dieci giorni', 'Tra i dati a rischio ci sono indirizzi di casa e prescrizioni mediche.'),
    1: ('Criptovalute, rubati oltre 10 miliardi di dollari nel 2026', 'Chainalysis attribuisce gran parte delle perdite a gruppi nordcoreani.'),
    3: ('Booking.com, violati i sistemi di un fornitore', 'Sono a rischio i documenti d’identità dei clienti, inclusi i passaporti.'),
    4: ('CISA inserisce nel KEV tre falle di Barracuda, Drupal e Ping Identity', 'Le tre vulnerabilità risultano già sfruttate.'),
    5: ('Cisco, già sotto attacco i firewall ASA e FTD', 'La falla può consentire il controllo completo del dispositivo.'),
    6: ('Attacchi a gas e petrolio, condanna a 100 mesi per un cittadino russo', 'La sentenza riguarda attacchi negli Stati Uniti e in Europa.'),
    7: ('Abbott, violati i dati di oltre 14 milioni di persone', 'L’azienda affronta due incidenti in divisioni diverse.'),
    8: ('Anche il gruppo Inception usa ARTEX', 'Unit 42 ha osservato l’uso del software in una campagna di estorsione.'),
    9: ('WeChat, secondo i ricercatori Candiru ha usato l’IA per lo spyware', 'La ricerca riguarda un attacco che non richiede interazioni.'),
    11: ('Microsoft analizza un problema di memoria nel kernel Linux', 'Lo studio riguarda il server SMB del kernel.'),
    12: ('Un test con l’IA ricostruisce il PIN dai movimenti del pollice', 'La prova ha coinvolto un piccolo numero di video.'),
}
assert TITLES.keys() == IT.keys()

PALETTE = {
    'powder': ('#F5D0C5','#251E2C'), 'petal': ('#F0C5B8','#322938'),
    'rose': ('#E8B5A5','#4C394F'), 'ink': ('#301F2D','#FBF2F9'),
    'body': ('#4C3841','#E2D6E4'), 'muted': ('#6A4D54','#C7B6C9'),
    'link': ('#803452','#F4BDD6'), 'hair': ('#67304230','#EAD8F02B'),
    'live': ('#005E46','#6FE2B4'), 'pulse': ('#A3223C','#FF9CA9'),
    'toggle': ('#82646B','#8F8095'), 'fav': ('#AE2B4E','#FF95AC'),
    's0': ('#7644BE','#BD9AFF'), 's1': ('#C33551','#FF8291'),
    's2': ('#AF500D','#FFAA60'), 's3': ('#906600','#E8CA60'),
    's0tx': ('#5E3295','#CFB4FF'),
    'mzBody': ('#E5F4EB','#1D3438'), 'mzInk': ('#15312E','#DAFFF1'),
    'mzEdge': ('#147566','#78D4BD'), 'mzStep': ('#53988A','#427E76'),
}

class Board:

    def __init__(self,k,s):
        self.k=k
        self.inks=[]
        self.badges=collections.defaultdict(list)
        self.overflow=None
        self.call=s.call
        self.pal=PALETTE
        self.bindings=collections.defaultdict(list)
        self.abs={}
        self.tops=[]
        self.themes=[]
        self.stats=collections.Counter()
        self.warnings=[]
        self.texts=[]
        self.call('file.new',name='ZeroDayNews · '+NAMES[k])
        pg=self.call('page.list')[0]['id']
        self.call('page.rename',id=pg,name="S"+str(k)+' · '+NAMES[k])
        self.call('page.setBackground',id=pg,color='#6B696D')

    def start(self,i):
        self.i=i
        self.root=self.call('frame.create',name=THEMES[i],x=1560*i,y=0,width=1440,height=1000,props=dict(fill=self.c('powder'),clip=True))['id']
        self.tops.append(self.root)
        self.bindings['fill','powder'].append(self.root)
        self.abs[self.root]=0,0,1440,1000,THEMES[i]
        self.texts=[]
        self.below=[]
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
            if b>=end:
                for l,t,r,bot,other in self.below:
                    if min(a+tw,r)>max(a,l) and min(b+th,bot)>max(b,t):
                        self.warnings.append(('fuori vista',other,ss))
                self.below.append((a,b,a+tw,b+th,ss))
                return tw
            if b+th>end+.1 or b<start-.1: self.warnings.append(('scroll',ss,b,b+th,end))
        for l,t,r,bot,other in self.texts:
            if min(a+tw,r)-max(a,l)>0 and min(b+th,bot)-max(b,t)>0:
                self.warnings.append(('collisione',other,ss))
        if a<0 or b<0 or a+tw>1440 or b+th>1000: self.warnings.append(('frame',ss))
        self.texts.append((a,b,a+tw,b+th,ss))
        self.inks.append((self.i,n,(math.floor(a),math.floor(b),math.ceil(a+tw),math.ceil(b+th)),ss,self.c(color)))
        return tw

    def scroll(self,p,x,y,w,h,label):
        f=self.create('frame',p,x,y,label,'none',w,h,clip=True,overflow='vertical')
        self.overflow=(self.abs[f][1],self.abs[f][1]+h)
        return f

    def v(self,*args):return args[self.k-1]

    def pane(self,p,x,y,w,h,label,r,active=False):
        # Una sola superficie con il bordo a luce radente, senza ombre portate.
        if self.i:
            fill = ['#5946589F','#3C3243AD'] if active else ['#58455673','#44374961']
            edge = ['#FFF4FF5C','#FFEDF01D','#F8E8FF39']
        else:
            fill = ['#FFFDFAAD','#FFF9F571'] if active else ['#FFFCFA87','#FFF8F45A']
            edge = ['#FFFFFFFA','#FFFDFB70','#FFFDF8D6']
        return self.frame(p,x,y,w,h,label,gradient(*fill,b=(.72,.92)),r,
                          gradient(*edge,b=(.14,.98)),1.15 if active else 1,
                          [glass(4),frost(7)] if active else None)

    def back(self):
        self.left=44
        self.x=312
        self.w=794
        self.inset=self.v(22,22,25,20)
        self.cy=self.v(54,52,60,46)
        self.status=self.v(111,107,122,91)
        self.ty=self.v(139,131,156,111)
        # Una sola luce ampia, condivisa da tutte le colonne.
        base=gradient(self.c('petal'),self.c('powder'),self.tint('rose',.46),a=(.08,.04),b=(.94,1))
        self.box(self.root,0,0,1440,1000,base,name='Cipria e prugna')
        light=self.pair('#FFF9F2A5','#995B7F45')
        self.box(self.root,0,0,1440,1000,gradient(light,opacity(light,0),a=(.40,.17),b=(.93,.92),radial=True),name='Luce diffusa')

    def brand(self):
        p=self.frame(self.root,self.left,self.cy-20,238,40,'ZeroDayNews · marchio')
        a=self.frame(p,0,2,36,36,'Scudo e radar',self.pair('ink','rose'),12)
        self.path(a,'M18 5 L28 9 L28 17 C28 23 24 28 18 30 C12 28 8 23 8 17 L8 9 Z','Scudo','none','#FFF9F5',1.65)
        self.dot(a,18,17,11.8,'none',self.pair('powder','link'),1.4,name='Quadrante')
        self.path(a,'M18 17 L25 12','Raggio','none','#FFEEE3',1.55)
        self.dot(a,18,17,4.1,'#FF927A',name='Segnale')
        self.txt(p,47,20,'ZeroDayNews',24,7,ls=-1.05)

    def header(self):
        self.brand()
        cy,w,pad = self.cy,self.w,self.inset
        p=self.frame(self.root,self.x,0,w,self.ty,'Ricerca e aggiornamento · fissi')
        h=self.v(50,50,54,44)
        if self.k==1:
            s=self.frame(p,0,cy-h/2,w,h,'Ricerca lineare')
            self.rule(s,pad,h-1,w-pad*2,1,self.tint('body',.40))
        else:
            s=self.pane(p,0,cy-h/2,w,h,'Ricerca',h/2 if self.k!=4 else 15,True)
        ix=pad+10 if self.k==1 else 26
        self.icon(s,'search',ix,h/2,22,'body',2.05)
        self.txt(s,ix+22,h/2,'Cerca tra notizie, CVE e fonti…',16.5,4,'muted')
        shortcut=w-pad-(11 if self.k==1 else 5)
        self.box(s,shortcut-12,h/2-11,24,22,'none',6,self.tint('body',.23),1,name='Scorciatoia')
        self.txt(s,shortcut,h/2,'/',13,5,'body',align='c',font=1)
        y=self.status
        a=self.txt(p,pad,y,'178 notizie',16,6)
        self.txt(p,pad+a+8,y+.5,'su 206',14,4,'muted')
        a=self.txt(p,w-pad,y,'Aggiornato il 18 dic alle 14:31',13.5,4,'body',align='r')
        a=w-pad-a-18
        b=self.txt(p,a,y,'Live',13.5,6,'live',align='r')
        self.dot(p,a-b-10,y,7.5,'live',name='Aggiornamento attivo')

        tools=self.frame(self.root,1146,cy-21,250,42,'Lingua e aspetto')
        self.txt(tools,17,21,'IT',14,7,'ink',align='c')
        self.txt(tools,59,21,'EN',14,4,'muted',align='c')
        self.rule(tools,101,12,1,18)
        t=self.frame(tools,128,0,122,42,'Cambia tema')
        self.icon(t,'sun' if self.i else 'moon',16,21,19)
        self.txt(t,35,21,'Tema chiaro' if self.i else 'Tema scuro',14,5,'body',86)
        self.themes.append(t)

    def sidebar(self):
        w=226
        p=self.frame(self.root,self.left,0,w,1000,'Selezione e filtri')
        cy=self.status
        a=self.txt(p,0,cy,'Selezione',15.5,6,'link')
        self.txt(p,101,cy,'Preferiti',15.5,5,'body')
        self.icon(p,'filter',w-10,cy,20,'body',1.8)
        self.rule(p,0,cy+22,w)
        self.rule(p,0,cy+21.5,a,2,'link')
        dy=self.v(41,40,47,34)
        top=cy+self.v(54,54,62,47)
        self.txt(p,0,top,'21 da non perdere',14,6,'link')
        self.icon(p,'go',w-10,top,17,'link')
        for n,title in enumerate(('Periodo','Mostra scartate','Solo con PoC'),1):
            y=top+dy*n
            self.txt(p,0,y,title,14.5,4,'body')
            if n==1:
                self.txt(p,w-21,y,'Sempre',14,5,'body',align='r')
                self.icon(p,'down',w-7,y,15,'body',2)
            else:
                self.box(p,w-32,y-9,32,18,'toggle',9,name=title+' · spento')
                self.dot(p,w-23,y,14,'#FFFFFF',name='Interruttore')
        def group(y,label,value,opened):
            self.rule(p,0,y-self.v(28,27,32,21),w)
            self.txt(p,0,y,label,15,6)
            self.txt(p,w-21,y,value,13,5,'muted',align='r')
            self.icon(p,'up' if opened else 'down',w-7,y,15,'body',2)
        def choices(y,items,counts,step):
            for entry in items:
                y+=step
                self.icon(p,'check',7,y,14,'link',2.55)
                self.txt(p,24,y,entry['label'],self.v(14,14,14.5,13.8),4,'body',177)
                self.txt(p,w,y,str(counts[entry['id']]),12.5,4,'muted',align='r')
            return y

        y=top+3*dy+self.v(62,60,70,44)
        group(y,'Categorie','Tutte',True)
        count=6 if self.k==3 else 10
        y=choices(y+5,DATA['categories'][:count],CATEGORY_COUNTS,self.v(35,34,41,27))
        if count<10:
            y+=41
            self.txt(p,24,y,'Altre 4 categorie',14,5,'link')
            self.icon(p,'down',w-7,y,15,'link')
        y+=self.v(60,58,68,44)
        group(y,'Genere','Tutti',self.k==4)
        if self.k==4:
            y=choices(y+4,DATA['genres'],GENRE_COUNTS,26)
        y+=self.v(56,54,64,44)
        group(y,'Fonti','Tutte',False)
        self.rule(p,0,y+self.v(28,27,32,21),w)
        self.txt(p,0,948,'Come funziona',13,5,'body')
        self.txt(p,w,948,'Impostazioni',13,5,'body',align='r')
    def timeline(self):
        w=250
        q=self.frame(self.root,1146,0,w,1000,'Timeline CVE · dal 18 dicembre al 21 ottobre')
        self.txt(q,0,self.status,'Timeline CVE',16,6)
        self.txt(q,w,self.status,'2026',13,5,'muted',align='r')
        rail=w-4
        first=self.status+self.v(47,45,51,43)
        last=898
        self.rule(q,rail-.5,first,1,last-first,self.tint('muted',.32))
        gaps=[36,32,28,25,23,21,20,19,18,17,16,15]
        step=(last-first-sum(gaps))/(len(DATES)-len(gaps)-1)
        panel=self.k in (2,3)
        wide=self.k in (1,2)
        width=self.v(184,198,193,181)
        for i,date in enumerate(DATES):
            day=date.isoformat()
            y=round(first+sum(gaps[:i])+max(0,i-len(gaps))*step)
            selected=day==FOCUS
            count=COUNTS[day]
            severity,n=DAYS.get(day,(None,0))
            month={10:'ott',11:'nov',12:'dic'}[date.month]
            main=i in (0,len(DATES)-1) or date.day==1
            # Lo spazio accanto a CVSS resta riservato ai punteggi.
            label=main or (self.k!=3 and day in ('2026-11-23','2026-11-09','2026-10-26'))
            length=17 if main else (13 if date.weekday()==0 else 8)
            color=self.tint('muted',.76 if count else .29)
            thick=2 if count else 1
            if severity is not None:
                color=f's{severity}'
                length=20
                thick=3
            if selected:
                length=rail-width+(0 if panel else 24)
            self.box(q,rail-length,y-thick/2,length,thick,color,thick/2,
                     name=f'{day} · {count} notizie · {n} CVE')
            if selected:
                self.dot(q,rail,y,8,'s0',name='17 dicembre · giorno attivo')
            if label:
                txt=f'{date.day} {month}' if main else str(date.day)
                self.txt(q,rail-max(length,14)-8,y,txt,12,5,'body' if i==0 else 'muted',45,'r')

        # L'intestazione del dettaglio è centrata sulla tacca attiva.
        pad=14 if panel else 0
        h=self.v(278,288,220,203)
        y=first+gaps[0]-24
        label='17 dicembre · CVE in evidenza'
        d=self.pane(q,0,y,width,h,label,19,True) if panel else self.frame(q,0,y,width,h,label)
        right=width-pad
        self.txt(d,pad,24,'Gio 17 dicembre',16,6,'ink',155)
        self.txt(d,pad,49,'71 notizie',13,4,'muted')
        self.txt(d,pad,82,'Critiche',12.5,6,'s0tx')
        self.txt(d,right,82,'CVSS',11.5,5,'muted',align='r',ls=.25)
        for j,(product,code,score) in enumerate(FEATURED):
            cy=111+j*50 if wide else 109+j*(27 if panel else 24)
            if wide:
                self.txt(d,pad,cy,product,13.4,6,'ink',right-pad-39)
            self.txt(d,pad,cy+18 if wide else cy,code,12.2,5,'muted' if wide else 'body',125,font=1)
            self.txt(d,right,cy,score,13,6,'s0tx',align='r',font=1)
        bottom=h-22 if panel else h-12
        self.txt(d,pad,bottom,'Tutte le 21 CVE',13.5,6,'link')
        self.icon(d,'go',right-9,bottom,17,'link',2)
        for j,x in enumerate((0,72,129,195)):
            self.box(q,x,947,11,3,'s'+str(j),1.5,name='Gravità massima · '+LABELS[j])
            self.txt(q,x+16,948.5,LABELS[j],12,5,'body')

    def mz(self,p,x,y):
        # Contorno e ombra a gradino solidi. Le sei tinte dell'SVG restano tracciati separati.
        w,h=134,26
        px,py,*_=self.abs[p]
        xmin,ymin=px+x,py+y
        assert 0<=xmin<xmin+w+2<=1440 and self.overflow[0]<=ymin<ymin+h+2<=self.overflow[1]
        assert int(xmin)==xmin and int(ymin)==ymin
        self.badges[self.i].append((int(xmin)+6,int(ymin)+5))
        self.box(p,x+2,y+2,w,h,'mzStep',name='Ombra pixel')
        key=self.frame(p,x,y,w,h,'Macchina Zero · commenta','mzBody',0,'mzEdge')
        for d,color in MZ:
            self.create('vector',key,6,5,'Macchina Zero · '+color,color,other=dict(path=d))
        self.txt(key,29,13,'COMMENTA SU MZ',11.5,7,'mzInk',w-34,ls=.15,font=1)
    def breaking(self,p,h):
        w,pad=self.w,self.inset
        q=self.frame(p,0,0,w,h,'Breaking · 17 dicembre')
        base=self.v(16,15,16,13)
        self.icon(q,'broadcast',pad+9,base,19,'pulse',2.2)
        self.txt(q,pad+26,base,'BREAKING',12.5,7,'pulse',ls=1.2)
        self.txt(q,pad+122,base,'The Hacker News   ·   17 dic',13,4,'muted')
        for n,i in enumerate((18,73)):
            y=base+self.v(36,33,42,30)+n*self.v(36,32,41,29)
            self.txt(q,pad,y,TITLES[i][0],self.v(18.5,18,19.5,17),6,'ink',w-2*pad-139)
            self.txt(q,w-pad-20,y,'Osservatore' if n==0 else 'La vicenda · 6',13,5,'link',115,'r')
            self.icon(q,'next',w-pad-6,y,14,'link',2)

    def datebar(self,p,y,h,day):
        pad=self.inset
        cy=y+h/2
        label='Venerdì 18 dicembre' if day==18 else 'Giovedì 17 dicembre'
        n=COUNTS[f'2026-12-{day}']
        end=pad+self.txt(p,pad,cy,label,self.v(16,15.5,16.5,15),7,'ink')
        end+=13+self.txt(p,end+13,cy+.5,f'{n} notizie',13,4,'muted')
        self.rule(p,end+20,cy,self.w-pad-end-20)

    def metadata(self,q,i,y):
        pad=self.inset
        item=IT[i]
        source=SOURCES[item['source']]
        size=self.v(13.5,13,14,13)
        end=pad+self.txt(q,pad,y,source,size,6,'link')
        if 'cve' in item:
            ident=item['cve'][0]+('  +1' if i==4 else '')
            score='9.5' if i==4 else '10.0'
            detail='PoC non rilevata' if i==4 else '3 PoC'
            end+=20+self.txt(q,end+20,y,ident,12.5,5,'body',font=1)
            end+=14+self.txt(q,end+14,y,'Critica '+score,size,6,'s0tx')
            end+=20+self.txt(q,end+20,y,detail,size,4,'muted')
            self.txt(q,self.w-pad,y,'Copia prompt fix',size,5,'link',align='r')
            return
        detail=CATEGORIES[item['cat']]
        if 'story' in item and self.k!=3:
            detail+=f"    ·    La vicenda ({STORIES[item['story']]})"
        self.txt(q,end+11,y,'·   '+detail,size,4,'muted')
        if i in (2,3):
            self.mz(q,self.w-pad-136,round(y-13))

    def item(self,p,i,y,h):
        pad=self.inset
        title,summary=TITLES[i]
        name='Notizia · '+IT[i]['id']+' · '+title
        if self.k==2 or (i==2 and self.k!=3):
            q=self.pane(p,0,y,self.w,h,name,self.v(21,21,24,16),self.k!=2)
        else:
            q=self.frame(p,0,y,self.w,h,name)
        ty=h/2-self.v(28,26,34,13)
        my=h/2+self.v(29,26,35,13)
        saved=i==0
        self.txt(q,pad,ty,title,self.v(19.5,18.5,21.5,17.5),6,'ink',self.w-2*pad-32)
        if saved:
            self.icon(q,'heart',self.w-pad-10,ty,18,'fav',1.8,True)
        if self.k!=4:
            self.txt(q,pad,h/2,summary,self.v(15,14.5,16,14),4,'body',self.w-2*pad)
        self.metadata(q,i,my)
        if self.k==1 and i not in (2,1,12):
            self.rule(q,pad,h-1,self.w-2*pad)

    def feed(self):
        bh=self.v(110,100,123,89)
        dh=self.v(61,48,75,43)
        height=self.v(118,100,136,76)
        gap=self.v(0,10,0,0)
        visible=self.v(5,6,4,9)
        y=bh
        blocks=[]
        for j,i in enumerate(FEED):
            if j in (0,3):
                blocks.append(('date',y,18 if not j else 17))
                y+=dh
            elif j!=visible:
                y+=gap
            if j==visible:
                end=y
                y+=24
            blocks.append(('item',y,i))
            y+=height
        assert 950 <= self.ty+end <= 980, self.ty+end
        viewport=self.scroll(self.root,self.x-6,self.ty-4,self.w+12,end+10,'Notizie · scorrimento verticale')
        p=self.frame(viewport,6,4,self.w,y+24,'Notizie in ordine cronologico')
        self.breaking(p,bh)
        for t,y,value in blocks:
            if t=='date':self.datebar(p,y,dh,value)
            else:self.item(p,value,y,height)
        self.overflow=None

    def build(self):
        for i in range(2):
            self.start(i)
            self.back()
            self.header()
            self.sidebar()
            self.timeline()
            self.feed()
            print(f'S{self.k} {THEMES[i]}, {len(self.texts)} testi visibili, {len(self.warnings)} problemi',flush=True)
            assert not self.warnings,self.warnings
        group=self.call('variable.createCollection',name='ZeroDayNews · '+NAMES[self.k],modes=THEMES)['id']
        for i,top in enumerate(self.tops):
            self.call('variable.setMode',ids=[top],collection=group,mode=THEMES[i])
        for token,(day,night) in self.pal.items():
            tokenname={'ink':'Testo/Primario','body':'Testo/Corpo','muted':'Testo/Secondario',
                       'link':'Testo/Link','hair':'Base/Divisore','powder':'Base/Cipria',
                       'petal':'Base/Petalo','rose':'Base/Rosa','pulse':'Stati/Breaking',
                       'live':'Stati/Live','fav':'Stati/Preferito','toggle':'Controlli/Interruttore',
                       'mzBody':'MZ/Fondo','mzEdge':'MZ/Bordo','mzInk':'MZ/Testo','mzStep':'MZ/Ombra'}[token] if not token.startswith('s') else token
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
        slug=NAMES[self.k]
        path=ROOT/f'ZeroDayNews-S{self.k}-{slug}.figcraft'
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
            for _,node,rect,label,color in rows:
                l,t,r,bot=rect
                fg=lum(ImageColor.getrgb(color))
                def ratio(bg):
                    return (max(bg,fg)+.05)/(min(bg,fg)+.05)
                low=min(ratio(lum(im.getpixel((x,y)))) for x in range(l,r) for y in range(t,bot))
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
        assert len(scrolling)==1 and all(n.get('clip') for n in scrolling)
        for area in scrolling:
            content=nodes[str(area['children'][0])]
            assert content['height']>area['height']
        interactions=[a for n in flat for a in n.get('interactions',[])]
        assert len(interactions)==1
        assert interactions[0]['actions']==[dict(type='navigate',dest=tops[1-i]['id'])]
        buttons=[n for n in flat if n['name']=='Macchina Zero · commenta']
        assert len(buttons)==2
        assert len({button['parent'] for button in buttons})==2
        for button in buttons:
            assert not any(button['corners']['radii'])
            assert nodes[str(button['parent'])]['name'].startswith('Notizia ·')
            layers=[nodes[str(c)] for c in button['children']]
            assert [n['type'] for n in layers]==['vector']*6+['text']
            assert layers[-1]['characters']=='COMMENTA SU MZ' and not button.get('effects')
            assert layers[-1]['style']['font_family']=='IBM Plex Mono'
        detail,=[n for n in flat if n['name']=='17 dicembre · CVE in evidenza']
        cves=[n['characters'] for n in descendants(detail['id']) if n.get('characters','').startswith('CVE-')]
        assert cves==[r[1] for r in FEATURED]
        assert any(n.get('characters')=='Tutte le 21 CVE' for n in descendants(detail['id']))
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
    for index,theme in enumerate(THEMES):
        png=ROOT/f'S{k}-{theme.lower()}.png'
        subprocess.run([CLI,'export',str(path),'-o',str(png),'--node',theme,'--scale','1','--automation-write-root',str(ROOT)],check=True)
        with Image.open(png) as im:
            assert im.size==(1440,1000) and im.format=='PNG'
            im.verify()
        with Image.open(png) as im:
            from PIL import ImageColor
            rgb=im.convert('RGB')
            # Verifica dei sei colori pieni dell'icona 16 × 16 nelle due righe visibili.
            assert len(board.badges[index])==2
            for x,y in board.badges[index]:
                colors=collections.Counter(rgb.getpixel((x+i,y+j)) for i in range(16) for j in range(16))
                assert [colors[ImageColor.getrgb(c)] for _,c in MZ]==[60,27,102,43,18,2]
    return failed
if __name__=='__main__':
    issues={}
    for key in sys.argv[1:] or NAMES:
        n=int(str(key).upper().removeprefix('S'))
        errors=generate(n)
        if errors:issues[n]=errors
    assert not issues,issues
