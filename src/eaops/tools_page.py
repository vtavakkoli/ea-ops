"""Static local-first architecture converter. No upload or server needed."""
from pathlib import Path
import json
from .archimate_matrix import load_relationship_matrix, RelationshipMatrixError
from .core import load_repository

def render_tools(root=".", output="site/tools.html"):
    repo=load_repository(root)
    spec=repo.metamodel.get("relationshipMatrix") or {}
    matrix={}
    error=None
    try:
        version,allowed=load_relationship_matrix(spec)
        matrix={s+"|"+t:sorted(k) for (s,t),k in allowed.items()}
    except RelationshipMatrixError as exc:
        error=str(exc)
    payload={"types":list(repo.metamodel.get("elementTypes",{})),
             "relationships":list(repo.metamodel.get("relationshipTypes",{})),
             "matrix":matrix,"matrixError":error,"profile":repo.metamodel.get("standard","custom"),
             "matrixBlob":spec.get("gitBlobSha")}
    data=json.dumps(payload,ensure_ascii=False).replace("<","\\u003c")
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(PAGE.replace("__PROFILE__",data),encoding="utf-8")
    index=output.parent/"index.html"
    if index.exists() and output.name=="tools.html":
        page=index.read_text(encoding="utf-8")
        marker='<div class="nav-title">Repository</div>'
        if 'href="tools.html"' not in page and marker in page:
            link='<a href="tools.html" style="display:block;margin:10px 0;padding:12px;border:1px solid #617699;border-radius:8px;color:#fff;text-decoration:none;font-weight:600">↔ Data conversion &amp; reports</a>'
            index.write_text(page.replace(marker,link+marker,1),encoding="utf-8")
    return output

