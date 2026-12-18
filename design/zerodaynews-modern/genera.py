#!/usr/bin/env python3
"""ASTRA · tre viste native di ZeroDayNews, riproducibili tramite FigCraft MCP."""
import collections
import itertools
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parent
SITE = ROOT.parent.parent
CLI = 'figcraft-cli'
LIMIT = ['--automation-write-root', str(ROOT)]
TITLES = {1: 'Quotidiano', 2: 'Advisory', 3: 'Reader'}
THEMES = ['Chiaro', 'Scuro']
SANS, PLEX, MONO, SERIF = 'Inter', 'IBM Plex Sans', 'IBM Plex Mono', 'Source Serif 4'
FACES = {4: 'Regular', 5: 'Medium', 6: 'SemiBold', 7: 'Bold', 8: 'ExtraBold'}
MZ = [(n.get('d'), n.get('fill')) for n in ET.parse(SITE/'assets/macchinazero.svg').getroot()]
assert len(MZ) == 6

# Fotografia del 18 dicembre negli screenshot, compresi i conteggi della selezione.
CATS = [
    ('vuln', 'Vulnerabilità', 58), ('malware', 'Malware', 49), ('breach', 'Data breach', 16),
    ('ricerca', 'Ricerca', 11), ('difesa', 'Difesa', 9), ('cloud', 'Cloud & Infra', 4),
    ('identita', 'Identità e accessi', 6), ('policy', 'Policy e privacy', 12),
    ('ot', 'OT & ICS', 10), ('altro', 'Altro', 3)
]
assert sum(x[2] for x in CATS) == 178
# Valori del campione locale. Tenuti nel generatore anche quando viene sostituito data.js.
SAMPLE = ['10.0', '10.0', '10.0', '9.8', '9.8', '9.8', '9.5', '9.4', '9.2', '8.7', '8.3', '5.3']
SCORES = dict(zip(['131524', '149932', '149933', '142383', '147536', '134911',
                   '133146', '147761', '151754', '134906', '147700', '154269'], SAMPLE))
LEVELS = ['crit', 'alta', 'media', 'bassa']
LABELS = ['Critica', 'Alta', 'Media', 'Bassa']
# Numero di identificativi distinti per severità nel giorno (anche i giorni vuoti).
DAYS = {18: (), 17: (12, 7, 2), 16: (9, 4, 1), 15: (3,), 14: (), 13: (), 12: (),
        11: (1, 2), 10: (1, 2, 1), 9: (), 8: (), 7: (), 6: (), 5: (), 4: ()}

def severity(num):
    score = float(SCORES[num])
    return 0 if score >= 9 else 1 if score >= 7 else 2 if score >= 4 else 3

def verify_sample():
    src = (SITE/'data.js').read_text()
    d = json.loads(src.split('window.OBS_DATA = ',1)[1].strip().rstrip(';'))
    print('Snapshot locale:', d['generatedLabel'], len(d['items']), 'notizie,',len(d['sources']),'fonti')
    if not d['generatedAt'].startswith('2026-12-18'):
        print('Il feed è cambiato. Uso la fotografia del 18/12/2026.')
        return
    for num, score in SCORES.items():
        rec = d['cves']['CVE-2026-'+num]
        assert float(score) == rec['score']
        assert ['critical','high','medium','low'][severity(num)] == rec['severity']
    for day, expected in DAYS.items():
        ids = {c for news in d['items'] if news['date']==f'2026-12-{day:02d}'
               and not news['scartata'] for c in news.get('cve',[])}
        counts = collections.Counter(d['cves'][c]['severity'] for c in ids)
        assert tuple(counts[k] for k in ['critical','high','medium','low'] if counts[k]) == expected

# Tratti a griglia 24. I pittogrammi di categoria sono gli stessi della pagina.
SYMS = {}
for key, data in re.findall(r'<symbol id="([^"]+)"[^>]*>(.*?)</symbol>',(SITE/'index.html').read_text(),re.S):
    if not key.startswith(('i-','g-')): continue
    paths=[]
    for n in ET.fromstring('<g>'+data+'</g>'):
        if n.tag == 'path':
            # Un moveto relativo iniziale riparte da (0,0) per ogni path SVG.
            pen=SVGPathPen(None)
            parse_path(n.get('d'),pen)
            paths.append(pen.getCommands())
        if n.tag in ('circle','ellipse'):
            x,y = float(n.get('cx')),float(n.get('cy'))
            a,b = float(n.get('r',n.get('rx'))),float(n.get('r',n.get('ry')))
            paths.append(f'M{x-a} {y}a{a} {b} 0 1 1 {a*2} 0a{a} {b} 0 1 1 {-2*a} 0Z')
        if n.tag == 'rect':
            paths.append('M5 4H19Q21 4 21 6V18Q21 20 19 20H5Q3 20 3 18V6Q3 4 5 4Z')
    SYMS[key]=''.join(paths)
