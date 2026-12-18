"""ZeroDayNews | ASTRA. Rigenera le tavole con FigCraft CLI 0.11.2."""
from pathlib import Path
import math, json, subprocess, sys, re, collections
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
NAMES={'A':'Cipria Glass','B':'Newsroom Split','C':'Focus Deck'}
THEMES=['Chiaro','Scuro']
SEMANTICS={
 'ink':('#2C2224','#EAF3F2'),'body':('#493B3C','#D0DDDE'),'muted':('#6E5959','#AEC0C3'),
 'hair':('#714B4D26','#CEF1FF24'),'edge':('#FFFFFFC9','#DEF8FF32'),
 'pop':('#443034','#B3EADA'),'onpop':('#FFF8F5','#153637'),
 'fav':('#BF3C55','#FE90A1'),'live':('#158362','#66D9B3'),'pulse':('#AD1F35','#FFB2AD'),
 's0':('#8952D9','#B791FF'),'s1':('#E04B55','#F27880'),'s2':('#EF8B32','#F9A35D'),'s3':('#E2B431','#F4CF63'),
 's0tx':('#6735AC','#D5BCFF'),'s1tx':('#AB263C','#FFAAAC'),'s2tx':('#9D490D','#FFBA80'),'s3tx':('#806207','#FADE87'),
 'soft':('#FFFFFF82','#E4F6FF10'),'switch':('#B59F9B','#566F78'),
 'chipbg':('#66443B11','#E2F8FF13'),'link':('#7D4242','#9DDDD2'),
 'powder':('#F5D0C5','#14282E'),'petal':('#F0C5B8','#233F46'),'rose':('#E8B5A5','#35555B'),
}
def palette(k):
    t=SEMANTICS.copy()
    if k=='B': t.update(ink=('#2D2020','#EBEEF4'),body=('#493B3B','#CCD5E0'),muted=('#6A5757','#ABB8CA'),pop=('#462C2D','#E8BDB0'),onpop=('#FFF6F4','#382D32'),link=('#884337','#F1B8AA'),powder=('#F5D0C5','#171F29'),petal=('#F0C5B8','#253140'),rose=('#E8B5A5','#374754'))
    if k=='C': t.update(ink=('#302127','#F1EFF7'),body=('#4D3D44','#DCD8E6'),muted=('#644E53','#C8C5D5'),pop=('#402A34','#EBC6BE'),onpop=('#FFF6F4','#352637'),link=('#864355','#F0B8B8'),powder=('#F5D0C5','#211F2D'),petal=('#F0C5B8','#343342'),rose=('#E8B5A5','#454457'))
    return t

