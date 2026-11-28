// SPDX-License-Identifier: MIT
// Run a private copy with node_modules linked to the supplied bundled runtime.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
const [dataFile,requestedFinalPath,pythonExecutable]=process.argv.slice(2);
const finalPath=path.resolve(requestedFinalPath);
if(!dataFile||!finalPath||!pythonExecutable||!process.env.MEMLIFE_PRESENTATION_SKILL) throw Error('See README build arguments');
const skillDir=process.env.MEMLIFE_PRESENTATION_SKILL;
const {finalizePresentation,resolvePresentationFont}=await import(pathToFileURL(path.join(skillDir,'container_tools/artifact_tool_utils.mjs')).href);
const data=JSON.parse(await fs.readFile(dataFile,'utf8'));
const font=resolvePresentationFont();
const buildDir=path.dirname(new URL(import.meta.url).pathname);
const workspaceDir=process.cwd();
const deck=Presentation.create({slideSize:{width:1280,height:720}});
function text(slide,value,x,y,w,h,size,color='#13243b',bold=false){
 const shape=slide.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 shape.text=value;shape.text.style={fontSize:size,typeface:font,color,bold};return shape;
}
for(let i=0;i<data.slides.length;i++){
 const content=data.slides[i],s=deck.slides.add();s.background.fill='#f6f3ec';
 text(s,'MEMLIFE / CS 598 SAO',72,38,1080,30,18,'#466079',true);
 text(s,content.title,72,100,1136,130,i===0?58:46,'#13243b',true);
 if(content.table){
  const table=s.tables.add({rows:5,columns:4,left:72,top:250,width:1136,height:260,values:content.table,columnWidths:[300,270,283,283]});
  table.borders.assign({style:'solid',fill:'#d6dce1',width:1});
  for(let r=0;r<5;r++)for(let c=0;c<4;c++){
   const cell=table.getCell(r,c);cell.fill=r===0?'#13243b':'#ffffff';
   cell.text.style={fontSize:29,typeface:font,color:r===0?'#ffffff':'#13243b',bold:r===0};
  }
  content.lines.forEach((line,j)=>text(s,line,72,542+j*46,1136,45,25));
 }else{
  const base=i===0?300:265,spacing=i===0?82:85;
  content.lines.forEach((line,j)=>text(s,line,72,base+j*spacing,1136,72,i===0?31:29));
 }
 text(s,'OFFLINE ENGINEERING DRAFT',72,664,1000,28,17,'#52647a');
 text(s,String(i+1).padStart(2,'0'),1164,664,44,28,17,'#52647a');
 s.speakerNotes.text=content.script+'\n\nSources: '+content.source;
 await fs.writeFile(path.join(buildDir,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await (await deck.export({slide:s,format:'png',scale:1})).arrayBuffer()));
}
await fs.writeFile(path.join(buildDir,'montage.webp'),new Uint8Array(await (await deck.export({format:'webp',montage:true})).arrayBuffer()));
const candidatePath=path.join(buildDir,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidatePath);
await fs.mkdir(path.dirname(finalPath),{recursive:true});
const result=await finalizePresentation({workspaceDir,candidatePath,finalPath,pythonExecutable,
 integrityValidatorPath:path.join(skillDir,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skillDir,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit','--require-native-table-slide','9'],
 explicitTotalSlideCount:12,requiredNativeTableOwnerSlides:[9],
 fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,
 receiptPath:path.join(buildDir,'validation.json')});
console.log(JSON.stringify({status:result.status,slideCount:12,font}));