SYMS.update({
    'lens':'M18 10.5A7.5 7.5 0 1 1 3 10.5a7.5 7.5 0 1 1 15 0ZM16 16l5 5',
    'more':'M9 6l6 6-6 6', 'down':'M6 9l6 6 6-6', 'up':'M6 15l6-6 6 6',
    'rise':'M5 19 19 5M6 5H19V18',
    'moon':'M21 13.1A9.1 9.1 0 0 1 10.9 3 9.1 9.1 0 1 0 21 13.1Z',
    'sun':'M16.5 12a4.5 4.5 0 1 1-9 0 4.5 4.5 0 1 1 9 0ZM12 2V4M12 20V22M2 12H4M20 12h2M4.93 4.93l1.42 1.42M17.65 17.65l1.42 1.42M4.93 19.07l1.42-1.42M17.65 6.35l1.42-1.42',
    'calendar':'M5 5H19Q21 5 21 7V19Q21 21 19 21H5Q3 21 3 19V7Q3 5 5 5ZM7.5 3V7M16.5 3V7M3 10H21',
    'feed':'M3 4H14Q16 4 16 6V18Q16 20 18 20H5Q3 20 3 18ZM16 8H21V18Q21 20 19 20H18M6.5 8h6M6.5 12h6M6.5 16h3',
    'history':'M3 11a9 9 0 1 1 2.4 7.1M3 5v6h6M12 7v5l3 2',
    'arrow':'M4 12h16M14 6l6 6-6 6',
    'sort':'M4 5h11M4 10h8M4 15h5M17 9V21M13 17l4 4 4-4',
    'copy':'M10 8H19Q21 8 21 10V19Q21 21 19 21H10Q8 21 8 19V10Q8 8 10 8ZM15 5V4Q15 3 14 3H5Q3 3 3 5V14Q3 16 5 16',
    'check':'M4 12l5 5 11-11', 'minus':'M5 12H19',
    'heart':'M20.8 4.9a5.5 5.5 0 0 0-7.8 0L12 6l-1.1-1.1a5.5 5.5 0 1 0-7.8 7.8L12 21l8.8-8.3a5.5 5.5 0 0 0 0-7.8Z',
    'layers':'M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',
    'link':'M9 15l6-6M10 6l2-2a5.7 5.7 0 0 1 8 8l-3 3M14 18l-2 2a5.7 5.7 0 0 1-8-8l3-3',
    'bookmark':'M5 5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7-5-7 5z',
})
def shape(d, x, y, scale):
    pen=SVGPathPen(None, ntos=lambda n: str(round(n,4)))
    parse_path(d,TransformPen(pen,(scale,0,0,scale,x,y)))
    return pen.getCommands()

def palette(m):
    # Le coppie sono associate a variabili native con modalità Chiaro e Scuro.
    colors={
        'bande':('#101014','#0C0D10'),
        'foglio':('#F5D0C5','#1E2025'),
        'piano':('#F0C5B8','#272A30'),
        'scelta':('#E8B5A5','#383B43'),
        'elevato':('#FADDD3','#2A2D34'),
        'testo':('#291E20','#F1EFED'),
        'corpo':('#493538','#CFD0D4'),
        'secondo':('#674E51','#ACAEB9'),
        'linea':('#D7AA9E','#3A3D45'),
        'tratto':('#B38B82','#565962'),
        'controllo':('#89635D','#818693'),
        'azione':('#68406A','#D5C2F6'),
        'crit':('#6C2E8B','#C7A4FF'),
        'alta':('#A32635','#FF8489'),
        'media':('#8A4108','#FFAA68'),
        'bassa':('#6E5100','#E4C661'),
        'critico-tenue':('#E9BEC2','#392F48'),
        'alta-tenue':('#F2B7AD','#472D34'),
        'media-tenue':('#F1C0A2','#493528'),
        'live':('#247258','#81DCB4'),
        'mz-fondo':('#A6E5CB','#9CDDC4'),
        'mz-ombra':('#2D2530','#090A0D'),
        'mz-testo':('#1F2031','#1F2031'),
        'logo':('#F5D0C5','#1E2025'),
    }
    if m==2:
        colors.update(foglio=('#F0C5B8','#191D22'),piano=('#E8B5A5','#252A31'),
                      scelta=('#E8B5A5','#343943'),elevato=('#F5D0C5','#23282F'),
                      linea=('#D1A194','#383F48'),tratto=('#AD7F73','#555D68'),
                      logo=('#F0C5B8','#191D22'),secondo=('#604949','#ADB5C1'))
        colors.update({'mz-fondo':('#C6E4D6','#223D3B'),'mz-ombra':('#2D2530','#50736D'),
                       'mz-testo':('#1F2031','#A9E3D0')})
    if m==3:
        colors.update(foglio=('#F5D0C5','#222224'),piano=('#F0C5B8','#2D2D30'),
                      scelta=('#E8B5A5','#3D3A3D'),logo=('#F5D0C5','#222224'),
                      testo=('#2C1D1D','#F3EDE6'),corpo=('#483131','#D4CFCA'),
                      secondo=('#654D4E','#B9B2B1'),azione=('#24564F','#91D6C1'),
                      linea=('#D4AB9F','#424043'),tratto=('#B3887C','#645F5D'))
    return colors

class MCP:
    def __init__(self):
        self.proc=subprocess.Popen([CLI,'mcp',*LIMIT],cwd=ROOT,stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE,text=True,encoding='utf-8')
        self.seq=itertools.count(1)
        self.rpc('initialize',protocolVersion='2024-11-05',capabilities={},clientInfo={'name':'ASTRA','version':'1.0'})
        self.rpc('notifications/initialized')
    def rpc(self,method,**params):
        obj=dict(jsonrpc='2.0',method=method,params=params)
        if method!='notifications/initialized': obj['id']=next(self.seq)
        print(json.dumps(obj),file=self.proc.stdin,flush=True)
        if 'id' not in obj: return
        for line in self.proc.stdout:
            r=json.loads(line)
            if r.get('id')==obj['id']:
                if 'error' in r: raise ValueError(r['error'])
                return r['result']
        raise RuntimeError('FigCraft MCP non risponde')
    def __call__(self,op,**args):
        r=self.rpc('tools/call',name='run_command',arguments=dict(command=op,params=args))
        val=''.join(v.get('text','') for v in r['content'])
        if r.get('isError'): raise RuntimeError((op,str(args)[:250],val[:800]))
        try: return json.loads(val)
        except ValueError: return val
    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=20)

