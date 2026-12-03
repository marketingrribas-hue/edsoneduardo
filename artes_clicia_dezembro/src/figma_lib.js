// Biblioteca de montagem (Figma Plugin API) — kit visual aprovado na prévia v4.
// É colada no início de cada chamada use_figma, seguida dos dados das datas.
await Promise.all(["Regular","ExtraBold","Bold","Medium","Thin"].map(s=>figma.loadFontAsync({family:"DM Sans",style:s})));
const hex=h=>({r:parseInt(h.slice(1,3),16)/255,g:parseInt(h.slice(3,5),16)/255,b:parseInt(h.slice(5,7),16)/255});
const GOLD=hex("#D4AE60"),NAVY=hex("#0B192B"),OFF=hex("#F4F4F2");
const solid=(c,o=1)=>[{type:"SOLID",color:c,opacity:o}];
const grad=[{type:"GRADIENT_LINEAR",gradientTransform:[[0,1,0],[-1,0,1]],gradientStops:[{position:0,color:{...hex("#FFFFFF"),a:1}},{position:0.4,color:{...hex("#E3EEFA"),a:1}},{position:1,color:{...hex("#8FB8E8"),a:1}}]}];
const vars=await figma.variables.getLocalVariablesAsync("COLOR");const V=n=>vars.find(v=>v.name===n);
const vMar=V("Marinho"),vTxt=V("Texto sobre marinho"),vCla=V("Lâmina clara");
const val=v=>Object.values(v.valuesByMode)[0];
const vpaint=v=>{const c=val(v);return [figma.variables.setBoundVariableForPaint({type:"SOLID",color:{r:c.r,g:c.g,b:c.b}},"color",v)];};
const styles=await figma.getLocalTextStylesAsync();const S=p=>styles.find(s=>s.name.startsWith(p));
const sAb=S("Clícia/Abertura"),sTi=S("Clícia/Título"),sAp=S("Clícia/Complementar");
const G=id=>figma.getNodeByIdAsync(id);
const fr2=await G("2:16"),fr3=await G("2:21");
const SRC={ef:fr2.findChild(n=>n.name==="Efeito"),lD:fr2.findChild(n=>n.name==="Logo"),lL:fr3.findChild(n=>n.name==="Logo"),circ:await G("17:2"),wm:await G("16:2")};
for(const k in SRC) if(!SRC[k]) throw new Error("kit "+k);
let pg=figma.root.children.find(p=>p.name==="Dezembro 2026 — Produção");
if(!pg){pg=figma.createPage();pg.name="Dezembro 2026 — Produção";}
const warn=[],rep=[];
const ink=c=>c?NAVY:OFF;const txt=c=>vpaint(c?vMar:vTxt);
const LH=t=>t.lineHeight.unit==="PIXELS"?t.lineHeight.value:t.fontSize*1.2;
const lines=t=>Math.round(t.height/LH(t));
function T(parent,chars,style,o={}){
  const t=figma.createText();parent.appendChild(t);
  if(style) t.textStyleId=style.id;
  if(o.font) t.fontName=o.font;
  if(o.size) t.fontSize=o.size;
  if(o.ls!==undefined) t.letterSpacing={unit:"PIXELS",value:o.ls};
  if(o.lh) t.lineHeight={unit:"PIXELS",value:o.lh};
  t.characters=chars;t.name=o.name||chars.slice(0,24);
  t.fills=o.fills;t.textAlignHorizontal=o.align||"LEFT";
  if(o.w){t.textAutoResize="HEIGHT";t.resize(o.w,t.height);} else t.textAutoResize="WIDTH_AND_HEIGHT";
  for(const w of (o.bold||[])){const i=chars.indexOf(w);if(i<0){warn.push("bold? "+w);continue;}t.setRangeFontName(i,i+w.length,{family:"DM Sans",style:"Bold"});}
  for(const w of (o.goldPlain||[])){const i=chars.indexOf(w);if(i<0){warn.push("gold? "+w);continue;}t.setRangeFills(i,i+w.length,solid(GOLD));}
  for(const w of (o.gold||[])){
    const i=chars.indexOf(w);if(i<0){warn.push("gold? "+w);continue;}
    if(o.goldText!==false) t.setRangeFills(i,i+w.length,solid(GOLD));
    t.setRangeTextDecoration(i,i+w.length,"UNDERLINE");
    t.setRangeTextDecorationThickness(i,i+w.length,{unit:"PIXELS",value:o.ulT||5});
    t.setRangeTextDecorationOffset(i,i+w.length,{unit:"PIXELS",value:o.ulO||10});
    if(o.goldText===false) t.setRangeTextDecorationColor(i,i+w.length,{value:{type:"SOLID",color:GOLD}});
  }
  if(o.x!==undefined) t.x=o.x; if(o.y!==undefined) t.y=o.y;
  return t;
}
const rect=(p,x,y,w,h,fills,name)=>{const r=figma.createRectangle();p.appendChild(r);r.resize(w,h);r.x=x;r.y=y;r.fills=fills;r.name=name;return r;};
const Lline=(f,c,y)=>{rect(f,110,y,1.5,60,solid(ink(c),0.45),"Traço L vertical");rect(f,110,y+60,320,1.5,solid(ink(c),0.45),"Traço L horizontal");};
const hidden=(f,s)=>{const t=T(f,s,null,{font:{family:"DM Sans",style:"Medium"},size:28,lh:36,fills:solid(GOLD),w:860,x:110,y:120,name:"Instrução de produção (oculta)"});t.visible=false;return t;};
function wmark(f,c,x,y,w){const i=SRC.wm.createInstance();f.appendChild(i);i.name="Marca d'água CN";i.resize(w,w*612/861);i.x=x;i.y=y;i.opacity=c?0.07:0.06;return i;}
function chrome(f,c,{counter,counterY=78,arraste,number,chip,wm}){
  if(wm) wmark(f,c,wm.x,wm.y,wm.w);
  if(number) T(f,number,null,{font:{family:"DM Sans",style:"Thin"},size:300,lh:300,ls:-6,fills:solid(GOLD,c?0.28:0.16),align:"RIGHT",w:400,x:570,y:140,name:"Número grande"});
  if(counter) T(f,counter,null,{font:{family:"DM Sans",style:"Medium"},size:26,lh:32,ls:4,fills:solid(ink(c),0.6),align:"RIGHT",w:300,x:670,y:counterY,name:"Contador"});
  if(arraste){const a=figma.createAutoLayout("HORIZONTAL",{name:"Arraste",itemSpacing:16});f.appendChild(a);a.fills=[];a.counterAxisAlignItems="CENTER";
    T(a,"Arraste",null,{font:{family:"DM Sans",style:"Medium"},size:26,lh:32,ls:1,fills:solid(ink(c),0.7),name:"Arraste"});
    const l=figma.createRectangle();a.appendChild(l);l.resize(64,1.5);l.fills=solid(ink(c),0.7);l.name="Linha";a.x=970-a.width;a.y=1190-a.height/2;}
  if(chip){const k=figma.createAutoLayout("HORIZONTAL",{name:"Etiqueta",paddingLeft:30,paddingRight:30,paddingTop:14,paddingBottom:14});f.appendChild(k);
    k.cornerRadius=14;k.fills=solid(ink(c),c?0.05:0.08);k.strokes=solid(ink(c),c?0.18:0.16);k.strokeWeight=1;
    T(k,chip.t,null,{font:{family:"DM Sans",style:"Medium"},size:32,lh:40,ls:0,fills:solid(ink(c),0.92),name:"Etiqueta texto"});k.x=110;k.y=chip.y;}
}
function board(name,idx){const b=figma.createFrame();pg.appendChild(b);b.name=name;b.fills=[];b.clipsContent=false;b.resizeWithoutConstraints(5800,3370);b.x=0;b.y=idx*3700;return b;}
function newF(parent,name,h,c,x,y,o={}){
  const f=figma.createFrame();parent.appendChild(f);f.name=name;f.resizeWithoutConstraints(1080,h);f.x=x;f.y=y;f.clipsContent=true;
  if(o.noBg){f.fills=[];}
  else{f.fills=vpaint(c?vCla:vMar);
    if(!c){const e=SRC.ef.clone();f.appendChild(e);e.x=0;e.y=0;
      if(h!==1350){e.resizeWithoutConstraints(1080,h);for(const k of e.children) if(k.type==="RECTANGLE") k.resizeWithoutConstraints(1080,h);}}}
  const l=(c?SRC.lL:SRC.lD).clone();f.appendChild(l);l.x=390;l.y=(h===1350?1190:1500)-l.height/2;
  return f;
}
function fitText(t,maxL,minSize){while(lines(t)>maxL&&t.fontSize>minSize){const s=t.fontSize-8;t.fontSize=s;t.lineHeight={unit:"PIXELS",value:Math.round(s*(LH(t)/ (s+8)))};t.letterSpacing={unit:"PIXELS",value:-Math.round(s/26)};}}
// CAPA (carrossel 1350 ou Reel 1920): círculos + texto centralizado + título 150 em degradê
function cover(f,h,blocks,o={}){
  const c=SRC.circ.clone();f.insertChild(f.findChild(n=>n.name==="Efeito")?1:0,c);c.x=0;c.y=0;
  if(h!==1350){c.resizeWithoutConstraints(1080,h);for(const k of c.children) k.y+=290;}
  const cy=h===1350?610:900;
  const box=figma.createAutoLayout("VERTICAL",{name:"Texto"});box.fills=[];box.counterAxisAlignItems="CENTER";
  f.appendChild(box);box.resize(900,10);box.counterAxisSizingMode="FIXED";box.primaryAxisSizingMode="AUTO";
  const sp=hh=>{const s=figma.createFrame();s.name="Espaço";s.fills=[];s.resize(10,hh);box.appendChild(s);};
  const mk=(chars,style,oo)=>{const t=figma.createText();box.appendChild(t);t.textStyleId=style.id;
    if(oo.font) t.fontName=oo.font; t.characters=chars;t.name=oo.name;
    if(oo.size) t.fontSize=oo.size; if(oo.lh) t.lineHeight={unit:"PIXELS",value:oo.lh}; if(oo.ls!==undefined) t.letterSpacing={unit:"PIXELS",value:oo.ls};
    t.fills=oo.fills;t.textAlignHorizontal="CENTER";
    for(const w of (oo.bold||[])){const i=chars.indexOf(w);if(i<0){warn.push("bold? "+w);continue;}t.setRangeFontName(i,i+w.length,{family:"DM Sans",style:"Bold"});}
    for(const w of (oo.goldPlain||[])){const i=chars.indexOf(w);if(i<0){warn.push("gold? "+w);continue;}t.setRangeFills(i,i+w.length,solid(GOLD));}
    t.textAutoResize="HEIGHT";t.layoutSizingHorizontal="FILL";return t;};
  for(const b of blocks){
    if(b.ab){mk(b.ab,sAb,{name:"Abertura",size:46,lh:54,ls:-0.5,fills:solid(OFF),bold:b.bold});sp(18);}
    if(b.ti){const s=b.size||150;const t=mk(b.ti,sTi,{name:"Título (degradê)",size:s,lh:s-8,ls:-Math.round(s/25),fills:grad,goldPlain:b.goldPlain});
      fitText(t,b.max||(b.ti.split("\n").length),96);rep.push({f:f.name,n:"capa",lines:lines(t),exp:b.ti.split("\n").length,size:t.fontSize});}
    if(b.sub){sp(22);mk(b.sub,sAb,{name:"Apoio",size:b.subSize||40,lh:(b.subSize||40)+8,ls:b.subLs!==undefined?b.subLs:-0.5,fills:solid(OFF,0.88),bold:b.bold2,font:b.subFont});}
    if(b.sp) sp(b.sp);
  }
  sp(40);const fil=figma.createRectangle();box.appendChild(fil);fil.resize(120,3);fil.fills=solid(GOLD);fil.name="Filete dourado";
  box.x=90;box.y=Math.round(cy-box.height/2)+10;
  rep.push({f:f.name,top:box.y,bottom:box.y+box.height});
  return box;
}
// LÂMINAS INTERNAS 02–04 (padrão aprovado)
function inner(f,c,i,d){
  chrome(f,c,{counter:`0${i} / 05`,arraste:true,number:`0${i-1}`,chip:d.chip?{t:d.chip,y:300}:null});
  let y=416;
  if(d.ab){T(f,d.ab,sAb,{fills:txt(c),bold:d.abBold||[],w:860,x:110,y:416,name:"Abertura"});y=486+(d.ab.split("\n").length-1)*52;}
  const t=T(f,d.ti,sTi,{fills:txt(c),gold:d.gold||[],goldText:!c,ulT:c?6:5,w:860,x:110,y,name:"Título"});
  let n=0;while(t.y+t.height>(d.note?960:1000)&&n<4){t.fontSize=t.fontSize-8;t.lineHeight={unit:"PIXELS",value:t.fontSize};n++;}
  rep.push({f:f.name,lines:lines(t),exp:d.ti.split("\n").length,size:t.fontSize,bottom:Math.round(t.y+t.height)});
  Lline(f,c,Math.round(t.y+t.height+48));
  if(d.note) T(f,d.note,null,{font:{family:"DM Sans",style:"Medium"},size:24,lh:30,ls:0.5,fills:solid(ink(c),0.62),w:860,x:110,y:1090,name:"Fonte"});
}
// LÂMINA 05 — fechamento claro centralizado
function closing(f,d){
  chrome(f,true,{counter:"05 / 05",wm:{x:600,y:620,w:760}});
  const t=T(f,d.ti,sTi,{fills:txt(true),align:"CENTER",w:860,x:110,y:0,name:"Título",goldPlain:[]});
  const k=T(f,d.comp,sAp,{fills:txt(true),bold:d.compBold||[],align:"CENTER",w:860,x:110,y:0,name:"Complemento"});
  const H=t.height+40+3+31+k.height;const top=Math.round(616-H/2);
  t.y=top;rect(f,504,top+t.height+40,72,3,solid(GOLD),"Filete dourado");k.y=top+t.height+40+3+31;
  rep.push({f:f.name,lines:lines(t),exp:d.ti.split("\n").length,compLines:lines(k),top,bottom:Math.round(k.y+k.height)});
}
// CARD DE FEED (padrão do post avulso aprovado)
function card(f,c,d){
  const cen=!!d.center;const al=cen?"CENTER":"LEFT";
  wmark(f,c,560,560,820);
  const els=[];
  const fil=rect(f,cen?504:110,0,72,3,solid(GOLD),"Filete dourado");els.push([fil,40]);
  if(d.ab){const a=T(f,d.ab,sAb,{fills:txt(c),bold:d.abBold||[],align:al,w:860,x:110,y:0,name:"Abertura"});els.push([a,24]);}
  const t=T(f,d.ti,sTi,{fills:c?txt(true):grad,goldPlain:d.tiGold||[],align:al,w:860,x:110,y:0,name:c?"Título":"Título (degradê)"});
  if(d.tiSize){t.fontSize=d.tiSize;t.lineHeight={unit:"PIXELS",value:Math.round(d.tiSize*0.95)};t.letterSpacing={unit:"PIXELS",value:-Math.round(d.tiSize/26)};}
  if(d.tiGold&&!c) for(const w of d.tiGold){const i=d.ti.indexOf(w);if(i>=0) t.setRangeFills(i,i+w.length,solid(GOLD));}
  els.push([t,64]);
  rep.push({f:f.name,lines:lines(t),exp:d.ti.split("\n").length});
  if(d.comp){const k=T(f,d.comp,sAp,{fills:txt(c),gold:d.compGold||[],goldText:!c,ulT:2.5,ulO:7,bold:d.compBold||[],align:al,w:860,x:110,y:0,name:"Complemento"});els.push([k,52]);rep.push({f:f.name,n:"comp",lines:lines(k),exp:d.comp.split("\n").length});}
  let H=0;els.forEach(([e,g],i)=>{H+=e.height+(i<els.length-1?g:0);});if(!cen) H+=52+61;
  let y=Math.round(600-H/2);
  els.forEach(([e,g],i)=>{e.y=y;y+=e.height+g;});
  if(!cen) Lline(f,c,y);
  rep.push({f:f.name,top:Math.round(600-H/2),bottom:y+61});
}
// STORIES 1080×1920 — área segura: 250 px no topo, 330 px na base
function story(f,c,n,d){
  if(d.note) hidden(f,d.note);
  if(d.kind==="ovl"){T(f,`0${n} / 03`,null,{font:{family:"DM Sans",style:"Medium"},size:26,lh:32,ls:4,fills:solid(OFF,0.8),align:"RIGHT",w:300,x:670,y:280,name:"Contador"});return;}
  chrome(f,c,{counter:`0${n} / 03`,counterY:280,wm:c?{x:560,y:1000,w:820}:null});
  const big=d.kind==="q";const s=big?104:(d.kind==="stk"?92:88);
  const t=T(f,d.t,null,{font:{family:"DM Sans",style:"ExtraBold"},size:s,lh:Math.round(s*1.02),ls:-Math.round(s/28),fills:(!c&&big)?grad:txt(c),gold:d.gold||[],goldText:!c,ulT:5,ulO:10,w:860,x:110,y:0,name:"Texto"});
  const top=(d.kind==="stk"||d.link)?430:Math.round(880-(t.height+43)/2);
  rect(f,110,top,72,3,solid(GOLD),"Filete dourado");t.y=top+40;
  if(d.kind==="txt"&&!d.link) Lline(f,c,Math.round(t.y+t.height+48));
  rep.push({f:f.name,lines:lines(t),bottom:Math.round(t.y+t.height)});
}
async function buildDate(idx,dd,D){
  const b=board(`Prancha ${dd}/12`,idx);const P=`2026-12-${dd}_`;
  if(D.clone){for(let i=0;i<D.clone.length;i++){const o=await G(D.clone[i]);const k=o.clone();b.appendChild(k);k.x=i*1180;k.y=0;k.name=P+"FEED_0"+(i+1);}}
  if(D.car){const c=D.car;
    const f1=newF(b,P+"FEED_01",1350,false,0,0);chrome(f1,false,{counter:"01 / 05",arraste:true});cover(f1,1350,c.cover);
    for(let i=2;i<=4;i++){const cl=(i===3);const f=newF(b,P+"FEED_0"+i,1350,cl,(i-1)*1180,0);inner(f,cl,i,c.s[i-2]);}
    const f5=newF(b,P+"FEED_05",1350,true,4*1180,0);closing(f5,c.end);}
  if(D.card){const f=newF(b,P+"FEED_01",1350,!!D.card.clara,0,0);card(f,!!D.card.clara,D.card);}
  if(D.reel){const f=newF(b,P+"REEL_CAPA",1920,false,0,0);cover(f,1920,D.reel);if(D.reelNote) hidden(f,D.reelNote);}
  const sy=(D.car||D.card||D.clone)?1450:0;const sx=D.reel?1180:0;
  D.st.forEach((s,i)=>{const cl=s.c!==undefined?s.c:(i===1);const f=newF(b,P+"STORY_0"+(i+1),1920,cl,sx+i*1180,sy,{noBg:s.kind==="ovl"});story(f,cl,i+1,s);});
  return b.id;
}
const old=pg.children.filter(n=>DATES.includes(n.name.slice(9,11)));for(const n of old) n.remove();
