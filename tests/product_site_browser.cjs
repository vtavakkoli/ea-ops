/* Verify static Pages routes under the repository subpath, including mobile navigation. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const http=require('node:http');
const {chromium}=require('playwright');
(async()=>{
 const root=path.resolve(process.argv[2]||'.');
 const prefix='/ea-ops/';
 const server=http.createServer((req,res)=>{
   const pathname=new URL(req.url,'http://localhost').pathname;
   if(!pathname.startsWith(prefix)){res.writeHead(404);res.end();return;}
   const name=pathname.slice(prefix.length)||'index.html';
   const f=path.resolve(root,name);
   if(!f.startsWith(root+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()){res.writeHead(404);res.end();return;}
   res.setHeader('Content-Type',name.endsWith('.svg')?'image/svg+xml':'text/html; charset=utf-8');
   res.end(fs.readFileSync(f));
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 let browser;
 try{
  browser=await chromium.launch({headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  const base='http://127.0.0.1:'+server.address().port+prefix;
  const errors=[];const bad=[];page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400)bad.push(r.url());});
  assert.equal((await page.goto(base)).status(),200);
  assert.match(await page.title(),/EA-Ops/);
  assert(await page.locator('.sidebar').isVisible());
  await page.locator('.sidebar a[href="tools.html"]').click();
  assert.match(await page.title(),/Data conversion/i);
  await page.locator('header a[href="index.html"]').click();
  await page.locator('.sidebar a[href="tools.html#report"]').click();
  assert.equal(await page.locator('#report-tab').getAttribute('aria-pressed'),'true');
  await page.goto(base);
  await page.locator('.sidebar a[href="portal.html"]').click();
  assert(await page.locator('.sidebar').isVisible());
  assert(await page.locator('a[href="tools.html"]').isVisible());
  await page.locator('a[href="index.html"]').click();
  await page.setViewportSize({width:360,height:800});
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.locator('.mobile summary').click();
  await page.locator('.mobile a[href="tools.html"]').click();
  assert(await page.locator('#xml').isVisible());
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);assert.deepEqual(bad,[]);
  console.log('PASS: repository subpath, homepage, portal, converter, reports, desktop and mobile routes.');
 }finally{if(browser)await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
