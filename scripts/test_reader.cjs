// Run against scripts/serve.py. All outbound navigation is blocked in the test context.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const base = process.env.BASE_URL || 'http://127.0.0.1:4173/';
const destination = process.env.CAPTURES || '/tmp/zd-checks';
const errors = [];
fs.mkdirSync(destination,{recursive:true});
const news = JSON.parse(fs.readFileSync(path.join(__dirname,'../geo/news.json')));
const click = (p,selector)=>p.locator(selector).first().click();
const shot = (p,name)=>p.screenshot({path:path.join(destination,name+'.png')});
const check = async (p,name)=>{
  const failures = await p.evaluate(()=>{
    const outside=[];
    const width=document.documentElement.clientWidth;
    if(document.documentElement.scrollWidth>width) outside.push('page '+document.documentElement.scrollWidth);
    for(const el of document.querySelectorAll('.brand,.tools,.category,.source,.mz-link,.ttl,.when,.risk,.compare,.actions,.credit,.toggle,.choice,.order,.day-entry,.bar,.search,.settings')) {
      const r=el.getBoundingClientRect();
      if(r.width && (r.left<-.5 || r.right>width+.5)) outside.push(el.className+' '+r.left+'..'+r.right);
    }
    const overlap=(a,b)=>{
      if (!a||!b) return;
      const r=a.getBoundingClientRect(),s=b.getBoundingClientRect();
      if(Math.min(r.right,s.right)>Math.max(r.left,s.left)+1 && Math.min(r.bottom,s.bottom)>Math.max(r.top,s.top)+1)
        outside.push(a.className+' × '+b.className);
    };
    for(const row of document.querySelectorAll('.it')) {
      const el=s=>row.querySelector(s);
      overlap(el('.toggle'),el('.category'));
      overlap(el('.ttl'),el('.category'));
      overlap(el('.mz-link'),el('.source'));
      overlap(el('.risk'),el('.mz-link'));
    }
    return [...new Set(outside)];
  });
  if(failures.length) errors.push([name,failures.slice(0,6)]);
};
async function setup(browser,options) {
  const ctx=await browser.newContext({...options});
  await ctx.route('**/*',route=>route.request().url().startsWith(base) ? route.continue() : route.abort());
  const p=await ctx.newPage();
  p.setDefaultTimeout(4500);
  p.on('console',m=>{ if(m.type()==='error')errors.push([p.url(),m.text()]); });
  p.on('pageerror',e=>errors.push([p.url(),e.stack]));
  return p;
}
async function load(p,url) {
  await p.goto(base+url);
  await p.locator('.it').first().waitFor();
  await p.evaluate(()=>document.fonts.ready);
}
async function matrix(browser,width) {
  const p=await setup(browser,{viewport:{width,height:width===1586?992:844},hasTouch:width<920,
    reducedMotion:width===768?'reduce':'no-preference'});
  for(const geo of [false,true]) for(const lang of ['en','it']) {
    await load(p,(geo?'geo/?edition=it&':'?')+'lang='+lang);
    const name=`${geo?'geo':'0day'}-${lang}-${width}`;
    for(const theme of ['dark','light']) {
      if(await p.getAttribute('html','data-theme')!==theme) await p.click('#theme');
      assert.equal(await p.getAttribute('html','data-theme'),theme);
      assert.equal(await p.getAttribute('html','lang'),lang);
      await p.waitForTimeout(330);
      await check(p,name+theme);
      if ((geo && lang==='it'||!geo && lang==='en') && (theme==='dark'||width===1280))
        await shot(p,name+'-'+theme);
      if(width===390) {
        await p.tap('.it:first-child .toggle');
        await p.waitForTimeout(330);
        await check(p,name+' touch');
        await p.tap('.it:first-child .toggle');
        await p.tap('#filt');
        await p.waitForSelector('dialog #aside');
        await p.tap('[data-do=apply]');
        await p.tap('.small-cal');
        await p.tap('[data-do=date] >> nth=0');
        await p.keyboard.press('Escape');
      }
      await p.evaluate(()=>document.documentElement.style.fontSize='200%');
      await p.waitForSelector('html.large-type',{state:'attached'});
      await click(p,'.toggle');
      await check(p,name+' 200% '+theme);
      await p.click('#filt');
      await check(p,name+' filters 200%');
      await p.keyboard.press('Escape');
      await p.keyboard.press('Escape');
      await p.evaluate(()=>document.documentElement.style.fontSize='');
      await p.waitForSelector('html.large-type',{state:'detached'});
    }
  }
  console.log('matrix',width);
  await p.context().close();
}

