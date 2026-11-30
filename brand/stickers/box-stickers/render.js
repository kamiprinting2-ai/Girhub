// node brand/stickers/box-stickers/render.js : each sticker -> transparent PNG at 600 dpi
const {chromium}=require('playwright');const path=require('path');
(async()=>{const d=__dirname;const b=await chromium.launch();
 const p=await b.newPage({deviceScaleFactor:600/96});await p.goto('file://'+path.join(d,'stickers.html'),{waitUntil:'networkidle'});
 await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
 for(const id of ['kami','bahrain']){const bb=await p.evaluate(i=>{const r=document.getElementById(i).getBoundingClientRect();return {x:r.x-4,y:r.y-4,width:r.width+8,height:r.width+8}},id);await p.screenshot({path:path.join(d,id+'.png'),omitBackground:true,clip:bb});}
 await b.close();})();
