// node brand/stickers/box-stickers/render_big.js : each sticker alone at 10 cm -> vector PDF 100x100 mm, A4 PDF (centred, true size), PNG 600 dpi
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const d=__dirname;const html=fs.readFileSync(path.join(d,'stickers.html'),'utf8');
 const head=html.slice(0,html.indexOf('<body>'));
 const b=await chromium.launch();
 for(const [id,name] of [['kami','ستيكر-كامي-10سم'],['bahrain','ستيكر-صنع-في-البحرين-10سم']]){
  const m=html.match(new RegExp('<svg id="'+id+'"[\\s\\S]*?</svg>'))[0].replace(/width="[\d.]+mm" height="[\d.]+mm"/,'width="100mm" height="100mm"').replace('<svg ','<svg style="margin:0" ');
  const one=(page)=>head.replace('</head>',`<style>@page{size:${page};margin:0}html,body{margin:0;background:transparent}</style></head>`);
  const p=await b.newPage();
  await p.setContent(one('100mm 100mm')+'<body>'+m+'</body></html>',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
  await p.pdf({path:path.join(d,name+'.pdf'),width:'100mm',height:'100mm',printBackground:true});
  await p.setContent(one('210mm 297mm')+'<body><div style="width:210mm;height:297mm;display:flex;align-items:center;justify-content:center">'+m+'</div></body></html>',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
  await p.pdf({path:path.join(d,name+'-على-A4.pdf'),width:'210mm',height:'297mm',printBackground:true});
  const q=await b.newPage({deviceScaleFactor:600/96});
  await q.setContent(one('100mm 100mm')+'<body style="padding:6px">'+m+'</body></html>',{waitUntil:'networkidle'});await q.evaluate(()=>document.fonts.ready);await q.waitForTimeout(400);
  const bb=await q.evaluate(()=>{const r=document.querySelector('svg').getBoundingClientRect();return {x:r.x-4,y:r.y-4,width:r.width+8,height:r.width+8}});
  await q.screenshot({path:path.join(d,name+'.png'),omitBackground:true,clip:bb});await p.close();await q.close();}
 await b.close();})();