async function interactions(browser) {
  const record=process.env.RECORD ? {recordVideo:{dir:destination,size:{width:1280,height:800}}}:{};
  const p=await setup(browser,{viewport:{width:1586,height:992},...record});
  await p.addInitScript(()=>{
    if (!localStorage.getItem('obs.reader-v2')) {
      localStorage.setItem('obs.pref','["6ecc243f"]');
      localStorage.setItem('obs.miei','cat=malware');
      localStorage.setItem('obs.lette','["cdc154d0"]');
    }
    Object.defineProperty(navigator,'clipboard',{value:{writeText:async v=>{window.copied=v;}}});
  });
  await load(p,'?lang=en');
  const first=p.locator('.it').first();
  const bar=first.locator('.urgency');
  if (await bar.count()) {
    await first.hover();
    await p.waitForTimeout(250);
    await bar.hover();
    assert.equal(await bar.locator('span').evaluate(s=>getComputedStyle(s).opacity),'1');
  }
  const pos=await first.locator('.ttl').boundingBox();
  await first.locator('.toggle').focus();
  await p.keyboard.press('Enter');
  await p.waitForTimeout(360);
  assert.equal((await first.locator('.ttl').boundingBox()).y,pos.y);
  await first.locator('.mz-link').hover();
  await p.waitForTimeout(680);
  await shot(p,'expanded');
  assert.equal(await p.evaluate(()=>window.copied),undefined);
  await first.locator('.mz-link').evaluate(a=>a.addEventListener('click',e=>e.preventDefault(),{once:true}));
  await first.locator('.mz-link').click();
  assert.match(await p.evaluate(()=>window.copied),/\nhttps?:/);
  await p.keyboard.press('Escape');
  assert.equal(await first.locator('.toggle').getAttribute('aria-expanded'),'false');
  await p.keyboard.press('Space');
  await p.keyboard.press('Escape');
  await p.waitForTimeout(1800);
  const target=p.locator('.tick').nth(1);
  const bounds=await target.boundingBox();
  await p.mouse.move(bounds.x+64,bounds.y+bounds.height/2,{steps:10});
  await p.waitForTimeout(410);
  assert((await target.locator('i').boundingBox()).width>47);
  await p.mouse.click(bounds.x+64,bounds.y+bounds.height/2);
  await p.waitForTimeout(215);
  await shot(p,'rising');
  await p.waitForTimeout(950);
  const cve=p.locator('.day-entry').first();
  await cve.hover();
  await shot(p,'timeline');
  const code=await cve.locator('span').textContent();
  await cve.click();
  assert((await p.locator('.flash').innerText()).includes(code));
  await p.waitForTimeout(900);
  await p.evaluate(()=>scrollTo(0,0));
  await p.locator('.tick').first().focus();
  await p.keyboard.press('ArrowDown');
  await p.keyboard.press('Enter');
  await p.keyboard.press('Escape');
  await p.evaluate(()=>{
    for(const i of [1,2,3,5,0,1]) document.querySelectorAll('.tick')[i].click();
  });
  assert.equal(await p.locator('.pinned').count(),1);
  assert((await p.locator('.day-entry').count())<=3);
  await p.keyboard.press('Escape');
  await p.locator('#egg').scrollIntoViewIfNeeded();
  await p.locator('#egg').hover();
  await p.waitForTimeout(400);
  for(let i=0;i<3;i++) await p.click('#egg');
  assert.equal(await p.textContent('#sorry'),'Sorry Enkk!');
  await p.waitForTimeout(3200);
  assert.equal(await p.textContent('#sorry'),'');
  await p.evaluate(()=>scrollTo(0,0));
  await p.click('[data-key=preferiti]');
  assert.equal(await first.getAttribute('data-k'),'6ecc243f');
  await p.click('[data-key=miei]');
  assert(p.url().includes('cat=malware'));
  await p.click('#count [data-do=clear]');
  await p.click('[data-key=exploit]');
  assert(await p.locator('.it').count()>=1);
  assert(await p.evaluate(()=>[...document.querySelectorAll('.it')].every(e=>window.newsReview(window.OBS_DATA.items.find(i=>i.id===e.dataset.k)).reported)));
  await p.click('[data-do=toggle][data-key=exploit]');
  await p.click('[data-do=toggle][data-key=scartate]');
  assert(p.url().includes('scartate=1'));
  await p.keyboard.press('/');
  assert.equal(await p.evaluate(()=>document.activeElement.id),'q');
  await p.fill('#q','Next.js');
  await p.locator('#n-cdc154d0 .toggle').click();
  await p.locator('#n-cdc154d0 .fav').click();
  assert(await p.evaluate(()=>JSON.parse(localStorage['obs.pref']).includes('cdc154d0')));
  await p.reload();
  await p.waitForSelector('#n-cdc154d0.expanded');
  await p.click('.brand');
  await p.click('#editions a:last-child');
  await p.waitForSelector('.compare');
  assert.equal(await p.locator('.mz-link').count(),0);
  await p.click('[data-do=edition][data-key=it]');
  await p.click('.review a:last-child');
  await p.waitForSelector('.it');
  const ids=await p.locator('.it').evaluateAll(nodes=>nodes.map(e=>e.dataset.k));
  assert(ids.every(id=>news.items.find(a=>a.id===id).foreign));
  await p.goBack();
  await p.waitForSelector('.review');
  await p.click('[data-do=edition][data-key=world]');
  await p.click('[data-group=country] summary');
  await p.fill('[data-search=country]','BR');
  await p.click('[data-key=country][data-value=BR]');
  await p.fill('[data-search=country]','IT');
  await p.click('[data-key=country][data-value=IT]');
  assert.equal(new URL(p.url()).searchParams.get('country'),'BR,IT');
  await p.click('[data-group=country] summary');
  await p.reload();
  await p.waitForSelector('.it');
  assert.equal(await p.locator('[data-key=country][aria-pressed=true]').count(),2);
  const multi=news.items.find(e=>e.articles.length>1);
  if(multi) {
    await load(p,'geo/?lang=it&edition=world&item='+multi.id);
    await p.waitForSelector('.expanded .coverage');
    await p.waitForTimeout(600);
    await shot(p,'compare');
    await p.click('.expanded .fav');
    await p.click('.expanded [data-do=share]');
    assert((await p.evaluate(()=>window.copied)).includes(multi.id));
    assert(await p.evaluate(()=>!localStorage['obs.pref'].includes(JSON.parse(localStorage['geo.pref'])[0])));
  }
  const video=p.video();
  await p.context().close();
  if (video) fs.renameSync(await video.path(),path.join(destination,'interactions.webm'));
  console.log('interactions');
}