PAGE=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; img-src data: blob:; base-uri 'none'; form-action 'none'">
<title>EA-Ops | Data conversion &amp; reports</title>
<style>
:root{font:15px/1.5 system-ui,sans-serif;color:#14283f;background:#f3f6fa}*{box-sizing:border-box}body{margin:0}header{background:#102541;color:white;padding:22px max(24px,calc((100vw - 1200px)/2));display:flex;align-items:center;justify-content:space-between;gap:15px}header strong{font-size:21px}header a{color:#d8e6ff}main{max-width:1200px;margin:auto;padding:28px 24px}h1{font-size:32px;line-height:1.2;margin:0 0 8px}h2{font-size:20px;margin:0 0 12px}p{margin:0 0 14px}.sub{color:#526780}.panel{background:white;border:1px solid #d6e0ed;border-radius:14px;padding:24px;margin:18px 0;box-shadow:0 3px 14px #18355308}.tabs{display:flex;gap:8px;flex-wrap:wrap;margin:15px 0}.tabs button{background:#e8eff9;color:#16385f}.tabs button[aria-pressed=true]{background:#2457a5;color:white}button{border:0;border-radius:8px;background:#2457a5;color:#fff;padding:11px 16px;font-weight:650;font-size:14px;cursor:pointer}button:disabled{opacity:.5;cursor:not-allowed}button.secondary{color:#1d497c;background:#e8eff9}button:focus-visible,input:focus-visible{outline:3px solid #68a5eb;outline-offset:3px}.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}label{display:block;font-weight:650;margin-bottom:5px}input{max-width:100%;width:100%;font:inherit;border:1px solid #b9c9de;border-radius:8px;padding:12px;background:#f8fafc}.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.metric{border:1px solid #dbe5f1;background:#f7faff;border-radius:10px;padding:14px}.metric b{display:block;font-size:28px;color:#183d6e}.metric span{color:#536b85;font-size:13px}.tablewrap{overflow:auto;max-height:400px}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:9px 10px;border-bottom:1px solid #e1e8f1;vertical-align:top;overflow-wrap:anywhere}th{background:#f0f5fb;position:sticky;top:0}.error{color:#a12727}.warning{color:#8e5a15}.ok{color:#13725a}.notice{border-left:4px solid #6c93c5;background:#edf4fc;padding:12px 14px;margin:12px 0}.reportmeta{overflow-wrap:anywhere}.bar{height:8px;background:#dce7f6;border-radius:6px;overflow:hidden}.bar i{display:block;background:#3976b9;height:100%}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f7fb;padding:12px;border-radius:8px}footer{max-width:1200px;margin:auto;padding:0 24px 24px;color:#566b83;font-size:13px}[hidden]{display:none!important}@media(max-width:720px){main{padding:18px 12px}.panel{padding:15px}.fields,.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}header{padding:16px}h1{font-size:25px}}@media print{body{background:white}header{background:white;color:#14283f;padding:0}header a,.noprint,footer{display:none!important}main{padding:0}.panel{box-shadow:none;border:0;padding:0}.tablewrap{max-height:none;overflow:visible}th{position:static}.metric{break-inside:avoid}tr{break-inside:avoid}}
</style></head><body>
<header><strong>EA-Ops <span style="font-size:13px;font-weight:400">| Architecture tools</span></strong><a href="index.html">← EA-Ops home</a></header>
<main><div class="noprint"><h1>Data conversion &amp; reports</h1><p class="sub">Convert external architecture inventories into a Git-ready EA-Ops repository. All processing happens locally in your browser; no file is uploaded.</p></div>
<section class="panel noprint"><h2>1. Choose input format</h2><div class="tabs"><button id="xml-tab" aria-pressed="true">ArchiMate Exchange XML</button><button id="csv-tab" aria-pressed="false">CSV catalogs</button><button id="report-tab" aria-pressed="false">Research results JSON</button></div>
<div id="xml-fields"><label for="xml">Open Exchange XML file</label><input id="xml" type="file" accept=".xml,text/xml,application/xml"><p class="sub">Export Open Exchange XML from your modeling tool. Native .archimate files and diagram layout are not supported.</p></div>
<div id="csv-fields" hidden><div class="fields"><div><label for="objects">Elements CSV</label><input type="file" id="objects" accept=".csv,text/csv"></div><div><label for="edges">Relationships CSV (optional)</label><input type="file" id="edges" accept=".csv,text/csv"></div></div><p class="sub">Elements: id,type,name,description,owner,lifecycle,criticality,classification. Relationships: id,type,source,target,accessType. Comma-delimited, UTF-8, quoted fields supported.</p><div class="actions"><button id="sample-csv" class="secondary">Download CSV templates</button></div></div>
<div id="research-fields" hidden><label for="research">Supplemental research report JSON</label><input type="file" id="research" accept=".json,application/json"><p class="sub">Load the report.json from a supplemental evaluation ZIP to inspect measured outcomes and limitations. No experiment is performed by this viewer.</p></div>
<div class="actions"><button id="convert">Analyze &amp; convert</button><button class="secondary" id="clear">Clear</button></div><p id="status" role="status" aria-live="polite" style="margin-top:12px"></p></section>
<section class="panel" id="result" hidden><h2 id="report-title">2. Conversion report</h2><p class="sub reportmeta" id="report-meta"></p><div class="metrics" id="metrics"></div><div class="notice" id="scope"></div><h2>Findings &amp; composition</h2><div class="tablewrap"><table><thead><tr><th>Category</th><th>Item</th><th>Result</th></tr></thead><tbody id="findings"></tbody></table></div><div class="actions noprint"><button id="zip" disabled>Download EA-Ops ZIP</button><button id="json" class="secondary" disabled>Download report JSON</button><button id="print" class="secondary">Print / Save PDF</button></div></section>
</main><footer>EA-Ops 0.4.0 • Semantic inventory conversion and preview only. Run eaops validate on the downloaded repository before merging. ArchiMate is a registered trademark of The Open Group. Relationship matrix: Archi (MIT), Copyright 2013–2026 Phillip Beauvoir, Jean-Baptiste Sarrodie and The Open Group. See <a href="https://github.com/vtavakkoli/ea-ops/blob/main/THIRD_PARTY_NOTICES.md">third-party notices</a>.</footer>
<script id="profile" type="application/json">__PROFILE__</script>
<script>
'use strict';
const $=id=>document.getElementById(id), profile=JSON.parse($('profile').textContent), enc=new TextEncoder();
let mode='xml', result=null;
const maxBytes=20*1024*1024;
function status(text,kind=''){ $('status').textContent=text; $('status').className=kind; }
function select(next){mode=next;for(const m of ['xml','csv','research']){$((m==='research'?'report':m)+'-tab').setAttribute('aria-pressed',String(m===next));$(m+'-fields').hidden=m!==next;}clearResult();}
function clearResult(){result=null;$('result').hidden=true;$('zip').disabled=true;$('json').disabled=true;status('');}
function children(node,name){return Array.from(node.children).filter(x=>x.localName===name);}
function attr(node,name){return Array.from(node.attributes).find(a=>a.localName===name)?.value||'';}
function label(node,name){return children(node,name).find(x=>x.textContent.trim())?.textContent||'';}
function props(node){const entries=[];for(const g of children(node,'properties'))for(const p of children(g,'property')){const k=p.getAttribute('propertyDefinitionRef');if(!k)throw Error('Missing property definition reference');const values=children(p,'value').map(v=>v.textContent);entries.push([k,values.length===1?values[0]:values]);}return Object.fromEntries(entries);}
function parseXml(raw){
 if(/<!\s*(DOCTYPE|ENTITY)/i.test(raw))throw Error('DOCTYPE and ENTITY declarations are not allowed.');
 const doc=new DOMParser().parseFromString(raw,'application/xml'),root=doc.documentElement;
 if(doc.querySelector('parsererror')||root.localName!=='model'||!root.namespaceURI?.includes('opengroup.org/xsd/archimate/'))throw Error('Expected an ArchiMate 3.x Open Exchange XML model.');
 const model=[],relationships=[],notes=[],defs={};
 for(const g of children(root,'propertyDefinitions'))for(const d of children(g,'propertyDefinition')){const k=d.getAttribute('identifier');if(k)Object.defineProperty(defs,k,{value:label(d,'name'),enumerable:true});}
 for(const [group,kind,out] of [['elements','element',model],['relationships','relationship',relationships]])for(const g of children(root,group))for(const e of children(g,kind)){
  const id=e.getAttribute('identifier')||'',type=attr(e,'type').split(':').pop(),r={id,type};
  if(kind==='element'){r.name=label(e,'name')||id;if(!label(e,'name'))notes.push(['Warning',id,'Unnamed element uses its ID']);}
  else {r.source=e.getAttribute('source')||'';r.target=e.getAttribute('target')||'';}
  const description=label(e,'documentation');if(description)r.description=description;
  const p=props(e);if(kind==='relationship'&&attr(e,'accessType'))p.accessType=attr(e,'accessType').toLowerCase();
  if(kind==='element'&&['AndJunction','OrJunction'].includes(r.type)){const original=r.type;r.type='Junction';p.junctionType=original==='AndJunction'?'and':'or';notes.push(['Info',id,original+' normalized to Junction ('+p.junctionType+')']);}
  if(Object.keys(p).length)r.properties=p;
  out.push(r);
 }
 return {name:label(root,'name')||'Imported architecture',model,relationships,notes,
  omittedViews:Array.from(root.getElementsByTagNameNS('*','view')).length,
  omittedOrganizations:children(root,'organizations').length,propertyDefinitions:defs};
}
function parseCsv(text){
 text=text.replace(/^\uFEFF/,'');let rows=[],row=[],cell='',quoted=false,afterQuote=false;
 const push=()=>{row.push(cell);cell='';afterQuote=false;};const end=()=>{push();if(row.some(x=>x!==''))rows.push(row);row=[];};
 for(let i=0;i<text.length;i++){let c=text[i];if(quoted){if(c==='"'&&text[i+1]==='"'){cell+='"';i++;}else if(c==='"'){quoted=false;afterQuote=true;}else cell+=c;continue;}
  if(c==='"'&&!cell&&!afterQuote){quoted=true;continue;}
  if(c===','){push();continue;}if(c==='\n'||c==='\r'){if(c==='\r'&&text[i+1]==='\n')i++;end();continue;}
  if(afterQuote||c==='"')throw Error('Malformed CSV quoting');cell+=c;
 }if(quoted)throw Error('Unclosed CSV quote');if(cell||row.length||afterQuote)end();if(!rows.length)throw Error('CSV is empty');
 const headers=rows.shift().map(x=>x.trim().toLowerCase());if(new Set(headers).size!==headers.length||headers.some(x=>!x))throw Error('Empty or duplicate CSV headers');
 return {headers,rows:rows.map((r,i)=>{if(r.length!==headers.length)throw Error('CSV row '+(i+2)+' has wrong column count');return Object.fromEntries(headers.map((h,j)=>[h,r[j]]));})};
}
function fromCsv(obj,rel){
 const convert=(raw,edge)=>{if(!raw)return [];const data=parseCsv(raw),required=edge?['id','type','source','target']:['id','type','name'];if(required.some(k=>!data.headers.includes(k)))throw Error('Missing CSV columns: '+required.filter(k=>!data.headers.includes(k)).join(', '));
 return data.rows.map(o=>{const r=Object.fromEntries(required.map(k=>[k,o[k].trim()]));if(o.description)r.description=o.description;const p={};for(const k of ['owner','lifecycle','criticality','classification','accessType','junctionType']){if(o[k.toLowerCase()])p[k]=o[k.toLowerCase()];}if(!edge&&['AndJunction','OrJunction'].includes(r.type)){p.junctionType=r.type==='AndJunction'?'and':'or';r.type='Junction';}if(Object.keys(p).length)r.properties=p;return r;});};
 return {name:'Imported CSV architecture',model:convert(obj,false),relationships:convert(rel,true),notes:[],omittedViews:0,omittedOrganizations:0,propertyDefinitions:{}};
}
function audit(data){
 const issues=[...data.notes],ids=new Map(),types={},relations={};
 const add=(level,id,text)=>issues.push([level,id,text]);
 for(const [records,edge] of [[data.model,false],[data.relationships,true]])for(const r of records){
  if(!r.id||!r.type||(!edge&&!r.name))add('Error',r.id||'—','Missing required field');
  if(ids.has(r.id))add('Error',r.id,'Duplicate global ID');else ids.set(r.id,edge?'Relationship':r.type);
  const known=edge?profile.relationships:profile.types;if(known.length&&!known.includes(r.type))add('Error',r.id,'Unknown '+(edge?'relationship':'element')+' type: '+r.type);
  const counts=edge?relations:types;Object.defineProperty(counts,r.type,{value:(Object.hasOwn(counts,r.type)?counts[r.type]:0)+1,enumerable:true,configurable:true});
 }
 if(!data.model.length)add('Error','Model','No elements found');
 if(profile.matrixError||!Object.keys(profile.matrix).length)add('Warning','Matrix','Verified matrix unavailable; compatibility check not performed');
 for(const r of data.relationships){const s=ids.get(r.source),t=ids.get(r.target);
  if(!s)add('Error',r.id,'Missing source: '+r.source);if(!t)add('Error',r.id,'Missing target: '+r.target);
  if(s&&t&&Object.keys(profile.matrix).length&&!(profile.matrix[s+'|'+t]||[]).includes(r.type))add('Error',r.id,'Relationship type not permitted by loaded matrix: '+s+' → '+t);
 }
 const errors=issues.filter(x=>x[0]==='Error').length,warnings=issues.filter(x=>x[0]==='Warning').length;
 return {model:data.name,profile:profile.profile,matrix_blob:profile.matrixBlob,objects:data.model.length,relationships:data.relationships.length,errors,warnings,element_types:types,relationship_types:relations,omitted_views:data.omittedViews,omitted_organizations:data.omittedOrganizations,property_definitions:data.propertyDefinitions,findings:issues,scope:'Preview of IDs, known types, endpoints and pinned matrix; no custom governance, junction or schema validation. And/Or junctions are normalized to Junction plus kind. Layout, view organization, multilingual alternatives and unsupported metadata are not imported.'};
}
async function read(id,optional=false){const f=$(id).files[0];if(!f&&optional)return '';if(!f)throw Error('Choose a file first.');if(f.size>maxBytes)throw Error('File exceeds the 20 MiB limit.');return await f.text();}
function show(report,metrics,rows,scope,title){
 $('report-title').textContent=title;$('report-meta').textContent=report.model||'EA-Ops supplemental research evidence';$('scope').textContent=scope;
 $('metrics').replaceChildren();for(const [name,value] of metrics){const d=document.createElement('div');d.className='metric';const b=document.createElement('b'),s=document.createElement('span');b.textContent=value;s.textContent=name;d.append(b,s);$('metrics').append(d);}
 $('findings').replaceChildren();for(const row of rows.slice(0,500)){const tr=document.createElement('tr');for(const [i,v] of row.entries()){const td=document.createElement('td');td.textContent=String(v??'');if(i===0&&['Error','Warning'].includes(v))td.className=v.toLowerCase();tr.append(td);}$('findings').append(tr);}
 if(rows.length>500){const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=3;td.textContent='Showing first 500 findings. Full data is included in the JSON report.';tr.append(td);$('findings').append(tr);}
 $('result').hidden=false;$('json').disabled=false;
}
function showResearch(report){
 if(!report||typeof report!=='object'||!Array.isArray(report.sections))throw Error('Expected supplemental report.json (sections array).');
 const rows=[];for(const section of report.sections){if(!Array.isArray(section.rows))continue;for(const r of section.rows){rows.push([section.title,r.label,typeof r.value==='object'?JSON.stringify(r.value):r.value]);}}
 result={report};show(report,[['Sections',report.sections.length],['Completed',report.completed??'—'],['Failed',report.failed??'—'],['Not run',report.not_run??'—']],rows,report.scope||'Research report: inspect source evidence before making claims.','Supplemental research report');
 $('zip').disabled=true;
}
function download(name,bytes,mime){const url=URL.createObjectURL(new Blob([bytes],{type:mime}));const a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);}
const crcTable=Array.from({length:256},(_,i)=>{let c=i;for(let j=0;j<8;j++)c=c&1?0xedb88320^(c>>>1):c>>>1;return c>>>0;});
function crc32(bytes){let c=0xffffffff;for(const b of bytes)c=crcTable[(c^b)&255]^(c>>>8);return (c^0xffffffff)>>>0;}
function zip(files){
 const locals=[],central=[];let offset=0,centralSize=0;
 const set=(v,off,x,n=4)=>n===2?v.setUint16(off,x,true):v.setUint32(off,x,true);
 for(const [path,value] of Object.entries(files)){const name=enc.encode(path),bytes=enc.encode(value),crc=crc32(bytes);
  const lh=new Uint8Array(30+name.length),l=new DataView(lh.buffer);set(l,0,0x04034b50);set(l,4,20,2);set(l,6,0x800,2);set(l,12,33,2);set(l,14,crc);set(l,18,bytes.length);set(l,22,bytes.length);set(l,26,name.length,2);lh.set(name,30);locals.push(lh,bytes);
  const ch=new Uint8Array(46+name.length),c=new DataView(ch.buffer);set(c,0,0x02014b50);set(c,4,20,2);set(c,6,20,2);set(c,8,0x800,2);set(c,14,33,2);set(c,16,crc);set(c,20,bytes.length);set(c,24,bytes.length);set(c,28,name.length,2);set(c,42,offset);ch.set(name,46);central.push(ch);offset+=lh.length+bytes.length;centralSize+=ch.length;
 }
 const end=new Uint8Array(22),e=new DataView(end.buffer);set(e,0,0x06054b50);set(e,8,central.length,2);set(e,10,central.length,2);set(e,12,centralSize);set(e,16,offset);return new Blob([...locals,...central,end],{type:'application/zip'});
}
const pretty=x=>JSON.stringify(x,null,2)+'\n';
$('convert').onclick=async()=>{clearResult();$('convert').disabled=true;try{
 if(mode==='research'){showResearch(JSON.parse(await read('research')));status('Report loaded.','ok');return;}
 const data=mode==='xml'?parseXml(await read('xml')):fromCsv(await read('objects'),await read('edges',true));
 const report=audit(data);result={report,data};const composition=[...Object.entries(report.element_types).map(([k,v])=>['Element type',k,v]),...Object.entries(report.relationship_types).map(([k,v])=>['Relationship type',k,v])];
 show(report,[['Elements',report.objects],['Relationships',report.relationships],['Errors',report.errors],['Warnings',report.warnings]],[...report.findings,...composition],report.scope+' Omitted views: '+report.omitted_views+'.','Conversion report');
 $('zip').disabled=report.errors>0;status(report.errors?'Resolve errors before exporting. You can download the report.':'Conversion preview complete. Download the repository ZIP and run CLI validation.',report.errors?'error':'ok');
 }catch(e){status(e.message,'error');}finally{$('convert').disabled=false;}};