class Board:

    def __init__(self,k,s):
        self.k=k
        self.inks=[]
        self.alt_inks=[]
        self.alternate=False
        self.variables={}
        self.states=[]
        self.prototypes=[]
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
        self.call('page.rename',id=pg,name=k+' · '+NAMES[k])
        self.call('page.setBackground',id=pg,color='#6B696D')

    def start(self,i):
        self.i=i
        self.root=self.call('frame.create',name=THEMES[i],x=1560*i,y=0,width=1440,height=1000,props=dict(fill=self.c('powder'),clip=True))['id']
        self.tops.append(self.root)
        self.abs[self.root]=0,0,1440,1000,THEMES[i]
        self.texts=[]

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
        for l,t,r,bot,other in self.texts:
            if min(a+tw,r)-max(a,l)>0 and min(b+th,bot)-max(b,t)>0:
                self.warnings.append(('collisione',other,ss))
        if a<0 or b<0 or a+tw>1440 or b+th>1000: self.warnings.append(('frame',ss))
        self.texts.append((a,b,a+tw,b+th,ss))
        (self.alt_inks if self.alternate else self.inks).append((self.i,n,(int(a),int(b),int(a+tw),int(b+th)),ss,self.c(color),size,w))
        return tw

    def panel(self,p,x,y,w,h,name,r=27,kind=0,clip=False):
        if self.i:
            fill=[('#2C4349E8','#1E343BF2'),('#415A61DF','#2D454CDF'),('#313141EF','#2F2D3CEE'),('#313D4CF0','#253142E6')][kind]
            stroke=gradient('#EFFBFF55','#E4FBFF22','#C4FCFF15')
        else:
            fill=[('#FFFAF8EF','#FFF9F5C4'),('#FFFFFFD8','#FFF5EEC2'),('#FFFFFFEB','#FFF9F6DB'),('#FFFFFFBE','#FFFBF9AB')][kind]
            stroke=gradient('#FFFFFF','#FFFFFFAC','#FFF9F7AD')
        fx=[frost(17),shade(self.pair('#87514120','#080D1740'),8,26,-6)]
        return self.frame(p,x,y,w,h,name,gradient(*fill),r,stroke,1,fx,clip)

    def chip(self,p,x,cy,ww,h,label,icon=None,style='soft',size=13,arr=None,rad=None,color=None,fx=None,edge=None,weight=6):
        fill,fg,st={'soft':('soft','ink','edge'),'bare':('none','ink','none'),'line':('none','body','hair'),'action':('pop','onpop','none'),'calm':('chipbg','ink','none'),'glass':(self.pair('#FFFFFF88','#F0F6FF11'),'ink','edge')}[style]
        fg=color or fg
        q=self.frame(p,x,cy-h/2,ww,h,label or icon,fill,h/2 if rad is None else rad,edge or st,1,fx)
        ic=size+4
        adj=ic+7
        if not label:
            self.icon(q,icon,ww/2,h/2,ic,fg)
        else:
            avail=ww-(adj if icon else 0)-(ic+4 if arr else 0)
            center=ww/2+(adj if icon else 0)/2-(ic+4 if arr else 0)/2
            tw=self.txt(q,center,h/2,label,size,weight,fg,avail-7,'c')
            if icon:self.icon(q,icon,center-tw/2-7-ic/2,h/2,ic,fg)
            if arr:self.icon(q,arr,center+tw/2+4+ic/2,h/2,ic,fg)
        return q

    def heart(self,p,x,y,yes=False,size=21):
        self.icon(p,'heart',x,y,size,'fav' if yes else 'muted',1.8,yes)

    def brand(self,p,x,y,fs=24):
        k=fs/24
        z=self.frame(p,x,y-18*k,38*k,36*k,'Marchio · zero barrato')
        self.path(z,transform('M6 30 C-.5 23 3 9 12 4 Q20 -.5 29 4 L23.5 10 C17 6.8 8 15 11 24 Z M31 6 C38 13 34 27 25 32 Q17 36.5 8 32 L13.5 26 C20 29.2 29 21 26 12 Z',0,0,k),'Zero','ink')
        self.path(z,transform('M2 34 L29 2 L36 2 L9 34 Z',0,0,k),'Taglio',self.pair('#AC4552','#F1AB9C'))
        self.txt(p,x+46*k,y,'ZeroDayNews',fs,7,'ink',ls=-fs*.055)

    def live(self,p,x,y,stamp='23:50',col='body'):
        self.dot(p,x,y,15,self.tint('live',.13))
        self.dot(p,x,y,7.5,'live')
        a=self.txt(p,x+13,y,'Live',13,6,col)
        self.txt(p,x+20+a,y,'·  '+stamp,13,5,col)

    def prefs(self,p,x,y,gear=True,shape=0):
        lang=self.frame(p,x,y-19,78,38,'Lingua · italiano','soft',shape or 19,'edge')
        self.box(lang,4,4,34,30,self.pair('#FFFFFFDF','#EEF9FF28'),shape-4 if shape else 15,fx=[shade('#2412241F',1,5,-1)],name='Lingua corrente')
        self.txt(lang,21,19,'IT',12,7,'ink',align='c')
        self.txt(lang,56,19,'EN',12,5,'body',align='c')
        self.themes.append(self.chip(p,x+87,y,38,38,'','moon' if self.i else 'sun',style='glass',size=16,rad=shape or 19))
        if gear:self.chip(p,x+134,y,38,38,'','gear',style='glass',size=16,rad=shape or 19)

    def search(self,p,x,y,ww,h=52,r=26,filter=True,flat=False):
        q=self.frame(p,x,y-h/2,ww,h,'Ricerca e comandi',self.pair('#FFFEFCDD','#EBF7FF13') if flat else self.pair('#FFFFFFAB','#C0E6F011'),r,'hair' if flat else 'edge',1,[] if flat else [glass(9),frost(12),shade(self.pair('#723D352B','#08131E50'),6,22,-4)])
        self.icon(q,'search',25,h/2,21,'body',2.1)
        end=ww-130 if filter else ww-34
        self.txt(q,46,h/2,'Cerca tra notizie, CVE, fonti…',15,4,self.pair('muted','body'),end-63)
        self.box(q,end-11,h/2-11,23,22,'chipbg',6,'hair',.8,name='Tasto')
        self.txt(q,end+.5,h/2,'/',13,5,self.pair('muted','ink'),align='c',font=1)
        if filter:
            self.rule(q,ww-102,h/2-12,1,24)
            self.chip(q,ww-99,h/2,90,h-12,'Filtri','filter','bare',14)

    def toggle(self,p,x,cy,label='',right=False):
        if label:self.txt(p,x,cy,label,13,5,'body') if right else self.txt(p,x+42,cy,label,13,5,'body')
        tx=x+164 if right else x
        self.box(p,tx,cy-9.5,33,19,'switch',9.5,name='Interruttore · spento')
        self.dot(p,tx+9.5,cy,15,'#FFFDFC',fx=[shade('#15132035',1,3)])

    def state(self,node,key):
        self.call('variable.bind',ids=[node],field='visible',variable=self.variables[key])
        self.states.append((node,key))

    def click(self,node,**fields):
        actions=[dict(type='setVariable',variable=self.variables[k],value=v) for k,v in fields.items()]
        self.call('proto.interaction.add',id=node,trigger={'type':'onClick'},actions=actions)
        self.prototypes.append((node,actions))

    def details(self):
        # Il dettaglio sostituisce la singola scheda, mantenendo posizione e ingombro.
        self.state(self.brief,'Sintesi')
        self.click(self.expand,Dettaglio=True,Sintesi=False)
        x,y,w,h,_=self.abs[self.brief]
        normal=self.texts
        self.alternate=True
        self.texts=[row for row in normal if row[2]<=x or row[3]<=y or row[0]>=x+w or row[1]>=y+h]
        deck=self.k=='C'
        if deck:
            q=self.panel(self.root,x,y,w,h,'Scheda · dettaglio DPS',22,2)
            offset=22
        else:
            q=self.frame(self.root,x,y,w,h,'Riga · dettaglio DPS')
            offset=67 if self.k=='A' else 0
            if self.k=='A':self.ident(q,'DPS',25,48.5,46)
        self.txt(q,offset,26 if deck else 18,'DPS Telecom   ·   4 CVE',15 if deck else 14,6,'ink')
        close=self.frame(q,w-55 if deck else w-32,10 if deck else 3,32,32,'Torna alla notizia','chipbg',16)
        self.path(close,'M11 11 L21 21 M11 21 L21 11','Chiudi','none','body',1.7)
        self.click(close,Dettaglio=False,Sintesi=True)
        for j,(code,score) in enumerate([('134911','9.8'),('140328','8.8'),('134906','8.7'),('134590','7.0')]):
            sev=int(j>0)
            if deck:
                cy=67+35*j
                self.rule(q,22,cy-18,435)
                self.txt(q,22,cy,'CVE-2026-'+code,13.5,5,'body',168,font=1,ls=-.2)
                self.txt(q,308,cy,self.levels[sev],13,6,'s'+str(sev)+'tx')
                self.score(q,400,cy,sev,score)
            else:
                col=(w-offset)/4
                left=offset+col*j
                if j:self.rule(q,left-18,37,1,47)
                self.txt(q,left,45,'CVE-2026-'+code,13,5,'body',col-30,font=1,ls=-.2)
                self.txt(q,left,73,self.levels[sev],13,6,'s'+str(sev)+'tx')
                self.score(q,left+63,73,sev,score)
        self.state(q,'Dettaglio')
        self.texts=normal
        self.alternate=False

    def edition(self,p,method):
        normal=self.texts
        self.texts=[]
        self.alternate=True
        method(p,True)
        self.texts=normal
        self.alternate=False
        method(p,False)

    def turn(self,q,x,y,second):
        target=self.frame(q,x-18,y-18,36,36,'Cambia Breaking','#FFFFFF01',18)
        self.click(target,Prima=second,Seconda=not second)

    def build(self):
        coll=self.call('variable.createCollection',name='Prototipo')['id']
        for field in (['Dettaglio','Sintesi'] if self.k=='B' else ['Dettaglio','Sintesi','Prima','Seconda']):
            self.variables[field]=self.call('variable.create',collection=coll,name=field,type='boolean',value=(field in ('Prima','Sintesi')))['id']
        for i in (0,1):
            self.start(i)
            getattr(self,'view_'+self.k)()
            self.details()
            print(self.k,THEMES[i],len(self.texts),'testi',len(self.warnings),'avvisi',flush=True)
            if self.warnings: print(*self.warnings[:25],sep='\n',flush=True)
            assert not self.warnings, self.warnings
        group=self.call('variable.createCollection',name='ZeroDayNews · '+NAMES[self.k],modes=THEMES)['id']
        for i,top in enumerate(self.tops):
            self.call('variable.setMode',ids=[top],collection=group,mode=THEMES[i])
        for token,(day,night) in self.pal.items():
            tokenname={'ink':'Testo/Primario','body':'Testo/Corpo','muted':'Testo/Secondario','link':'Testo/Link','pop':'Azione/Fondo','onpop':'Azione/Testo','edge':'Vetro/Bordo','soft':'Vetro/Controlli','hair':'Vetro/Divisore','chipbg':'Vetro/Tinta','powder':'Base/Cipria','petal':'Base/Petalo','rose':'Base/Rosa'}.get(token,token)
            if re.match('s[0-3]',token):tokenname='Gravità/'+['Critica','Alta','Media','Bassa'][int(token[1])]+(' testo' if 'tx' in token else '')
            v=self.call('variable.create',collection=group,name=tokenname,type='color',values={'Chiaro':day,'Scuro':night})['id']
            for field in ('fill','stroke'):
                nodes=self.bindings[field,token]
                if nodes:self.call('variable.bind',ids=nodes,field=field,variable=v)
        for i,node in enumerate(self.themes):
            self.call('proto.interaction.add',id=node,dest=self.tops[1-i])
        self.call('proto.flow.add',start=self.tops[0],name=NAMES[self.k]+' · Tema')
        self.call('proto.settings',device='Custom size',width=1440,height=1000,background='#24242A')
        self.call('select.none')
        path=ROOT/f"ZeroDayNews-{self.k}-{NAMES[self.k].replace(' ','-')}.figcraft"
        print(self.stats,self.call('file.saveAs',path=str(path)),flush=True)
        return path


    # Notizie e conteggi congelati alla selezione del 17 dicembre (data.js).
    rows=[
        ('Cisco','The Register','Vulnerabilità','23:32','Cisco, sotto attacco i firewall ASA e FTD','131524',0,'10.0',True),
        ('Booking','BleepingComputer','Data breach','20:19','Booking.com, esposti i documenti di identità dei clienti dopo la violazione di un fornitore',None,0,'',True),
        ('Redis','SecurityWeek','Data breach','14:41','Redis, violati i sistemi di sviluppo ed esposti i dati dei clienti',None,0,'',False),
        ('DPS','CISA','OT & ICS','12:00','DPS Telecom, nuovo avviso di CISA per i sistemi NetGuardian','134911',0,'9.8',False),
        ('Drupal','CISA KEV','Vulnerabilità','12:00','Drupal Core entra nel catalogo KEV di CISA','154269',2,'5.3',True)
    ]
    days=[(17,'Gio',73,[12,7,2,0]),(16,'Mer',44,[9,4,1,0]),(15,'Mar',13,[3,0,0,0]),(14,'Lun',9,[0]*4),(13,'Dom',0,[0]*4),(12,'Sab',1,[0]*4),(11,'Ven',4,[1,2,0,0]),(10,'Gio',7,[1,2,1,0])]
    cves=[('Cisco ASA / FTD','131524',0,'10.0'),('DPS NetGuardian','134911',0,'9.8'),('Lantronix EDS5000','147700',1,'8.3'),('Drupal Core','154269',2,'5.3')]
    levels=['Critica','Alta','Media','Bassa']

    def ident(self,p,brand,x,y,size=42):
        # Pittogrammi interamente composti da forme native.
        bg={'Cisco':('#D9EFFB','#21475D'),'Booking':('#173C8D','#214DA5'),'Redis':('#FFE1DB','#573640'),'DPS':('#E1E3F8','#353D61'),'Drupal':('#D0E8FF','#214260')}
        q=self.frame(p,x-size/2,y-size/2,size,size,'Prodotto · '+brand,self.pair(*bg[brand]),size*.29,self.pair('#47292A0B','#FFFFFF1C'))
        k=size/42
        if brand=='Cisco':
            for j,h in enumerate((5,11,17,10,5,10,17,11,5)):
                self.box(q,(6+j*3.5)*k,(21-h/2)*k,2.1*k,h*k,self.pair('#0770AC','#73D0FD'),k,name='Cisco')
        elif brand=='Booking':
            self.txt(q,18*k,20.5*k,'B',24*k,7,'#FFFFFF',align='c')
            self.dot(q,29*k,27*k,4.6*k,'#52CCFF')
        elif brand=='Redis':
            for j in (2,1,0):
                self.path(q,transform('M6 17 L20 11 Q21 10.5 22 11 L36 16 L36 19 L22 25 Q21 25.5 20 25 L6 20 Z',0,(j*5-2)*k,k),'Redis · spessore','#BA2F39' if not self.i else '#DE4548')
                self.path(q,transform('M6 17 L20 11 Q21 10.5 22 11 L36 16 L22 22 Q21 22.5 20 22 Z',0,(j*5-2)*k,k),'Redis · piano',self.pair('#E74842','#FF776A'))
            self.path(q,transform('M13 15 L17 13 L22 15 L17 17 Z M23 14 L27 12 L31 14 L27 16 Z M17 11 L20 10 L24 11 L21 12 Z',0,0,k),'Dati','#FFF2ED')
        elif brand=='DPS':self.icon(q,'chip',size/2,size/2,24*k,self.pair('#52599F','#B8BDFB'))
        else:self.path(q,transform('M21 5 C20 11 8 15 9 25 C10 39 33 39 33 25 C33 15 23 11 21 5 Z',0,0,k),'Drupal','#3596D6')

    def meta(self,p,x,y,source,cat,time,sz=13):
        for j,s in enumerate([source,cat,time]):
            nxt=self.txt(p,x,y,s,sz,6 if j==0 else 5,'body' if j==0 else 'muted')
            x+=nxt
            if j<2:
                self.dot(p,x+10,y,3,self.tint('muted',.58))
                x+=20
        return x

    def score(self,p,x,y,sev,score,ww=55):
        q=self.frame(p,x,y-11,ww,22,self.levels[sev]+' · CVSS '+score,self.tint('s'+str(sev),.14 if self.i else .12),7)
        self.dot(q,11,11,6.5,'s'+str(sev))
        self.txt(q,(ww+12)/2,11,score,12,7,'s'+str(sev)+'tx',align='c')

    def badges(self,p,x,y,n,compact=False):
        brand,source,cat,tm,title,cv,sev,score,fav=self.rows[n]
        if not cv:
            self.icon(p,'story',x+8,y-1,15,'link')
            self.txt(p,x+22,y,'La vicenda  ·  '+('3' if n==1 else '4')+' notizie',12.5,6,'link')
            return
        x+=self.txt(p,x,y,'CVE-2026-'+cv,12.5,5,'body',font=1,ls=-.2)+10
        key='s'+str(sev)
        label=self.levels[sev]+'  '+score
        width=[102,86,88,87][sev]
        q=self.frame(p,x,y-11,width,22,label,self.tint(key,.13),7)
        self.dot(q,11,11,6.5,key)
        self.txt(q,(width+12)/2,11,label,12,6,key+'tx',width-19,'c')
        x+=width+7
        if n==3:
            self.expand=self.chip(p,x,y,66,22,'+3 CVE',style='calm',size=12,rad=7)
            x+=77
        else:
            self.chip(p,x,y,48,22,'PoC',style='calm',size=12,rad=7)
            x+=59
        if compact:return
        self.rule(p,x+3,y-7,1,14)
        self.icon(p,'copy',x+23,y,16,'link')
        self.txt(p,x+37,y,'Copia prompt fix',12.5,6,'link')

    def breaklabel(self,p,x,y,pill=False,over=False):
        fg='#FFD1CA' if over else 'pulse'
        if pill:
            q=self.frame(p,x,y-14,114,28,'Breaking',self.tint('pulse',.11) if not over else '#FF8F8F26',14)
            x,y,p=10,14,q
        self.icon(p,'bolt',x+8,y,16,fg,1.9,True)
        self.txt(p,x+22,y,'BREAKING',12,7,fg,ls=.75)

    def legend(self,p,x,y,ww):
        for i,k in enumerate(self.levels):
            a=x+[0,.276,.496,.758][i]*ww
            self.dot(p,a+4,y,8,'s'+str(i))
            self.txt(p,a+13,y,k,12,5,'body')

    def ticks(self,p,x,y,vals,step=5,high=16):
        for i,n in enumerate(vals):
            for j in range(n):
                self.box(p,x,y-high/2,step*.63,high,'s'+str(i),step*.31,name='Tacca · '+self.levels[i])
                x+=step
        return x

    def timeline_item(self,p,x,y,n,w):
        product,cve,sv,score=self.cves[n]
        self.box(p,x,y-16,3.5,32,'s'+str(sv),2,name='Gravità · '+self.levels[sv])
        self.txt(p,x+13,y-9,product,13.5,6,'ink',w-88)
        self.txt(p,x+13,y+10,'CVE-2026-'+cve,12,5,'muted',w-88,font=1,ls=-.22)
        self.score(p,x+w-55,y,sv,score)

    def mainbg(self):
        k=self.k
        base=self.frame(self.root,0,0,1440,1000,'Atmosfera',clip=True)
        a,b,c=map(self.c,('powder','petal','rose'))
        tops={'A':('#FFF3EA','#102027'),'B':('#F9E4DC','#202B38'),'C':('#FDEBE3','#211F2C')}
        self.box(base,0,0,1440,1000,gradient(self.pair(*tops[k]),a,b,c,a,a=self.pair((.1,.3),(0,1)),b=self.pair((.95,.83),(.97,.03))),name='Luce diagonale')
        if k=='A':
            self.path(base,'M0 680 C320 693 665 650 930 286 Q1055 117 1440 48 L1440 1000 L0 1000 Z','Onda · vetro',gradient(self.pair('#FFFFFF83','#92E6E530'),self.pair('#FFF2ED00','#9BDBF600'),a=(.6,.1),b=(.7,.58)),self.pair('#FFFFFF91','#B0ECF123'),1.3)
            self.path(base,'M0 0 L530 0 C322 35 460 181 0 249 Z','Velo superiore',gradient(self.pair('#EB997F88','#5AB3AA47'),self.pair('#F5D0C500','#90D0E000')))
            self.dot(base,410,588,536,self.pair('#E3957DA0','#45878C55'),fx=[soft(132)],name='Diffusione')
            self.dot(base,1310,784,540,self.pair('#FFEEE9C9','#325768CE'),fx=[soft(137)],name='Riflesso')

    def crystal(self,p,second):
        # Prisma esagonale, facce separate e bordo estruso.
        q=self.frame(p,383,5,249,273,'Illustrazione · cristallo')
        coral=self.pair('#BD533C','#76D5C9')
        for j in range(13):
            y=258-j*9
            self.path(q,f'M1 {y} C112 {y-24} 92 {y-87-j*5} 249 {y-97-j*7}','Rifrazione '+str(j+1),'none',self.pair('#FFFFFF87','#AFFDFE35'),1)
        self.create('ellipse',q,38,203,'Ombra diffusa',self.pair('#A3463850','#021B274D'),172,41,fx=[soft(15)])
        face='M107 26 Q115 20 124 23 L199 52 Q211 57 211 68 L206 158 Q205 167 196 174 L131 223 Q121 230 111 226 L40 193 Q30 188 30 177 L34 91 Q34 82 43 75 Z'
        for dx,dy,col in [(12,13,('#AD5038B9','#153A46F4')),(9,10,('#F38467','#396B76')),(6,7,('#FFD3BD','#A2DED5'))]:
            self.path(q,transform(face,dx,dy,1),'Bordo ottico',gradient(self.pair(*col),self.pair('#FFF7EA','#69BEB8'),self.pair('#DD7152','#286071'),self.pair('#FFE7D6','#86DDD4'),self.pair(*col),a=(0,.7),b=(1,.6)),self.pair('#FFE0CFC9','#ABD9DEAA'),1)
        self.path(q,face,'Faccia principale',gradient(*self.pair(['#FFFAF1','#FFD9C4','#F19B83','#FFCAB4','#FFFBF7'],['#B2F1E6','#457E88','#285E6D','#427B82','#ABF4E6']),a=(.14,.02),b=(.9,.97)),'#FFF5EAEE',2)
        self.path(q,'M43 84 L117 29 L120 125 L34 181 Z','Faccetta sinistra',gradient('#FFFFFFA8','#FFFFFF00'))
        self.path(q,'M120 125 L205 61 L201 162 L123 219 Z','Faccetta destra',gradient(opacity(coral,.28),'#FFFFFF51'))
        inner=transform(face,18,18,.85)
        self.path(q,inner,'Smusso interno',gradient(*self.pair(['#FFDFCAAE','#F3866C91','#FFF0D7D1'],['#D3FFF137','#195B63B5','#8AD5D665'])),gradient('#FFFFFFEA',opacity(coral,.85),'#FFFFFFEE'),2.1)
        self.path(q,'M45 145 Q68 138 127 89 Q164 58 193 64 L121 43 L49 94 Z','Luce radente',gradient('#FFFFFF57','#FFFFFF00'))
        # Monogramma inciso, inclinato con la faccia.
        mark='M103 101 L103 141 C103 163 75 165 72 146 M162 99 C155 83 126 86 126 104 C126 124 162 108 162 130 C162 148 132 154 123 136'
        if second:mark='M74 113 L119 83 L164 99 Z M86 126 L86 155 M119 121 L119 150 M152 116 L152 145 M73 169 L164 155'
        self.path(q,transform(mark,0,2,1),'Simbolo · ombra','none',self.pair('#A8433269','#092C3BCC'),11)
        self.path(q,mark,'Simbolo · rilievo','none',gradient('#FFFEFA','#FFF7F0','#FFFDFB'),10)
        self.path(q,'M42 79 L110 27 Q117 22 124 25 L169 42 M34 147 L36 94 M148 207 L195 172','Riflessi','none','#FFFFFFF0',2.4)

    def hero_a(self,p,second):
        q=self.frame(p,46,158,636,310,'Apertura · '+('2 di 2' if second else '1 di 2'),gradient(*self.pair(['#FFFBF9','#FFEEE8','#FFDDCC','#F4A78F'],['#273D43','#263F46','#29555E','#38757A']),a=(0,.8),b=(1,.33)),28,'edge',1.2,[frost(),shade(self.pair('#A84C372E','#06192255'),9,29,-7)],True)
        self.crystal(q,second)
        self.breaklabel(q,26,38,True)
        if second:
            self.txt(q,157,38,'Data breach',13,6,'body')
            self.txt(q,26,91,'USA, violato il sistema\ndi allerta della Giustizia',31,7,'ink',377,lh=38,ls=-1.24)
            self.meta(q,27,174,'The Hacker News','17 dic','08:01')
            self.txt(q,27,207,'Il Dipartimento conferma l’accesso al sistema.',13.5,5,'body')
            self.icon(q,'story',35,230,15,'link')
            self.txt(q,50,230,'La vicenda  ·  6 notizie',13.5,6,'link')
        else:
            self.txt(q,157,38,'Vulnerabilità',13,6,'body')
            self.txt(q,26,91,'Node.js 26, falla critica\nin JSON.parse()',34,7,'ink',377,lh=38,ls=-1.38)
            self.meta(q,27,174,'The Hacker News','17 dic','19:48')
            self.icon(q,'pen',35,207,16,'link')
            self.txt(q,50,207,'Nota',13.5,7,'link')
            self.txt(q,90,207,'Priorità alle API esposte che elaborano',13.5,5,'body')
            self.txt(q,50,227,'dati JSON da fonti esterne.',13.5,5,'body')
        self.chip(q,26,270,178,38,'Leggi la notizia',style='action',size=14,arr='open')
        self.heart(q,231,270,False,22)
        self.chip(q,482,270,31,31,'','prev','glass',11)
        self.txt(q,542,270,'2 / 2' if second else '1 / 2',13,6,'body',align='c')
        self.chip(q,571,270,31,31,'','next','glass',11)
        self.turn(q,497.5,270,second)
        self.turn(q,586.5,270,second)
        self.state(q,'Seconda' if second else 'Prima')

    def ring(self,p,x,y):
        for _n,ang,amt,key in [(1,-90,12,0),(2,-90+12/21*360,7,1),(3,-90+19/21*360,2,2)]:
            alpha=math.radians(ang+3)
            beta=math.radians(ang+amt/21*360-3)
            pos=lambda a,r:f'{x+r*math.cos(a):.2f} {y+r*math.sin(a):.2f}'
            flag=int(beta-alpha>math.pi)
            path=f'M{pos(alpha,62)} A62 62 0 {flag} 1 {pos(beta,62)} L{pos(beta,47)} A47 47 0 {flag} 0 {pos(alpha,47)} Z'
            self.path(p,path,str(amt)+' · '+self.levels[key],'s'+str(key))
        self.txt(p,x,y-8,'21',33,7,'ink',align='c',lh=37)
        self.txt(p,x,y+20,'CVE',12,6,'muted',align='c',ls=.65)

    def summary_a(self,p):
        q=self.panel(p,702,158,310,310,'02 · Gravità delle CVE')
        self.icon(q,'shield',34,38,21)
        self.txt(q,54,38,'CVE del giorno',19,6)
        self.icon(q,'next',275,38,17,'muted')
        self.ring(q,87,151)
        for j,(label,n) in enumerate(zip(['Critiche','Alte','Medie','Basse'],[12,7,2,0])):
            y=101+j*33
            self.dot(q,175,y,8,'s'+str(j))
            self.txt(q,188,y,label,13.5,5,'body')
            self.txt(q,284,y,str(n),14,6,'ink',align='r')
        self.rule(q,24,239,262)
        self.icon(q,'code',34,273,19,'body')
        self.txt(q,54,273,'5 notizie con PoC',14,6)
        self.icon(q,'go',275,273,18,'body')

    def feed_a(self,p):
        q=self.panel(p,46,488,966,470,'03 · Ultime notizie')
        self.txt(q,27,37,'Ultime notizie',21,7)
        self.icon(q,'sort',812,37,17,'body')
        self.txt(q,830,37,'Più recenti',13.5,5,'body')
        self.icon(q,'down',930,37,16,'body')
        for n,(brand,source,cat,tm,title,cv,sev,score,fav) in enumerate(self.rows[:4]):
            top=69+n*98
            self.rule(q,26,top,914)
            a=self.frame(q,24,top+1,918,97,'Notizia · '+brand)
            if n==3:self.brief=a
            self.ident(a,brand,25,48.5,46)
            self.meta(a,67,21,source,cat,tm,12.5)
            self.txt(a,67,48,title,16.5 if n!=1 else 16,6,'ink',759,ls=-.33)
            self.badges(a,67,76,n)
            self.heart(a,846,48,fav,21)
            self.icon(a,'open',893,48,19,'muted')

    def timeline_a(self,p):
        q=self.panel(p,1032,158,362,800,'04 · Timeline per giorno')
        self.txt(q,25,37,'Timeline CVE',21,7)
        self.chip(q,292,37,40,36,'','calendar','calm',15,rad=13)
        self.legend(q,26,82,312)
        self.rule(q,25,111,312)
        self.rule(q,33,145,1.4,602)
        self.dot(q,34,148,19,self.tint('s0',.18))
        self.dot(q,34,148,11,'s0',self.pair('#FFFAF8','#32454B'),2)
        self.txt(q,55,148,'17 dic 2026',17,7)
        self.txt(q,334,148,'73 notizie',13,5,'muted',align='r')
        self.ticks(q,56,183,[12,7,2,0],8,20)
        self.txt(q,334,183,'21 CVE',14,6,'ink',align='r')
        a=self.frame(q,53,211,284,244,'17 dicembre · CVE in evidenza',self.pair('#FFFDFBAD','#0F242F62'),18,'edge')
        for j in range(4):self.timeline_item(a,16,30+50*j,j,251)
        self.rule(a,16,204,252)
        self.txt(a,17,224,'Tutte le 21 CVE',13,6,'link')
        self.icon(a,'go',258,224,17,'link')
        for j,(d,day,num,vals) in enumerate(self.days[1:7]):
            y=496+50*j
            self.dot(q,34,y,9,self.pair('#B69991','#79949B'),self.pair('#FFFAF8','#263E45'),1.5)
            self.txt(q,55,y,str(d)+' dic',14,6,'body')
            if sum(vals):
                self.ticks(q,131,y,vals,7,15)
                self.txt(q,334,y,str(sum(vals))+' CVE',13,6,'body',align='r')
            else:
                self.txt(q,334,y,('Nessuna notizia' if not num else f'{num} '+('notizie' if num>1 else 'notizia')+'  ·  0 CVE'),12.5,5,'muted',align='r')
            if j<5:self.rule(q,55,y+25,280)

    def view_A(self):
        self.mainbg()
        p=self.root
        self.brand(p,46,55,25)
        self.search(p,362,55,658,56,28)
        self.live(p,1085,55)
        self.prefs(p,1222,55)
        q=self.frame(p,46,97,1348,42,'Filtri rapidi e periodo')
        self.chip(q,0,21,134,40,'Selezione','news','action',13.5)
        self.chip(q,140,21,117,40,'Preferiti','heart','bare',13.5)
        self.rule(q,270,10,1,22)
        for x,w,label in [(288,124,'Categorie'),(417,104,'Genere'),(528,91,'Fonti')]:
            self.chip(q,x,21,w,36,label,style='bare',size=14,arr='down',weight=5)
        self.rule(q,644,10,1,22)
        self.toggle(q,674,21,'Solo con PoC')
        self.toggle(q,845,21,'Mostra scartate')
        self.chip(q,1124,21,224,38,'Gio 17 dicembre 2026','calendar','glass',13,arr='down')
        self.edition(p,self.hero_a)
        self.summary_a(p)
        self.feed_a(p)
        self.timeline_a(p)


    def rail_b(self,p):
        q=self.frame(p,0,0,252,972,'Navigazione e filtri',gradient(*self.pair(['#FFF8F486','#F5D0C58A','#FCE7DFAD'],['#374450C9','#202B38C9','#1E2835D9'])),fx=[frost(20)])
        self.brand(q,22,42,23)
        self.rule(q,251,0,1,972)
        for j,(label,ic,n) in enumerate([('Selezione','news',73),('Da non perdere','bolt',12),('Preferiti','heart',2)]):
            y=112+j*43
            if not j:self.box(q,14,y-20,224,40,'pop',12,name='Vista selezionata')
            fg='onpop' if not j else 'body'
            self.icon(q,ic,36,y,18,fg)
            self.txt(q,57,y,label,14,6 if not j else 5,fg)
            self.txt(q,220,y,str(n),13,6 if not j else 5,fg,align='r')
        self.rule(q,23,235,204)
        self.icon(q,'filter',33,267,19,'ink')
        self.txt(q,55,267,'Filtri',17,7)
        self.txt(q,224,267,'Azzera',12.5,5,'muted',align='r')
        self.toggle(q,26,310,'Solo con PoC',True)
        self.toggle(q,26,349,'Mostra scartate',True)
        self.rule(q,23,382,204)
        self.txt(q,26,410,'CATEGORIE',11.5,7,'muted',ls=.98)
        self.icon(q,'up',216,410,15,'body')
        for j,(label,ic,n) in enumerate([('Malware','bug',22),('Vulnerabilità','shield',20),('OT & ICS','chip',9),('Data breach','database',7),('Policy e privacy','folder',5)]):
            y=449+37*j
            self.icon(q,ic,35,y,17.5,'body')
            self.txt(q,56,y,label,14,5,'body')
            self.txt(q,221,y,str(n),13,5,'muted',align='r')
        self.txt(q,56,636,'Altre 5 categorie',13,6,'link')
        self.icon(q,'down',187,636,15,'link')
        self.rule(q,23,666,204)
        for j,(s,ic) in enumerate([('Genere','stack'),('Fonti','signal'),('Periodo','calendar')]):
            y=698+j*44
            self.icon(q,ic,35,y,18,'body')
            self.txt(q,56,y,s,14,6,'body')
            self.icon(q,'down',216,y,16,'body')
        self.rule(q,23,850,204)
        for j,(s,ic) in enumerate([('Come funziona','info'),('Impostazioni','gear')]):
            self.icon(q,ic,35,887+j*42,18,'body')
            self.txt(q,56,887+j*42,s,14,5,'body')

    def upper_b(self,p):
        q=self.frame(p,252,0,1160,82,'Comandi e data',self.pair('#FFFFFF70','#F2F7FF04'),fx=[glass(5),frost()])
        self.search(q,34,41,525,44,13,False,True)
        self.chip(q,581,41,224,44,'Gio 17 dicembre 2026','calendar','line',13.5,'down',13)
        self.live(q,864,41)
        self.prefs(q,1000,41,False,12)
        self.rule(q,0,81,1160)

    def breaking_b(self,p):
        a=self.frame(p,288,104,724,265,'Apertura · due Breaking')
        self.breaklabel(a,0,15)
        self.rule(a,113,13,611,2,'pulse')
        self.txt(a,0,48,'19:48',13,5,'muted',font=1)
        self.txt(a,67,48,'The Hacker News',13,6,'body')
        self.dot(a,186,48,3,'muted')
        self.txt(a,197,48,'Vulnerabilità',13,5,'muted')
        self.heart(a,660,48,size=19)
        self.icon(a,'open',710,48,18,'muted')
        self.txt(a,0,92,'Una falla critica in JSON.parse() mette\na rischio le API di Node.js 26',36,7,'ink',724,ls=-1.05,font=2,lh=39)
        self.box(a,0,166,3,22,'link',1.5,name='Nota editoriale')
        self.txt(a,14,177,'Nota',14,7,'link')
        self.txt(a,56,177,'La priorità va ai servizi che elaborano dati JSON da fonti esterne.',14,5,'body',645)
        self.rule(a,0,203,724)
        self.txt(a,0,234,'08:01',13,5,'muted',font=1)
        self.txt(a,67,222,'Attacco al sistema di allerta del Dipartimento di Giustizia USA',16.5,6,'ink',577)
        self.txt(a,67,247,'The Hacker News   ·   Data breach',12.5,5,'muted')
        self.txt(a,303,247,'La vicenda  ·  6 notizie',12.5,6,'link')
        self.heart(a,660,234,size=19)
        self.icon(a,'open',710,234,18,'muted')

    def wire_b(self,p):
        q=self.frame(p,288,390,724,559,'Notiziario · ordine di pubblicazione')
        self.rule(q,0,0,724,1.5,'ink')
        self.txt(q,0,32,'Ultime notizie',21,7,'ink')
        self.txt(q,173,32,'73 selezionate',13,5,'muted')
        self.icon(q,'sort',590,32,16,'body')
        self.txt(q,605,32,'Più recenti',13,5,'body')
        self.icon(q,'down',710,32,15,'body')
        for n,(brand,source,cat,tm,title,cv,sev,score,fav) in enumerate(self.rows):
            start=[60,155,272,367,462][n]
            self.rule(q,0,start,724)
            a=self.frame(q,0,start+1,724,115 if n==1 else 94,'Dispaccio · '+brand)
            if n==3:self.brief=a
            self.txt(a,0,22,tm,13,5,'muted',font=1)
            t=self.txt(a,67,22,source,12.5,6,'body')
            self.dot(a,77+t,22,3,'muted')
            self.txt(a,87+t,22,cat,12.5,5,'muted')
            if n==1:title=title.replace(' clienti dopo',' clienti\ndopo')
            self.txt(a,67,47,title,17,6,'ink',563,ls=-.33,lh=22)
            yy=57 if n==1 else 47
            self.heart(a,660,yy,fav if n<4 else False,19)
            self.icon(a,'open',710,yy,18,'muted')
            self.badges(a,67,96 if n==1 else 74,n)

    def timeline_b(self,p):
        self.rule(p,1044,112,1,827)
        q=self.frame(p,1073,104,308,838,'Cronologia e indice delle CVE')
        self.txt(q,0,15,'Timeline CVE',20,7)
        self.icon(q,'calendar',296,15,19,'body')
        self.legend(q,1,54,302)
        self.rule(q,9,101,1.5,304)
        for n,(d,day,num,v) in enumerate(self.days[:7]):
            cy=101+50*n
            if n==0:
                self.box(q,0,cy-20,308,40,'chipbg',10,name='Giorno selezionato')
            self.dot(q,10,cy,9 if n else 11,self.pair('#BBA39E','#8794AA') if n else 'link',self.pair('#FDF7F4','#242E3C'),1.8)
            self.txt(q,25,cy,str(d)+' dic'+(' 2026' if not n else ''),13 if n else 12.5,6 if not n else 5,'body',96)
            if sum(v):
                self.ticks(q,114,cy,v,5.45,17)
                self.txt(q,299,cy,str(sum(v))+' CVE',12.5,6,'ink' if not n else 'body',align='r')
            else:self.txt(q,299,cy,'Nessuna notizia' if not num else f'{num} '+('notizie' if num>1 else 'notizia')+'  ·  0 CVE',12.5,5,'muted',align='r')
        self.rule(q,0,444,308,1.5,'ink')
        self.txt(q,0,479,'17 dicembre',23,7,'ink',ls=-.6,font=2)
        self.txt(q,308,479,'21 CVE',14,6,'body',align='r')
        self.txt(q,0,510,'12 critiche, 7 alte, 2 medie',13.5,5,'muted')
        for j in range(4):
            self.timeline_item(q,1,555+62*j,j,305)
            if j<3:self.rule(q,1,586+62*j,305)
        self.chip(q,1,814,306,42,'Tutte le CVE del giorno',style='calm',size=13.5,arr='go',rad=12,color='link')

    def view_B(self):
        self.mainbg()
        q=self.frame(self.root,14,14,1412,972,'Redazione',self.pair('#FFFBF9ED','#1D2734EE'),24,'edge',1,[frost(20),shade(self.pair('#914E3D33','#0B111B47'),4,19,-6)],True)
        self.rail_b(q)
        self.upper_b(q)
        self.breaking_b(q)
        self.wire_b(q)
        self.timeline_b(q)


    def header_c(self):
        p=self.root
        q=self.frame(p,36,22,1368,72,'Barra di navigazione',self.pair('#FFFDFC83','#EEECFF0F'),24,'edge',1,[glass(7),frost(17),shade(self.pair('#6333331C','#15112437'),5,17,-4)])
        self.brand(q,23,36,24)
        self.rule(q,252,19,1,34)
        self.chip(q,277,36,121,37,'Selezione','grid','action',13)
        self.chip(q,409,36,114,37,'Preferiti','heart','bare',13.5)
        self.search(q,560,36,396,42,21,False,True)
        self.live(q,1010,36)
        self.prefs(q,1172,36)
        self.txt(p,46,141,'Giovedì 17 dicembre',31,7,'ink',ls=-1.24)
        self.icon(p,'down',366,142,24,'body')
        self.txt(p,400,144,'73 notizie   ·   21 CVE',15,5,'muted')
        self.chip(p,854,142,166,38,'Più recenti','sort','bare',14,'down',weight=5)
        q=self.frame(p,46,174,976,42,'Filtri per la selezione del giorno')
        self.chip(q,0,21,102,38,'Filtri','filter','action',14)
        self.chip(q,113,21,126,38,'Categorie',style='glass',size=13.5,arr='down')
        self.chip(q,250,21,105,38,'Genere',style='glass',size=13.5,arr='down')
        self.chip(q,366,21,93,38,'Fonti',style='glass',size=13.5,arr='down')
        self.chip(q,470,21,158,38,'Solo con PoC','code','glass',13.5)
        self.chip(q,639,21,122,38,'Scartate','archive','glass',13.5)
        self.chip(q,772,21,204,38,'Da non perdere  ·  12','bolt','glass',13.5)

    def wave(self,q):
        # Paesaggio di curve di livello. La cresta centra il segnale di apertura.
        m=self.frame(q,410,0,566,266,'Illustrazione · segnale',clip=True)
        self.dot(m,326,126,292,self.pair('#F3815F59','#C9657555'),fx=[soft(57)],name='Diffusione del segnale')
        self.dot(m,496,186,218,self.pair('#F8AD8B55','#B476C359'),fx=[soft(66)],name='Riflesso')
        for i in range(32):
            x=66+(i*83)%493
            y=11+(i*29)%218
            self.dot(m,x,y,1 if i%5 else 2.5,opacity('#FFD8B8',.22+.07*(i%6)),name='Punto')
        for j in range(3):
            r=90+70*j
            self.dot(m,341,62,r,'none',self.pair('#FFE9D736','#FFD1DD37'),1,name='Eco')
        for j in range(4):
            self.path(m,f'M{175+j*54} 0 L{175+j*54} 266','Reticolo','none','#FFEDE811',.65)
        def loc(t,z):
            x=566*t
            gaussian=lambda v:math.exp(-v*v)
            y=165+104*z+17*math.sin(5.5*t+1+2*z)-82*gaussian((t-.615-.12*z)/(.102+.047*z))*(1-z*.6)-18*math.sin(15*t+z*2.7)-23*gaussian((t-.88)/.14)
            return x,y
        def seq(points):
            return 'M'+' L'.join(f'{a:.2f} {b:.2f}' for a,b in points)
        ridge=seq([loc(i/100,0) for i in range(101)])
        self.path(m,ridge+' L566 272 L0 272 Z','Versante',gradient(*self.pair(['#FFBF9ECA','#AE5064AF','#48243FD9'],['#FFC4AFCA','#974E6BC9','#3F2B51F4']),a=(.6,0),b=(.6,1)))
        self.path(m,ridge,'Luce sulla cresta','none','#FFAB8EE0',5,[soft(6)])
        for k in range(32):
            z=k/31
            line=seq([loc(i/80,z) for i in range(81)])
            self.path(m,line,'Curva di livello '+str(k+1),'none',gradient('#FFDBDB00',opacity('#FF9B9B',.24+.32*(1-z)),opacity('#FFE3C2',.77-.54*z),opacity('#FFDDDC',.64-.42*z),a=(0,.7),b=(.96,.5)),1.0)
        for k in range(39):
            t=.11+k/43
            line=seq([loc(t+.048*math.sin((j/20)*2.1+t*6)*(j/20),j/20) for j in range(21)])
            self.path(m,line,'Meridiano '+str(k+1),'none','#FFDFC226',.6)
        for i in range(17):
            t=i/16
            path=f'M12 {200+t*74:.2f} C120 {196+t*67:.2f} 122 {107+t*39:.2f} 210 {140+t*44:.2f} C342 {185+t*66:.2f} 412 {225+t*109:.2f} 575 {107+t*68:.2f}'
            self.path(m,path,'Seconda onda','none',gradient('#FFCBD800','#FFD2BD75','#FFA9A89A','#FFF0C691',a=(0,.5),b=(.99,.5)),1)
        self.path(m,'M341 62 L341 84','Punto di emissione','none','#FFDBCA',1.25)
        self.dot(m,341,62,40,'#FFB292AA',fx=[soft(16)],name='Bagliore')
        self.dot(m,341,62,24,'#FFF5E460','#FFEBD8C2',1,name='Segnale')
        self.dot(m,341,62,11,'#FFFFF2',fx=[shade('#FFBDADBD',1,12)],name='Impulso')
        self.box(q,0,0,976,266,gradient(self.pair('#3F2632','#2D2439'),self.pair('#532B3AC2','#392842BB'),self.pair('#5A2D3900','#35263D00'),a=(.465,0),b=(.682,0)),name='Protezione del testo')

    def hero_c(self,p):
        for i in (2,1):
            self.box(p,46+18*i,238+i*10,976-36*i,266,self.pair('#FFF7EEE8','#716173D4') if i==2 else self.pair('#D49089','#AA838F'),26,'edge',1,[shade(self.pair('#6D28311F','#13122358'),6,13,-6)],name='Scheda sottostante '+str(i))
        self.edition(p,self.cover_c)

    def cover_c(self,p,second):
        q=self.frame(p,46,238,976,266,'Breaking · '+('2 di 2' if second else '1 di 2'),gradient(*self.pair(['#32222C','#412733','#773544','#C66C61'],['#2B2334','#302338','#533456','#864765']),a=(.17,1),b=(1,.4)),27,self.pair('#FFFFFF7C','#FFF5F53D'),1,[shade('#33153035',7,26,-6)],True)
        self.wave(q)
        self.breaklabel(q,29,39,True,True)
        if second:
            self.txt(q,161,39,'The Hacker News   ·   Data breach   ·   08:01',13.5,5,'#F9E4E3')
            self.txt(q,29,94,'USA, violato il sistema di\nallerta della Giustizia',35,7,'#FFF9F5',510,lh=38,ls=-1.35)
            self.icon(q,'story',38,177,17,'#FFB5A7')
            self.txt(q,54,177,'La vicenda  ·  6 notizie sul caso NemesIIS',14,6,'#FFEFE8')
        else:
            self.txt(q,161,39,'The Hacker News   ·   Vulnerabilità   ·   19:48',13.5,5,'#F9E4E3')
            self.txt(q,29,94,'Falla critica in JSON.parse()\nsu Node.js 26',35,7,'#FFF9F5',510,lh=38,ls=-1.35)
            self.icon(q,'pen',38,177,17,'#FFB5A7')
            self.txt(q,54,177,'Nota',14,7,'#FFB5A7')
            self.txt(q,97,177,'Priorità alle API che elaborano dati JSON da fonti esterne.',14,5,'#FFEFE8')
        z=self.frame(q,29,205,172,38,'Leggi la notizia','#FFF7F2',19)
        self.txt(z,18,19,'Leggi la notizia',14,6,'#38242E')
        self.icon(z,'open',145,19,17,'#38242E')
        self.dot(q,230,224,38,'#FFFAFA13','#FFFCF849')
        self.icon(q,'heart',230,224,20,'#FFF0E8')
        self.box(q,680,200,270,45,gradient('#261B2B3D','#24182990',a=(0,.5),b=(1,.5)),22,'#FFFFFF39',1,[glass(5),frost(10)],name='Controlli del mazzo')
        self.txt(q,697,222.5,'Breaking  2 di 2' if second else 'Breaking  1 di 2',13,6,'#FFF7F7')
        for j in (0,1):
            self.box(q,807+21*j,221,17,3,'#FFEBDF' if j==int(second) else '#FFE9DD54',1.5,name='Posizione')
        for j,key in enumerate(['prev','next']):
            self.dot(q,888+j*38,222.5,31,'#FFFFFF20','#FFFFFF33')
            self.icon(q,key,888+j*38,222.5,16,'#FFF5EF',2)
            self.turn(q,888+j*38,222.5,second)
        self.state(q,'Seconda' if second else 'Prima')

    def cards_c(self,p):
        titles=['Cisco, sotto attacco i firewall\nASA e FTD','Booking.com, esposti i documenti dei\nclienti dopo la violazione di un fornitore','Redis, violati i sistemi di sviluppo\ned esposti i dati dei clienti','DPS Telecom, nuovo avviso di CISA\nper i sistemi NetGuardian']
        for n,(brand,source,cat,tm,title,cv,sev,score,fav) in enumerate(self.rows[:4]):
            x=46+(n%2)*497
            y=548+(n//2)*216
            q=self.panel(p,x,y,479,198,'Scheda · '+brand,22,2)
            if n==3:self.brief=q
            self.ident(q,brand,39,34,34)
            self.meta(q,68,34,source,cat,tm,12.5)
            self.heart(q,444,34,fav,21)
            self.txt(q,22,78,titles[n],20,6,'ink',436,lh=24,ls=-.53)
            if cv:
                self.badges(q,22,137,n,True)
            else:
                self.txt(q,22,137,'Coinvolti i dati usati per la verifica dell’identità.' if n==1 else 'La società conferma l’accesso ai dati dei clienti.',13.5,5,'muted',429)
            if cv:
                self.icon(q,'copy',30,171,17,'link')
                self.txt(q,45,171,'Copia prompt fix',13,6,'link')
            else:self.badges(q,22,171,n)
            self.txt(q,414,171,'Leggi',13,6,'body',align='r')
            self.icon(q,'open',437,171,16,'body')

    def timeline_c(self,p):
        q=self.frame(p,1054,117,344,851,'Agenda · timeline integrata')
        self.txt(q,7,25,'Timeline CVE',21,7,'ink')
        self.chip(q,222,25,118,35,'Dic 2026',style='glass',size=13,arr='down')
        self.legend(q,9,77,330)
        for a,b in [(178,437)]+[(491+69*i,506+69*i) for i in range(5)]:self.rule(q,32,a,1.5,b-a,self.tint('muted',.31))
        for j,(d,day,num,v) in enumerate(self.days[:7]):
            y=150 if not j else 463+(j-1)*69
            z=self.frame(q,6,y-26,54,54,'Giorno '+str(d),('pop' if not j else 'soft'),17,'edge',1,[] if j else [shade(self.pair('#734D4429','#1514215E'),4,10,-3)])
            self.txt(z,27,15,day.upper(),10,6,'onpop' if not j else 'body',align='c',ls=.75,lh=13)
            self.txt(z,27,35,str(d),19,7,'onpop' if not j else 'ink',align='c',lh=22)
            if not j:
                self.txt(q,78,y-11,'17 dic 2026',16,7)
                self.txt(q,332,y-11,'21 CVE',14,6,'ink',align='r')
                self.ticks(q,79,y+15,v,9.3,17)
            else:
                self.txt(q,79,y-10 if num else y,f'{num} '+('notizie' if num!=1 else 'notizia') if num else 'Nessuna notizia',14,6 if num else 5,'body')
                if sum(v):
                    self.ticks(q,79,y+14,v,8.5,14)
                    self.txt(q,332,y-10,str(sum(v))+' CVE',13,6,'body',align='r')
                elif num:self.txt(q,79,y+13,'0 CVE',12.5,5,'body')
                if num:self.icon(q,'next',324,y+14,14,'body')
        a=self.panel(q,76,192,264,218,'Selezione · 17 dicembre',18,2)
        for j in range(3):
            self.timeline_item(a,15,33+55*j,[0,2,3][j],234)
        self.rule(a,15,168,234)
        self.txt(a,16,193,'Tutte le 21 CVE',13,6,'link')
        self.icon(a,'go',238,193,18,'link')

    def view_C(self):
        self.mainbg()
        self.header_c()
        self.hero_c(self.root)
        self.cards_c(self.root)
        self.timeline_c(self.root)


    def check_contrast(self):
        # Render temporaneo in memoria senza le scritte, dopo il salvataggio.
        import base64, io
        from PIL import Image,ImageColor
        table=[(x/255/12.92 if x/255<0.04045 else ((x/255+.055)/1.055)**2.4) for x in range(256)]
        def lum(rgb):
            r,g,b=rgb[:3]
            return .2126*table[r]+.7152*table[g]+.0722*table[b]
        for i,node in enumerate(self.themes):
            action=self.call('node.get',id=node)['interactions'][0]['actions'][0]
            assert action==dict(type='navigate',dest=self.tops[1-i])
        failed=[]
        for alternate in (False,True):
            for node,actions in self.prototypes:
              spec=self.call('node.get',id=node)['interactions'][0]
              assert spec['trigger']['type']=='onClick'
              assert spec['actions']==actions
            for field,var in self.variables.items():
              self.call('variable.set',variable=var,value=alternate!=(field in ('Prima','Sintesi')))
            for node,field in self.states:
              assert self.call('node.get',id=node).get('visible',True)==(alternate!=(field in ('Prima','Sintesi')))
            for i,top in enumerate(self.tops):
              data=[r for r in (self.alt_inks if alternate else self.inks) if r[0]==i]
              self.call('node.set',ids=[r[1] for r in data],props=dict(visible=False))
              raw=self.call('file.export',ids=[top],format='png')['data']
              im=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
              checks=[]
              for _,node,rect,label,color,sz,w in data:
                  l,t,r,bot=rect
                  fg=lum(ImageColor.getrgb(color))
                  def contrast(bg):
                      return (max(bg,fg)+.05)/(min(bg,fg)+.05)
                  best=min(contrast(lum(im.getpixel((x,y)))) for x in range(l+1,r,2) for y in range(t+1,bot,2))
                  target=3 if sz>=24 or (sz>=19 and w>=7) else 4.5
                  checks.append((best,label,color,rect))
                  if best<target:failed.append((THEMES[i],round(best,2),label,color,rect))
              print('Minimo',self.k,THEMES[i],'dettaglio' if alternate else 'home',min(checks))

        assert not failed, failed

def generate(k):
    s=Session()
    try:
        board=Board(k,s)
        path=board.build()
        board.check_contrast()
    finally:s.close()
    info=json.loads(subprocess.check_output([CLI,'info',str(path),'--json']))
    assert len(info['pages'])==1 and info['pages'][0]['topLevel']==2
    assert [(f['type'],f['name'],f['width'],f['height']) for f in info['pages'][0]['frames']]==[('FRAME',name,1440,1000) for name in THEMES]
    assert info['images']==0 and not info['missingFonts']
    print(path.name,info['nodes'],'nodi',info['variables'],'variabili')
    from PIL import Image
    for theme in THEMES:
        png=ROOT/f'{k}-{theme.lower()}.png'
        subprocess.run([CLI,'export',str(path),'-o',str(png),'--node',theme,'--scale','1'],check=True)
        with Image.open(png) as im:
            assert im.size==(1440,1000) and im.format=='PNG'
            im.verify()
if __name__=='__main__':
    for key in sys.argv[1:] or NAMES:generate(key)