async function controls(browser) {
  const p=await setup(browser,{viewport:{width:390,height:844},hasTouch:true,reducedMotion:'reduce'});
  await load(p,'geo/?edition=it&lang=it&section=regions');
  await p.tap('#filt');
  await p.tap('[data-group=region] summary');
  assert.equal(await p.locator('[data-key=region].choice').count(),20);
  await p.tap('[data-key=region][data-value=Piemonte]');
  await p.tap('[data-key=region][data-value=Toscana]');
  await p.tap('[data-do=apply]');
  assert.equal(new URL(p.url()).searchParams.get('region'),'Piemonte,Toscana');
  await p.tap('#filt');
  await p.tap('[data-do=settings]');
  await p.tap('[data-do=saveFilters]');
  await p.tap('#filt');
  await p.tap('#aside [data-key=region][data-do=clear]');
  await p.tap('[data-key=miei]');
  assert.equal(new URL(p.url()).searchParams.get('region'),'Piemonte,Toscana');
  await p.tap('[data-do=apply]');
  await p.tap('#langbtn');
  assert.equal(await p.getAttribute('html','lang'),'en');
  await p.tap('#theme');
  await p.tap('.brand');
  await p.tap('#editions a:first-child');
  await p.waitForSelector('.mz-link');
  assert.equal(await p.getAttribute('html','data-theme'),'light');
  await p.locator('.mz-link').first().evaluate(a=>{
    a.addEventListener('click',e=>e.preventDefault(),{once:true});
    Object.defineProperty(navigator,'clipboard',{value:null,configurable:true});
  });
  await p.locator('.mz-link').first().tap();
  assert.match(await p.inputValue('textarea'),/\nhttps?:/);
  await p.tap('[data-do=close]');
  await p.tap('#egg');
  await p.tap('#egg');
  await p.tap('#egg');
  assert.equal(await p.textContent('#sorry'),'Sorry Enkk!');
  assert.equal(await p.locator('#egg i').count(),0);
  await p.context().close();

  const desk=await setup(browser,{viewport:{width:1280,height:800}});
  // Emulate Pages at a nested base, leaving browser URL resolution intact.
  await desk.route(base+'zerodaynews/**', async route=>{
    const url=route.request().url().replace(base+'zerodaynews/',base);
    await route.fulfill({response:await route.fetch({url})});
  });
  await load(desk,'zerodaynews/?lang=it');
  await desk.click('.brand');
  await desk.click('#editions a:last-child');
  await desk.waitForSelector('.compare');
  assert(desk.url().startsWith(base+'zerodaynews/geo/'));
  await desk.click('.brand');
  await desk.click('#editions a:first-child');
  await desk.waitForSelector('.mz-link');
  assert(desk.url().startsWith(base+'zerodaynews/?'));
  await load(desk,'?lang=it&order=latest');
  await desk.fill('#q','Cisco');
  await click(desk,'.toggle');
  await click(desk,'[data-do=read]');
  assert(await desk.locator('.read').count()>=1);
  await load(desk,'?lang=it&item=6ecc243f');
  await click(desk,'[data-do=story]');
  assert(await desk.locator('.story').count()>1);
  await desk.keyboard.press('Escape');
  await load(desk,'?lang=it&item=cdc154d0');
  if (await desk.locator('#n-cdc154d0 .urgency').count()) {
    assert.match(await desk.locator('#n-cdc154d0 .urgency').textContent(),/APPLICA PATCH/);
    await desk.locator('#n-cdc154d0 .urgency').hover();
    await desk.waitForTimeout(500);
    await shot(desk,'patch');
  }
  await load(desk,'?lang=en&poc=1');
  assert(await desk.locator('.it').count()>1);
  await load(desk,'geo/?lang=en&edition=world');
  await desk.locator('.tick').first().click();
  await desk.waitForTimeout(1150);
  const old=await desk.locator('.pinned').boundingBox();
  assert(old);
  await desk.locator('.day-entry').first().click();
  assert(new URL(desk.url()).searchParams.has('cat'));
  assert(new URL(desk.url()).searchParams.has('periodo'));
  await desk.goBack();
  await desk.locator('.tick').last().click();
  await desk.waitForTimeout(300);
  const pinned=await desk.locator('.pinned').boundingBox();
  const upward=await desk.locator('.tl-more').boundingBox();
  assert(upward.y<pinned.y);
  await desk.context().close();
  console.log('touch, settings, old links, story and GeoNews timeline');
}