$('zip').onclick=()=>{if(!result?.data||result.report.errors)return;const d=result.data;download('eaops-converted.zip',zip({'eaops.yaml':pretty({name:d.name,metamodel:{builtin:'archimate-3.2'}}),'model/elements.yaml':pretty(d.model),'relationships/relationships.yaml':pretty(d.relationships),'import-report.json':pretty(result.report),'README.md':'# Converted EA-Ops inventory\n\nJSON-compatible YAML. Run eaops validate . before committing. See import-report.json for preview limits.\n'}),'application/zip');};
$('json').onclick=()=>{if(result)download('eaops-report.json',pretty(result.report),'application/json');};
$('print').onclick=()=>window.print();$('clear').onclick=()=>{for(const id of ['xml','objects','edges','research'])$(id).value='';clearResult();};
$('xml-tab').onclick=()=>select('xml');$('csv-tab').onclick=()=>select('csv');$('report-tab').onclick=()=>select('research');
$('sample-csv').onclick=()=>download('eaops-csv-templates.zip',zip({'elements.csv':'id,type,name,description,owner,lifecycle,criticality,classification\napp.example,ApplicationComponent,Example App,,Architecture,active,,\n','relationships.csv':'id,type,source,target,accessType\n'}),'application/zip');
if(location.hash==='#report')select('research');
</script></body></html>'''
