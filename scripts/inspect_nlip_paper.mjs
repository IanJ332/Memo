import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const packageRoot=process.env.MEMLIFE_QA_NODE_MODULES;
if(!packageRoot)throw Error('Set MEMLIFE_QA_NODE_MODULES to the qualified QA node_modules directory');
const require=createRequire(path.join(packageRoot,'package.json'));
const {PDFDocument,PDFName,PDFDict}=require('pdf-lib');
const pdfjs=await import(pathToFileURL(require.resolve('pdfjs-dist/legacy/build/pdf.mjs')));
const [file,output]=process.argv.slice(2);const bytes=fs.readFileSync(file);
const pdf=await PDFDocument.load(bytes);const fonts=[];const seen=new Set();
function fontInfo(ref){const f=pdf.context.lookup(ref);if(!(f instanceof PDFDict))throw Error('Invalid font dictionary');
 const key=f.toString();if(seen.has(key))return;seen.add(key);
 const subtype=f.get(PDFName.of('Subtype'))?.toString();const base=f.get(PDFName.of('BaseFont'))?.toString();
 if(subtype==='/Type0'){const a=pdf.context.lookup(f.get(PDFName.of('DescendantFonts')));for(const x of a.asArray())fontInfo(x);return;}
 const desc=pdf.context.lookup(f.get(PDFName.of('FontDescriptor')));
 const embedded=desc instanceof PDFDict&&['FontFile','FontFile2','FontFile3'].some(k=>desc.has(PDFName.of(k)));
 fonts.push({name:base,subtype,embedded});
}
for(const page of pdf.getPages()){const resources=pdf.context.lookup(page.node.Resources());const fd=pdf.context.lookup(resources.get(PDFName.of('Font')));if(fd instanceof PDFDict)for(const [,ref] of fd.entries())fontInfo(ref);}
const loaded=await pdfjs.getDocument({data:new Uint8Array(bytes),useSystemFonts:false,isEvalSupported:false,verbosity:0}).promise;
const pages=[];
for(let n=1;n<=loaded.numPages;n++){const page=await loaded.getPage(n);const t=await page.getTextContent();const items=t.items.filter(x=>typeof x.str==='string');
 const outside=items.filter(x=>x.str.trim()&&(x.transform[4]<-1||x.transform[4]+x.width>613||x.transform[5]<-1||x.transform[5]>793)).map(x=>x.str);
 const text=items.map(x=>x.str).join(' ');pages.push({page:n,width:page.view[2],height:page.view[3],text,items_outside_page:outside});
}
const refs=pages.find(p=>/\bREFERENCES\b/.test(p.text));if(!refs)throw Error('References heading missing');
const result={total_pages:pdf.getPageCount(),main_body_pages:refs.page-1,references_pages:pdf.getPageCount()-refs.page+1,appendix_pages:0,
 page_count_rule:'References start on a separate physical page; main body includes title and abstract.',all_fonts_embedded:fonts.length>0&&fonts.every(f=>f.embedded),fonts,
 unresolved_citation_markers:pages.some(p=>/\[\?\]|\?\?/.test(p.text)),page_dimensions_letter:pages.every(p=>p.width===612&&p.height===792),pages,
 qa_packages:{'pdf-lib':require('pdf-lib/package.json').version,'pdfjs-dist':require('pdfjs-dist/package.json').version}};
fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({...result,pages:pages.map(({text,...p})=>({...p,text_chars:text.length}))},null,2));
await loaded.destroy();
