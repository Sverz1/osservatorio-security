const assert = require('node:assert/strict');
global.window={};
require('../data.js');
require('../js/editorial.js');
const items=window.OBS_DATA.items;
const check=(item,stamp='2026-12-18')=>window.newsReview(item,new Date(stamp));
const next={id:'cdc154d0',vendor:{id:'vercel'},cve:['CVE-2025-29927'],fixes:[
  {kind:'advisory',url:'https://github.com/vercel/next.js/security/advisories/GHSA-f82v-jwr5-mffw'},
  {kind:'patch',url:'https://github.com/vercel/next.js/commit/52a078da3884efe6501613c7834a3d02a91676d2'}
]};
assert.equal(check(next).target.kind,'patch');
assert.equal(check({...next,fixes:next.fixes.slice(0,1)}).target.kind,'advisory');
const missing=check({...next,fixes:[{kind:'patch',url:'https://example.org/update'}]});
assert(missing.urgent && !missing.target);
assert(!check({...next,vendor:{id:'another'}}).urgent);
assert(!check({...next,superseded:true}).urgent);
assert(!check(next,'2026-12-20').urgent);
const demo={id:'example',severity:'critical',cvss:10,poc:{available:true}};
assert(!check(demo).urgent && !check(demo).reported);
assert(!check({...demo,source:'kev'}).reported && check({...demo,source:'kev'}).observed);
assert(items.length && items.every(i=>!check(i).target || i.fixes.includes(check(i).target)));
console.log('Editorial rules OK');