async function refresh(browser) {
  const p=await setup(browser,{reducedMotion:'reduce'});
  await load(p,'?lang=it');
  await p.locator('.it').nth(9).locator('.toggle').click();
  const row=p.locator('.expanded');
  const y=(await row.boundingBox()).y;
  const old=await p.evaluate(()=>window.OBS_DATA);
  const next={...old,generatedAt:'2099-12-19T13:00:00Z',items:[{...old.items[0],id:'testadded'},...old.items]};
  await p.route('**/data.js',route=>route.fulfill({body:'window.OBS_DATA = '+JSON.stringify(next)+';'}));
  await p.evaluate(()=>document.dispatchEvent(new Event('visibilitychange')));
  await p.waitForSelector('#updates:visible');
  assert(Math.abs((await row.boundingBox()).y-y)<2);
  await p.locator('#updates').evaluate(b=>b.click());
  assert.equal(await p.evaluate(()=>window.OBS_DATA.items[0].id),'testadded');
  assert(Math.abs((await row.boundingBox()).y-y)<2);
  await p.context().close();
  console.log('refresh');
}
(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
  try {
    await controls(b);
    if (process.env.ONLY_CONTROLS) return;
    if(!process.env.ONLY_ACTIONS) await Promise.all([390,768,1024,1280,1440,1586].map(w=>matrix(b,w)));
    await interactions(b);
    await refresh(b);
  } finally {console.log('errors',errors.length,errors.slice(0,10));await b.close();}
  assert.deepEqual(errors,[]);
})().catch(err=>{console.error(err);process.exitCode=1;});
