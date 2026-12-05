/* Browser smoke for local-first conversion and the downloaded ZIP. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const http=require('node:http');
const {chromium}=require('playwright');
(async()=>{
 const html=fs.readFileSync(process.argv[2]||'docs/tools.html');
 const server=http.createServer((req,res)=>{res.setHeader('Content-Type','text/html; charset=utf-8');res.end(html);});
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 let browser;
 try{
  browser=await chromium.launch({headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
  const page=await browser.newPage({viewport:{width:1200,height:900},acceptDownloads:true});
  const errors=[];const network=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>network.push(r.url()));
  await page.goto('http://127.0.0.1:'+server.address().port+'/');
  await page.locator('#xml').setInputFiles({name:'sample.xml',mimeType:'application/xml',buffer:Buffer.from('<model xmlns="http://www.opengroup.org/xsd/archimate/3.0/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><name>Example &amp; Company</name><elements><element identifier="a" xsi:type="ApplicationComponent"><name>A</name></element><element identifier="b" xsi:type="ApplicationComponent"><name>B</name></element></elements><relationships><relationship identifier="r" xsi:type="Association" source="a" target="b"/></relationships></model>')});
  await page.locator('#convert').click();await page.locator('#result').waitFor();
  assert.match(await page.locator('#report-meta').innerText(),/Example & Company/);
  assert.equal(await page.locator('#zip').isEnabled(),true);
  const wait=page.waitForEvent('download');await page.locator('#zip').click();const zip=await wait;
  assert.equal(zip.suggestedFilename(),'eaops-converted.zip');
  await zip.saveAs(process.env.EAOPS_BROWSER_ZIP||'/tmp/eaops-browser-converted.zip');
  await page.locator('#csv-tab').click();
  await page.locator('#objects').setInputFiles({name:'elements.csv',mimeType:'text/csv',buffer:Buffer.from('id,type,name,description\na,ApplicationComponent,"App, One","A ""quoted"" description"\nb,ApplicationComponent,App Two,Other\n')});
  await page.locator('#edges').setInputFiles({name:'relationships.csv',mimeType:'text/csv',buffer:Buffer.from('id,type,source,target\nr,Association,a,missing\n')});
  await page.locator('#convert').click();await page.locator('#result').waitFor();
  assert.equal(await page.locator('#zip').isDisabled(),true);
  assert.match(await page.locator('#findings').innerText(),/Missing target: missing/);
  await page.locator('#report-tab').click();
  await page.locator('#research').setInputFiles({name:'report.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify({sections:[{title:'Test section',rows:[{label:'Measured items',value:42}]}],completed:1,failed:0,not_run:0}))});
  await page.locator('#convert').click();await page.locator('#result').waitFor();
  assert.match(await page.locator('#findings').innerText(),/Measured items/);
  assert.equal(await page.locator('#zip').isDisabled(),true);
  await page.setViewportSize({width:390,height:844});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);
  assert(network.every(url=>url.startsWith('http://127.0.0.1:')||url.startsWith('blob:')));
  console.log('PASS: XML conversion, valid ZIP export, CSV quoted fields, dangling reference rejection, research viewer, responsive layout and local processing.');
 } finally {if(browser)await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