class News:
    def __init__(self,m,call):
        self.m=m
        self.api=call
        self.colors=palette(m)
        self.bind=collections.defaultdict(list)
        self.bounds={}
        self.pages=[]
        self.hotspots=[]
        self.notes=[]
        self.buttons=[[],[]]
        self.texts=[[],[]]
        self.objects=[[],[]]
        self.main=(SANS,PLEX,SANS)[m-1]
        self.slug=f'M{m}-{TITLES[m]}'
        self.file=ROOT/('ZeroDayNews-'+self.slug+'.figcraft')
        self.api('file.new',name='ZeroDayNews · '+TITLES[m])
        pid=self.api('page.list')[0]['id']
        self.api('page.rename',id=pid,name=self.slug.replace('-',' · '))
        self.api('page.setBackground',id=pid,color='#53535A')

    def color(self,k):
        return self.colors[k][self.theme] if k in self.colors else k

    def start(self,i):
        self.theme=i
        self.root=self.api('frame.create',name=THEMES[i],x=1520*i,y=0,width=1440,height=1000,
                           props=dict(fill=self.color('bande'),clip=True))['id']
        self.bind['fill','bande'].append(self.root)
        self.pages.append(self.root)
        self.bounds[self.root]=(0,0,1440,1000,THEMES[i])
        self.width=(1120,1136,1080)[self.m-1]
        self.paper=self.frame(self.root,(1440-self.width)//2,0,self.width,1000,'ZeroDayNews · '+TITLES[self.m],'foglio')

    def draw(self,t,p,name,x,y,w=None,h=None,fill='none',stroke='none',sw=1,extra=None,**props):
        d=dict(type=t,parent=p,x=round(x,3),y=round(y,3),name=name,select=False)
        if w is not None:d.update(width=w,height=h)
        d.update(extra or {})
        props.update(fill=self.color(fill),stroke=self.color(stroke))
        if stroke!='none':props.update(strokeWeight=sw,strokeAlign='center' if t=='vector' else 'inside')
        n=self.api('node.create',**d,props=props)['id']
        if fill in self.colors:self.bind['fill',fill].append(n)
        if stroke in self.colors:self.bind['stroke',stroke].append(n)
        if t=='frame':
            xx,yy,pw,ph,pn=self.bounds[p]
            self.bounds[n]=(xx+x,yy+y,w,h,name)
            if min(x,y)<-.01 or x+w>pw+.01 or y+h>ph+.01:
                self.notes.append(('gruppo',pn,name,x,y,w,h,pw,ph))
        return n

    def frame(self,p,x,y,w,h,name,c='none',r=0):
        return self.draw('frame',p,name,x,y,w,h,c,cornerRadius=r,clip=False)
    def rect(self,p,x,y,w,h,c='linea',r=0,st='none',sw=1,name='Separatore'):
        return self.draw('rectangle',p,name,x,y,w,h,c,st,sw,cornerRadius=r)
    def dot(self,p,x,y,d,c,st='none',sw=1,name='Indicatore'):
        return self.draw('ellipse',p,name,x-d/2,y-d/2,d,d,c,st,sw)
    def path(self,p,d,name,fill='none',stroke='none',sw=1):
        return self.draw('vector',p,name,0,0,fill=fill,stroke=stroke,sw=sw,extra={'path':d},
                         strokeJoin='round',strokeCap='round')
    def region(self,p,x,y,w,h,label):
        xx,yy,pw,ph,pn=self.bounds[p]
        if x<-.1 or y<-.1 or x+w>pw+.1 or y+h>ph+.1:
            self.notes.append(('icona',pn,label,x,y,w,h,pw,ph))
        self.objects[self.theme].append((xx+x,yy+y,xx+x+w,yy+y+h,label))
    def icon(self,p,key,x,cy,s=16,c='secondo',sw=1.5):
        self.region(p,x,cy-s/2,s,s,key)
        node=self.path(p,shape(SYMS[key],x,cy-s/2,s/24),'Icona · '+key,stroke=c,sw=sw)
        v=self.api('node.get',id=node)
        if (v['x']<x-.1 or v['x']+v['width']>x+s+.1 or v['y']<cy-s/2-.1 or v['y']+v['height']>cy+s/2+.1):
            self.notes.append(('tracciato',key,v['width'],v['height']))
        return node

    def txt(self,p,x,cy,s,size=14,weight=4,c='testo',font=None,align='l',ls=None,lh=None,
            limit=None,name=None):
        font=font or self.main
        if ls is None:
            ls=0 if font in [MONO,PLEX] else -size*(.009 if size<16 else .016 if size<20 else .029)
        lh=lh or math.ceil(size*1.27)
        y=cy-lh/2
        n=self.draw('text',p,name or s.replace('\n',' ')[:74],x,y,fill=c,extra=dict(text=s),
                    fontFamily=font,fontStyle=FACES[weight],fontSize=size,letterSpacing=round(ls,3),
                    lineHeight=lh,textAutoResize='widthAndHeight',features={'tnum':True})
        data=self.api('node.get',id=n)
        w,h=data['width'],data['height']
        if align!='l':
            x-=w if align=='r' else w/2
            self.api('node.set',ids=[n],props={'x':x})
        xx,yy,pw,ph,pn=self.bounds[p]
        if (limit and w>limit+.1) or x<-.1 or x+w>pw+.1 or y<-.1 or y+h>ph+.1:
            self.notes.append(('testo',pn,s,round(w,1),h,'in',round(x,1),y,'spazio',limit or pw,ph))
        self.texts[self.theme].append((xx+x,yy+y,xx+x+w,yy+y+h,s,self.color(c),n))
        return w

    def tag(self,p,x,cy,s,c='secondo',size=11,align='l',limit=None):
        return self.txt(p,x,cy,s,size,7,c,align=align,ls=1.05,limit=limit)
    def mono(self,p,x,y,s,size=12,weight=5,c='secondo',align='l',**kw):
        return self.txt(p,x,y,s,size,weight,c,MONO,align=align,**kw)

    def branding(self,p,x,y):
        # Adattamento del quadrante nello scudo usato dalla favicon del sito.
        self.region(p,x,y-14,26,28,'Marchio')
        self.path(p,shape('M13 0 25 4.7V13C25 20.5 20.3 25.3 13 28 5.7 25.3 1 20.5 1 13V4.7Z',
                          x,y-14,1),'Scudo','testo')
        self.dot(p,x+13,y-1.4,12.5,'none','logo',1.45,'Quadrante')
        self.path(p,f'M{x+13} {y-1.4}l6.3-5.3','Lancetta',stroke='logo',sw=1.6)
        self.dot(p,x+13,y-1.4,3.8,'logo',name='Centro')
        self.txt(p,x+34,y-.5,'ZeroDayNews',21 if self.m!=3 else 22,7,'testo',
                 SERIF if self.m==3 else SANS,ls=-1 if self.m!=3 else -.95,limit=152)


    def header(self):
        m=self.m
        h=(82,70,88)[m-1]
        q=self.frame(self.paper,0,0,self.width,h,'Testata')
        left=(30,26,34)[m-1]
        self.branding(q,left,h//2)
        x,w=(250,620) if m==1 else (245,646) if m==2 else (241,598)
        cy=h//2
        s=self.frame(q,x,cy-21,w,42,'Ricerca · scorciatoia /','elevato' if m==1 else 'none',9 if m==1 else 0)
        si=13 if m==1 else 0
        self.icon(s,'lens',si,21,19,'corpo',1.65)
        self.txt(s,si+30,21,'Cerca notizie, CVE o fonti' if m!=2 else 'Cerca CVE, prodotti o fonti',15,4,'secondo')
        kb=w-si-22
        self.rect(s,kb,10,22,22,'none',5,'tratto',1,'Tasto')
        self.mono(s,kb+11,21,'/',13,5,'corpo','c')
        if m==3:self.rect(q,x,cy+24,w,1,'tratto')
        else:self.rect(q,0,h-1,self.width,1)
        end=self.width-left
        self.dot(q,end-164,cy,7,'live',name='Online')
        self.txt(q,end-152,cy,'Live',13,6,'corpo')
        self.mono(q,end-117,cy,'14:31',12.5,5)
        self.rect(q,end-54,cy-10,1,20,'tratto')
        t=self.frame(q,end-40,cy-20,40,40,'Passa al tema '+THEMES[1-self.theme])
        self.icon(t,'sun' if self.theme else 'moon',12,20,20,'testo',1.65)
        self.hotspots.append(t)

    def mz(self,q,x,cy):
        m=self.frame(q,x,cy-14,142,30,'Commenta su Macchina Zero')
        self.rect(m,3,3,139,27,'mz-ombra',name='Ombra netta')
        self.rect(m,0,0,139,27,'mz-fondo',0,'mz-testo',1.5,'Tasto')
        px=self.frame(m,8,5,16,16,'macchinazero.svg · pixel originali')
        for (d,c),part in zip(MZ,('Bordo','Luce','Schermo','Scocca','Sorriso','LED')):
            self.path(px,d,part,c)
        self.mono(m,31,13,'COMMENTA SU MZ',11.5,7,'mz-testo',ls=.25,limit=102)
        a,b,*_=self.bounds[px]
        self.buttons[self.theme].append((int(a),int(b)))
        self.region(m,8,5,16,16,'Pixel MZ')
    def action(self,p,x,y,label,icon='i-code',c='corpo',sz=13):
        self.icon(p,icon,x,y,16,c,1.45)
        return x+22+self.txt(p,x+22,y,label,sz,5,c)
    def link(self,p,x,y,s,c='corpo',size=13):
        stop=x+self.txt(p,x,y,s,size,6,c)
        self.icon(p,'rise',stop+4,y-.5,12,c,1.45)
        return stop+16

    def switch(self,p,x,y):
        self.rect(p,x,y-8,28,16,'controllo',8,name='Interruttore inattivo')
        self.dot(p,x+8,y,12,'foglio',name='Cursore')

    def rail(self):
        m=self.m
        # Un elenco laterale, senza riquadri per i singoli filtri.
        left,w=(30,181) if m==1 else (26,166) if m==2 else (34,160)
        q=self.frame(self.paper,left,88,w,900,'Navigazione e filtri')
        if m==2:
            self.rect(self.paper,216,70,1,930)
            self.rect(self.paper,919,70,1,930)
        top=[('feed','Selezione','178'),('i-bolt','Da non perdere','21'),('heart','Preferiti','')]
        if m==2:
            top=[('feed','Notizie','206'),('i-vuln','CVE per data','21'),('heart','Preferiti','')]
        for i,(icon,label,num) in enumerate(top):
            y=(34 if m!=2 else 21)+i*(41 if m==3 else 37)
            active=i==(1 if m==2 else 0)
            if active and m==1:
                self.rect(q,-10,y-17,w+20,34,'scelta',7,name='Vista attiva')
            if active and m!=1:
                self.rect(q,0,y-10,3,20,'testo',1.5,name='Vista attiva')
            pad=25 if m==1 else 11 if active else 0
            if m==1:self.icon(q,icon,0,y,17,'testo' if active else 'corpo',1.5)
            self.txt(q,pad,y,label,14.25 if m!=2 else 15,6 if active else 5,
                     'testo' if active else 'corpo',limit=w-pad-24)
            if num:self.mono(q,w,y,num,12,6 if active else 4,'testo' if active else 'secondo','r')
        if m==1:self.txt(q,0,148,'206 notizie  ·  33 fonti',13,4,'secondo')
        rule1=(172,120,152)[m-1]
        self.rect(q,0,rule1,w,1)
        self.tag(q,0,rule1+33,'CATEGORIE')
        if m==1:self.icon(q,'i-filtri',w-16,rule1+33,16,'secondo',1.4)
        for i,(sym,label,n) in enumerate(CATS):
            step=(33,34,36)[m-1]
            y=rule1+69+step*i
            if m==1:self.icon(q,'i-'+sym,0,y,16,'secondo',1.35)
            x=25 if m==1 else 0
            self.txt(q,x,y,label,(13.5,15,14)[m-1],4,'corpo',limit=w-x-23)
            self.mono(q,w,y,str(n),12,4,'secondo','r')
        rule2=y+32
        self.rect(q,0,rule2,w,1)
        if m!=3:self.tag(q,0,rule2+33,'FILTRI')
        for i,(field,v) in enumerate([('Solo con PoC','toggle'),('Mostra scartate','toggle'),('Genere',''),('Fonti','33')]):
            if m==3 and i==1:continue
            y=rule2+(69 if m!=3 else 36)+i*36-(36 if m==3 and i>1 else 0)
            self.txt(q,0,y,field,14.5 if m==2 else 13.5,5,'corpo')
            if v=='toggle':
                self.switch(q,w-28,y)
            else:
                if v and m==2:self.mono(q,w-24,y,v,12,4,'secondo','r')
                self.icon(q,'more',w-15,y,15,'secondo',1.4)
        self.rect(q,0,803,w,1)
        if m==3:
            self.txt(q,0,834,'206 notizie  ·  33 fonti',13,5,'secondo')
            self.action(q,0,872,'Impostazioni','i-impo','secondo',13.5)
        else:
            self.action(q,0,837,'Come funziona','i-info','secondo',13.5)
            self.action(q,0,872,'Impostazioni','i-impo','secondo',13.5)

    def legend(self,q,w,cy):
        for i,label in enumerate(LABELS):
            x=(w//2+6)*(i%2)
            y=cy+(i//2)*25
            self.rect(q,x,y-1.5,13,3,LEVELS[i],1.5,name='Tacca · '+label)
            self.txt(q,x+20,y,label,12.5,5,'secondo')
    def ticks(self,q,x,y,day,direction=1,narrow=False):
        vals=DAYS[day]
        if not vals:
            self.rect(q,x if direction==1 else x-10,y-1,10,2,'tratto',1,name='Nessuna CVE')
            return
        for i,n in enumerate(vals):
            length=5+min(n,12)*(1.05 if narrow else 2.25)
            start=x if direction==1 else x-length
            self.rect(q,start,y-1.5+(i-(len(vals)-1)/2)*5,length,3,LEVELS[i],1.35,
                      name=f'{n} · {LABELS[i]}')
    def detail(self,q,x,y,w,nums,step):
        for i,num in enumerate(nums):
            cy=y+i*step
            c=LEVELS[severity(num)]
            self.mono(q,x,cy,'CVE-2026-'+num,12,5,c,limit=w-34)
            self.mono(q,x+w,cy,SCORES[num],12,6,c,'r')
        y+=step*len(nums)+3
        end=x+self.txt(q,x,y,f'Altre {21-len(nums)} CVE',12.5,5,'corpo')
        self.icon(q,'arrow',end+7,y,14,'corpo',1.35)

    def timeline1(self):
        q=self.frame(self.paper,909,88,181,900,'Timeline CVE · dicembre 2026')
        self.txt(q,0,34,'Timeline CVE',16,6)
        self.icon(q,'calendar',162,34,18,'corpo',1.45)
        self.rect(q,0,60,181,1)
        self.rect(q,179,93,1,607,'tratto',name='Asse del calendario')
        for day,y in zip(range(18,9,-1),[93,139,375,429,483,537,591,645,699]):
            p=self.frame(q,0,y-15,181,30,f'{day} dicembre')
            self.txt(p,0,15,f'{day} dic',14,7 if day==17 else 5,'testo' if day>=17 else 'corpo')
            n=sum(DAYS[day])
            sub='Oggi' if day==18 else f'{n} CVE' if n else '—'
            self.txt(p,66,15,sub,12.5,6 if day==17 else 4,'testo' if day==17 else 'secondo')
            self.ticks(p,180,15,day,-1)
        self.rect(q,178,128,3,202,'testo',1.5,name='Intervallo attivo')
        self.txt(q,0,168,'71 notizie',12.5,4,'secondo')
        self.detail(q,0,201,156,['131524','142383','147700','154269'],27)
        self.rect(q,0,745,181,1)
        self.tag(q,0,775,'GRAVITÀ')
        self.legend(q,181,810)
        end=self.txt(q,0,878,'Giorni precedenti',12.5,5,'corpo')
        self.icon(q,'down',end+8,878,15,'corpo',1.35)

    def inline_risk(self,p,x,cy,num,poc=True,reader=False):
        level=severity(num)
        color=LEVELS[level]
        age=14 if reader else 13
        key='CVE-2026-'+num
        if not reader:
            self.rect(p,x,cy-12,139,24,('critico-tenue','alta-tenue','media-tenue')[level],4,
                      name='Evidenza identificativo')
            self.mono(p,x+69.5,cy,key,13.5,6,color,'c')
            x+=156
        else:
            self.rect(p,x,cy-10,3,20,color,1,name='Gravità')
            x+=13+self.mono(p,x+13,cy,key,14,6,color)
            x+=18
        self.dot(p,x+4,cy,7,color,name='Gravità')
        x+=14+self.txt(p,x+14,cy,LABELS[level],age,6,color)
        x+=12
        x+=self.mono(p,x,cy,'CVSS '+SCORES[num],age,5,'corpo')
        if poc:
            self.rect(p,x+16,cy-7,1,14,'tratto')
            self.txt(p,x+32,cy,'PoC pubblica',age,5,'corpo')

    def feed1(self):
        q=self.frame(self.paper,250,88,620,900,'Quotidiano · notizie in evidenza')
        self.txt(q,0,34,'Venerdì 18 dicembre 2026',24,6,ls=-.85)
        self.txt(q,596,34,'In evidenza',13.5,5,'corpo',align='r')
        self.icon(q,'down',604,34,16,'corpo',1.5)
        self.rect(q,0,60,620,1,'tratto')
        articles=[
            (61,224,'Breaking','The Hacker News','17 dic',
             'FortiWeb, le backdoor resistono alla patch','142383',
             'Gli account amministratore creati durante gli attacchi restano attivi anche\ndopo l’aggiornamento. Verifica gli accessi e rimuovi gli account sospetti.'),
            (285,224,'Vulnerabilità','The Register','17 dic',
             'Cisco ASA e FTD, sotto attacco le VPN dei firewall','131524',
             'Cisco segnala attacchi contro le VPN web. Aggiorna il software dei firewall\ne controlla i log per individuare eventuali accessi anomali.'),
            (509,194,'Vulnerabilità','The Hacker News','17 dic',
             'Node.js 26, falla critica in JSON.parse()',None,
             'I servizi che elaborano dati esterni rischiano l’esecuzione di codice da remoto.\nControlla la versione di Node.js sulle API esposte e applica il fix.'),
            (703,193,'Data breach','The Record','18 dic',
             'Regno Unito, oltre 20 marchi colpiti in dieci giorni',None,
             'Almeno 22 aziende hanno avvisato i clienti di possibili violazioni. Tra i dati\nesposti ci sono indirizzi di casa e prescrizioni mediche.'),
        ]
        for i,(y,h,cat,src,date,title,cve,body) in enumerate(articles):
            p=self.frame(q,0,y,620,h,title)
            x=0
            if i==0:
                self.icon(p,'i-bolt',0,30,15,'alta',1.7)
                x=20+self.tag(p,20,30,'BREAKING','alta',11)
            else:x=self.txt(p,0,30,cat,13,6,'corpo')
            self.dot(p,x+13,30,2.5,'secondo',name='Separatore')
            x=self.link(p,x+25,30,src,'secondo',12.75)
            self.dot(p,x+13,30,2.5,'secondo',name='Separatore')
            self.txt(p,x+25,30,date,13,4,'secondo')
            self.icon(p,'heart',600,30,18,'secondo',1.45)
            self.txt(p,0,63,title,23.5 if i==0 else 22,6,ls=-.68,limit=620)
            if cve:self.inline_risk(p,0,99,cve)
            self.txt(p,0,132 if cve else 97,body,15.5,4,'corpo',lh=23,limit=620)
            fy=h-35
            if cve:
                x=self.action(p,0,fy,'Prompt fix','i-code','azione',13)
                self.action(p,x+26,fy,'La vicenda · 6 notizie','layers','secondo',13)
            elif i==2:
                self.action(p,0,fy,'Nota dell’osservatore','i-pen','azione',13)
            self.mz(p,476,fy)
            if i!=3:self.rect(p,0,h-1,620,1)


    def timeline2(self):
        q=self.frame(self.paper,944,88,166,896,'Timeline CVE · dicembre 2026')
        self.txt(q,0,21,'Timeline CVE',17,6)
        self.icon(q,'i-timeline',146,21,19,'corpo',1.45)
        self.rect(q,0,49,166,1)
        self.rect(q,55,78,1,86,'tratto',name='Asse · 18 e 17 dicembre')
        self.rect(q,55,380,1,374,'tratto',name='Asse · 16–7 dicembre')
        for d in range(18,6,-1):
            y=(78 if d==18 else 121) if d>=17 else 393+(16-d)*40
            n=sum(DAYS[d])
            self.mono(q,0,y,str(d)+' dic',12.5,6 if d==17 else 5,'testo' if d>=17 else 'corpo')
            self.ticks(q,55,y,d)
            sub='Oggi' if d==18 else f'{n} CVE' if n else '—'
            self.mono(q,166,y,sub,12.5,6 if d==17 else 4,'testo' if d==17 else 'secondo','r')
        p=self.frame(q,0,145,166,221,'17 dicembre · CVE per punteggio')
        self.rect(p,0,0,166,221,'elevato',5,name='Giorno aperto')
        self.txt(p,10,22,'71 notizie',13,5,'corpo')
        self.mono(p,156,22,'CVSS',11,5,'secondo','r')
        self.rect(p,10,41,146,1)
        self.detail(p,10,62,146,['131524','149932','149933','147536','134911'],26)
        self.rect(q,0,791,166,1)
        self.tag(q,0,819,'GRAVITÀ')
        self.legend(q,166,849)

    def feed2(self):
        q=self.frame(self.paper,245,88,646,900,'Advisory · 17 dicembre 2026')
        self.txt(q,0,21,'Advisory in evidenza',27,6,ls=-.9)
        self.icon(q,'calendar',477,21,17,'corpo',1.45)
        self.txt(q,502,21,'17 dicembre 2026',14.5,5,'corpo',limit=125)
        self.icon(q,'down',630,21,16,'corpo')
        self.rect(q,0,89,646,1)
        start=0
        for i,(label,n) in enumerate([('Tutte',21),('Critiche',12),('Alte',7),('Medie',2)]):
            x=start
            if i:
                self.dot(q,x+4,65,7,LEVELS[i-1],name='Gravità')
                x+=13
            x+=self.txt(q,x,65,label,15,6 if not i else 5,'testo' if not i else 'corpo')
            x+=8+self.mono(q,x+8,65,str(n),12.5,6 if not i else 4,'secondo')
            if not i:self.rect(q,start,88,x-start,2,'testo',name='Tutte le gravità')
            start=x+29
        self.icon(q,'sort',546,65,17,'corpo',1.45)
        self.txt(q,646,65,'Per gravità',14.5,5,'corpo',align='r',limit=79)
        content=[
          ('131524','Cisco ASA / FTD','PoC','Attacchi in corso contro le VPN dei firewall Cisco',
           'Aggiorna ASA e FTD e controlla i log della VPN per rilevare accessi anomali.','The Register'),
          ('142383','FortiWeb','PoC','Le backdoor possono restare attive dopo la patch',
           'Oltre ad aggiornare FortiWeb, verifica gli account con privilegi di amministratore.','The Hacker News'),
          ('151754','Barracuda ESG','KEV','Attacchi contro Barracuda Email Security Gateway',
           'Le agenzie federali USA devono applicare la patch entro il 20 dicembre.','CISA KEV'),
          ('147700','Lantronix EDS5000','','CISA pubblica un avviso per i dispositivi Lantronix',
           'Verifica le versioni installate negli impianti e applica le mitigazioni indicate da CISA.','CISA'),
          ('154269','Drupal Core','PoC','Drupal, accesso a dati riservati tramite JSON:API',
           'Patch disponibile. Il termine per le agenzie federali USA è il 20 dicembre.','CISA KEV'),
        ]
        for i,(num,prod,marker,title,summary,src) in enumerate(content):
            p=self.frame(q,0,110+i*158,646,146,'CVE-2026-'+num+' · '+prod,'elevato',6)
            sev=severity(num)
            c=LEVELS[sev]
            self.rect(p,0,5,3,136,c,1.5,name='Gravità · '+LABELS[sev])
            self.txt(p,19,25,LABELS[sev],14,6,c,limit=55)
            self.mono(p,84,25,'CVE-2026-'+num,14,6,c,limit=143)
            self.rect(p,233,17,1,16,'linea')
            self.txt(p,250,25,prod,15,6,'testo',limit=158)
            self.mono(p,508,25,'CVSS '+SCORES[num],13.5,6,c,'r')
            if marker=='PoC':
                self.icon(p,'i-bolt',531,25,15,'corpo',1.5)
                self.mono(p,550,25,'PoC',13,6,'corpo')
            elif marker:
                self.mono(p,550,25,marker,13,6,'corpo')
            self.icon(p,'heart',610,25,17,'secondo',1.5)
            self.txt(p,19,59,title,20,6,'testo',ls=-.35,limit=609)
            self.txt(p,19,86,summary,15,4,'corpo',ls=-.08,limit=609)
            end=self.link(p,19,119,src,'secondo',13.5)
            self.rect(p,end+18,112,1,14,'tratto')
            self.action(p,end+35,119,'Prompt fix','i-code','azione',13.5)
            self.mz(p,485,119)

    def timeline3(self):
        q=self.frame(self.paper,876,88,170,900,'Timeline CVE · dicembre 2026')
        self.tag(q,0,34,'TIMELINE CVE')
        self.icon(q,'calendar',151,34,17,'secondo',1.45)
        self.rect(q,3,84,1,653,'tratto',name='Binario del calendario')
        for d,y in zip(range(18,9,-1),[84,138,461,507,553,599,645,691,737]):
            if d==17:
                self.dot(q,3.5,y,7,'testo',name='Giorno aperto')
            else:
                self.ticks(q,3,y,d,narrow=True)
            self.txt(q,31,y,str(d)+' dic',17 if d==17 else 15,6 if d==17 else 5,
                     'testo' if d>=17 else 'corpo')
            n=sum(DAYS[d])
            if d!=17:
                self.txt(q,170,y,'Oggi' if d==18 else (f'{n} CVE' if n else '—'),
                         12.5,4,'secondo',align='r')
            else:
                self.icon(q,'up',154,y,16,'corpo',1.4)
        self.txt(q,31,168,'71 notizie · 21 CVE',12.5,4,'secondo')
        for i,(name,num) in enumerate([('FortiWeb','142383'),('Cisco ASA e FTD','131524'),
                                       ('Lantronix EDS5000','147700'),('Drupal Core','154269')]):
            y=208+i*51
            c=LEVELS[severity(num)]
            self.rect(q,3,y-1.5,15,3,c,1.5,name='Gravità · '+name)
            self.txt(q,31,y,name,13.5,5,'corpo',limit=139)
            self.mono(q,31,y+20,'CVE-2026-'+num,12.5,5,c,limit=139)
        x=31+self.txt(q,31,418,'Altre 17 CVE',13,5,'secondo')
        self.icon(q,'arrow',x+6,418,15,'secondo',1.4)
        self.rect(q,0,778,170,1)
        self.tag(q,0,813,'GRAVITÀ')
        self.legend(q,170,848)

    def reader_actions(self,p,y,source,d,fix):
        x=self.link(p,0,y,source,'corpo',13.5)
        self.dot(p,x+12,y,2.5,'secondo',name='Separatore')
        x+=24+self.txt(p,x+24,y,d,13.5,4,'secondo')
        if fix:
            self.rect(p,x+19,y-7,1,14,'tratto')
            self.action(p,x+38,y,'Prompt fix','i-code','azione',13.5)
        self.mz(p,454,y)

    def feed3(self):
        q=self.frame(self.paper,241,88,598,900,'Reader · lettura')
        self.tag(q,0,34,'VENERDÌ 18 DICEMBRE 2026')
        self.txt(q,573,34,'In evidenza',13,5,'secondo',align='r')
        self.icon(q,'down',582,34,16,'secondo')
        p=self.frame(q,0,60,598,310,'FortiWeb · 17 dicembre')
        self.inline_risk(p,0,24,'142383',reader=True)
        self.icon(p,'heart',578,24,19,'secondo',1.45)
        self.txt(p,0,72,'FortiWeb, le backdoor restano attive\nanche dopo l’aggiornamento',
                 34,6,font=SERIF,ls=-1,lh=38,limit=598)
        self.txt(p,0,155,'Gli aggressori hanno creato account con privilegi di amministratore.\nLa patch chiude la falla, ma lascia attivi gli account già creati.',
                 16.5,4,'corpo',lh=26,limit=598)
        self.rect(p,0,209,2,27,'azione',1,name='Nota editoriale')
        end=14+self.txt(p,14,222,'Osservatore',14.5,6,'azione')
        self.txt(p,end+9,222,'Controlla gli account amministrativi e rimuovi quelli abusivi.',
                 14.5,4,'corpo',limit=598-end-9)
        self.reader_actions(p,273,'The Hacker News','17 dic',True)
        self.rect(p,0,309,598,1)
        p=self.frame(q,0,370,598,285,'Cisco ASA e FTD · 17 dicembre')
        self.inline_risk(p,0,37,'131524',reader=True)
        self.icon(p,'heart',578,37,19,'secondo',1.45)
        self.txt(p,0,85,'Cisco ASA e FTD, attacchi in corso\ncontro le VPN dei firewall',
                 34,6,font=SERIF,ls=-1,lh=38,limit=598)
        self.txt(p,0,168,'Cisco conferma che gli attacchi sono già in corso. Aggiorna il software\ndei firewall e controlla i log della VPN per individuare accessi anomali.',
                 16.5,4,'corpo',lh=26,limit=598)
        self.reader_actions(p,246,'The Register','17 dic',True)
        self.rect(p,0,284,598,1)
        p=self.frame(q,0,655,598,245,'Data breach · 18 dicembre')
        self.tag(p,0,37,'DATA BREACH')
        self.icon(p,'heart',578,37,19,'secondo',1.45)
        self.txt(p,0,84,'Regno Unito, 22 aziende avvisano i clienti',31,6,font=SERIF,ls=-.9,lh=38,limit=598)
        self.txt(p,0,129,'In dieci giorni si sono susseguite le segnalazioni di violazioni dei dati.\nTra le informazioni esposte ci sono indirizzi e prescrizioni mediche.',
                 16.5,4,'corpo',lh=26,limit=598)
        self.reader_actions(p,207,'The Record','18 dic',False)

    def inspect_layout(self,t):
        elements=self.texts[t]+self.objects[t]
        for x,y in self.buttons[t]:
            # L'area del tasto è compresa fra il bordo in alto e la fine dell'ombra.
            for x1,y1,x2,y2,s,*_ in elements:
                if s in ('COMMENTA SU MZ','Pixel MZ'):continue
                if min(x2,x+134)>max(x1,x-8) and min(y2,y+25)>max(y1,y-5):
                    self.notes.append(('ingombro pulsante',s,x,y))
        for a,b in itertools.combinations(elements,2):
            h=min(a[3],b[3])-max(a[1],b[1])
            w=min(a[2],b[2])-max(a[0],b[0])
            if h>.1 and w>.1:
                self.notes.append(('sovrapposizione',a[4],b[4],w,h))
        for x,y,x2,y2,s,*_ in elements:
            if min(x,y)<-.1 or x2>1440.1 or y2>1000.1:self.notes.append(('fuori',s))

    def save(self):
        collection=self.api('variable.createCollection',name=self.slug,modes=THEMES)['id']
        for i,page in enumerate(self.pages):
            self.api('variable.setMode',ids=[page],collection=collection,mode=THEMES[i])
        for token,pair in self.colors.items():
            if not (self.bind['fill',token] or self.bind['stroke',token]): continue
            group='Gravità' if token in LEVELS else 'Macchina Zero' if token.startswith('mz-') else 'UI'
            var=self.api('variable.create',collection=collection,name=group+'/'+token,type='color',
                         values=dict(zip(THEMES,pair)))['id']
            for attr in ['fill','stroke']:
                if self.bind[attr,token]:
                    self.api('variable.bind',ids=self.bind[attr,token],field=attr,variable=var)
        for i,t in enumerate(self.hotspots):
            self.api('proto.interaction.add',id=t,dest=self.pages[1-i])
            acts=self.api('node.get',id=t)['interactions'][0]['actions']
            assert acts==[{'type':'navigate','dest':self.pages[1-i]}]
        self.api('proto.flow.add',start=self.pages[0],name=TITLES[self.m]+' · cambio tema')
        self.api('proto.settings',device='Custom size',width=1440,height=1000,background='#101014')
        self.api('select.none')
        self.api('file.saveAs',path=str(self.file))
    def build(self):
        for theme in range(2):
            self.start(theme)
            self.header()
            self.rail()
            getattr(self,'timeline'+str(self.m))()
            getattr(self,'feed'+str(self.m))()
            self.inspect_layout(theme)
        self.save()

    def check_export(self,t,png):
        with Image.open(png) as pic:
            assert pic.size==(1440,1000) and pic.format=='PNG'
            pic.verify()
        with Image.open(png) as pic:
            img=pic.convert('RGB')
        assert len(self.buttons[t])>=2
        for x,y in self.buttons[t]:
            pix=collections.Counter(img.crop((x,y,x+16,y+16)).getdata())
            hits=[pix[ImageColor.getrgb(c)] for _,c in MZ]
            assert hits==[60,27,102,43,18,2],(png,x,y,hits)
        margin=(1440-self.width)//2
        for a,b in ((0,margin),(1440-margin,1440)):
            assert img.crop((a,0,b,1000)).getcolors(1)==[(margin*1000,ImageColor.getrgb(self.colors['bande'][t]))]
        ratios=[]
        for x1,y1,x2,y2,label,ink,_ in self.texts[t]:
            region=img.crop((math.floor(x1),math.floor(y1),math.ceil(x2),math.ceil(y2)))
            bg=collections.Counter(region.getdata()).most_common(1)[0][0]
            fg=ImageColor.getrgb(ink)
            contrast=ratio(bg,fg)
            ratios.append((contrast,label))
            if contrast<4.5:self.notes.append(('contrasto',png.name,label,round(contrast,2),bg,fg))
        print(f'{png.name} · {len(self.texts[t])} testi, {len(self.buttons[t])} tasti MZ, '
              f'contrasto minimo {min(ratios)[0]:.2f}:1 ({min(ratios)[1]})',flush=True)
    def check_native(self):
        with zipfile.ZipFile(self.file) as archive:
            assert archive.testzip() is None
            doc=json.loads(archive.read('document.json'))
        nodes=doc['nodes']
        assert nodes[str(doc['pages'][0])]['children']==self.pages
        assert not doc['imageIndex']
        for t,top in enumerate(self.pages):
            root=nodes[str(top)]
            assert root['name']==THEMES[t] and root['var_modes']
            action=nodes[str(self.hotspots[t])]['interactions'][0]
            assert action['trigger']['type']=='onClick'
            assert action['actions']==[dict(type='navigate',dest=self.pages[1-t])]
            for x1,y1,x2,y2,label,_,nid in self.texts[t]:
                line=nodes[str(nid)]
                assert line['type']=='text' and line['characters']==label
                assert abs(line['width']-(x2-x1))<.1 and abs(line['height']-(y2-y1))<.1
                x=y=0
                while line['id']!=top:
                    u,v=line.get('transform',[1,0,0,1,0,0])[-2:]
                    x+=u
                    y+=v
                    line=nodes[str(line['parent'])]
                assert abs(x-x1)<.1 and abs(y-y1)<.1
        icons=[n for n in nodes.values() if n['name'].startswith('macchinazero.svg')]
        assert len(icons)==sum(map(len,self.buttons))
        for n in icons:
            assert [nodes[str(k)]['type'] for k in n['children']]==['vector']*6

    def export(self):
        self.check_native()
        info=json.loads(subprocess.check_output([CLI,'info',str(self.file),'--json',*LIMIT]))
        assert len(info['pages'])==1 and info['pages'][0]['topLevel']==2
        assert [(a['name'],a['type'],a['width'],a['height']) for a in info['pages'][0]['frames']]==[
            (n,'FRAME',1440,1000) for n in THEMES]
        assert info['images']==0 and not info['missingFonts'],info
        print(self.file.name,'·',info['nodes'],'livelli,',info['variables'],'variabili',flush=True)
        for t,theme in enumerate(THEMES):
            png=ROOT/f'M{self.m}-{theme.lower()}.png'
            subprocess.run([CLI,'export',str(self.file),'-o',str(png),'--node',theme,'--scale','1',*LIMIT],check=True)
            self.check_export(t,png)
        if self.notes:
            raise ValueError(list(dict.fromkeys(self.notes)))

def ratio(a,b):
    def lum(rgb):
        chan=(v/255 for v in rgb)
        lin=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in chan]
        return sum(k*v for k,v in zip(lin,[.2126,.7152,.0722]))
    l,h=sorted([lum(a),lum(b)])
    return (h+.05)/(l+.05)

def generate(m):
    api=MCP()
    try:
        job=News(m,api)
        job.build()
    finally:api.close()
    job.export()


if __name__=='__main__':
    verify_sample()
    for model in sys.argv[1:] or TITLES:
        generate(int(str(model).upper().removeprefix('M')))
