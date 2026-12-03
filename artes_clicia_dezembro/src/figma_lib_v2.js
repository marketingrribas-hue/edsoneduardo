// Biblioteca v2 — kit visual aprovado (prévia v4) adaptado a textos longos.
// Fica guardada no Figma (texto oculto "_biblioteca") e é executada com os dados de cada lote (variável DATA).
await Promise.all(["Regular","ExtraBold","Bold","Medium","Thin","SemiBold"].map(s=>figma.loadFontAsync({family:"DM Sans",style:s})));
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
const pg=figma.root.children.find(p=>p.name==="Produção 04/12 a 04/01");
const warn=[],rep=[];
const ink=c=>c?NAVY:OFF;const txt=c=>vpaint(c?vMar:vTxt);
const LH=t=>t.lineHeight.unit==="PIXELS"?t.lineHeight.value:t.fontSize*1.2;
const lines=t=>Math.round(t.height/LH(t));
const DM=s=>({family:"DM Sans",style:s});
// marcação: [[trecho]] = destaque dourado sublinhado · **trecho** = negrito
function parse(s){let out="",g=[],b=[];const re=/\[\[(.+?)\]\]|\*\*(.+?)\*\*/g;let m,last=0;
  while((m=re.exec(s))){out+=s.slice(last,m.index);const st=out.length;const t=m[1]||m[2];out+=t;(m[1]?g:b).push([st,out.length]);last=re.lastIndex;}
  out+=s.slice(last);return {s:out,g,b};}
function T(parent,raw,o={}){
  const p=parse(raw);const t=figma.createText();parent.appendChild(t);
  if(o.style) t.textStyleId=o.style.id;
  t.fontName=DM(o.font||"Regular");
  if(o.size) t.fontSize=o.size;
  if(o.ls!==undefined) t.letterSpacing={unit:"PIXELS",value:o.ls};
  if(o.lh) t.lineHeight={unit:"PIXELS",value:o.lh};
  t.characters=p.s;t.name=o.name||p.s.slice(0,30);
  t.fills=o.fills;t.textAlignHorizontal=o.align||"LEFT";
  if(o.w){t.textAutoResize="HEIGHT";t.resize(o.w,t.height);} else t.textAutoResize="WIDTH_AND_HEIGHT";
  for(const [i,j] of p.b) t.setRangeFontName(i,j,DM(o.boldFont||"Bold"));
  for(const [i,j] of p.g){
    if(o.goldText!==false) t.setRangeFills(i,j,solid(GOLD));
    if(o.ul!==false){t.setRangeTextDecoration(i,j,"UNDERLINE");
      t.setRangeTextDecorationThickness(i,j,{unit:"PIXELS",value:o.ulT||Math.max(2,Math.round((o.size||40)/18))});
      t.setRangeTextDecorationOffset(i,j,{unit:"PIXELS",value:o.ulO||Math.max(5,Math.round((o.size||40)/9))});
      t.setRangeTextDecorationColor(i,j,{value:{type:"SOLID",color:GOLD}});}
  }
  if(o.x!==undefined) t.x=o.x; if(o.y!==undefined) t.y=o.y;
  return t;
}
const rect=(p,x,y,w,h,fills,name)=>{const r=figma.createRectangle();p.appendChild(r);r.resize(w,h);r.x=x;r.y=y;r.fills=fills;r.name=name;return r;};
const Lline=(f,c,y)=>{rect(f,110,y,1.5,60,solid(ink(c),0.45),"Traço L vertical");rect(f,110,y+60,320,1.5,solid(ink(c),0.45),"Traço L horizontal");};
const hidden=(f,s)=>{const t=T(f,s,{font:"Medium",size:28,lh:36,fills:solid(GOLD),w:860,x:110,y:60,name:"Instrução de produção (oculta)"});t.visible=false;return t;};
function wmark(f,c,x,y,w){const i=SRC.wm.createInstance();f.appendChild(i);i.name="Marca d'água CN";i.resize(w,w*612/861);i.x=x;i.y=y;i.opacity=c?0.07:0.06;return i;}
function counter(f,c,s,y){return T(f,s,{font:"Medium",size:26,lh:32,ls:4,fills:solid(ink(c),0.6),align:"RIGHT",w:300,x:670,y,name:"Contador"});}
function arraste(f,c){const a=figma.createAutoLayout("HORIZONTAL",{name:"Arraste",itemSpacing:16});f.appendChild(a);a.fills=[];a.counterAxisAlignItems="CENTER";
  T(a,"Arraste",{font:"Medium",size:26,lh:32,ls:1,fills:solid(ink(c),0.7),name:"Arraste"});
  const l=figma.createRectangle();a.appendChild(l);l.resize(64,1.5);l.fills=solid(ink(c),0.7);l.name="Linha";a.x=970-a.width;a.y=1190-a.height/2;}
function chip(f,c,s,x,y){const k=figma.createAutoLayout("HORIZONTAL",{name:"Etiqueta",paddingLeft:30,paddingRight:30,paddingTop:14,paddingBottom:14});f.appendChild(k);
  k.cornerRadius=14;k.fills=solid(ink(c),c?0.05:0.08);k.strokes=solid(ink(c),c?0.18:0.16);k.strokeWeight=1;
  T(k,s,{font:"Medium",size:32,lh:40,ls:0,fills:solid(ink(c),0.92),name:"Etiqueta texto"});k.x=x;k.y=y;return k;}
function board(name,idx,w){const b=figma.createFrame();pg.appendChild(b);b.name=name;b.fills=[];b.clipsContent=false;b.resizeWithoutConstraints(w,3370);b.x=0;b.y=idx*3700;return b;}
function newF(parent,name,h,c,x,y){
  const f=figma.createFrame();parent.appendChild(f);f.name=name;f.resizeWithoutConstraints(1080,h);f.x=x;f.y=y;f.clipsContent=true;
  f.fills=vpaint(c?vCla:vMar);
  if(!c){const e=SRC.ef.clone();f.appendChild(e);e.x=0;e.y=0;
    if(h!==1350){e.resizeWithoutConstraints(1080,h);for(const k of e.children) if(k.type==="RECTANGLE") k.resizeWithoutConstraints(1080,h);}}
  const l=(c?SRC.lL:SRC.lD).clone();f.appendChild(l);l.x=390;l.y=(h===1350?1190:1500)-l.height/2;
  return f;
}
// pilha vertical de elementos [node, gapDepois]
function stack(els,top){let y=top;for(const [e,g] of els){e.y=Math.round(y);y+=e.height+g;}return y;}
const stackH=els=>els.reduce((a,[e,g],i)=>a+e.height+(i<els.length-1?g:0),0);
// CAPA (carrossel 1350 ou Reel 1920): círculos + texto centralizado + título em degradê
function cover(f,h,blocks){
  const c=SRC.circ.clone();f.insertChild(1,c);c.x=0;c.y=0;
  if(h!==1350){c.resizeWithoutConstraints(1080,h);for(const k of c.children) k.y+=290;}
  const cy=h===1350?610:900;
  const box=figma.createAutoLayout("VERTICAL",{name:"Texto"});box.fills=[];box.counterAxisAlignItems="CENTER";
  f.appendChild(box);box.resize(900,10);box.counterAxisSizingMode="FIXED";box.primaryAxisSizingMode="AUTO";
  const sp=hh=>{const s=figma.createFrame();s.name="Espaço";s.fills=[];s.resize(10,hh);box.appendChild(s);};
  const add=(raw,o)=>{const t=T(box,raw,{...o,align:"CENTER"});t.textAutoResize="HEIGHT";t.layoutSizingHorizontal="FILL";return t;};
  for(const b of blocks){
    if(b.ab){add(b.ab,{style:sAb,font:"Regular",size:46,lh:54,ls:-0.5,fills:solid(OFF),name:"Abertura",ul:false});sp(18);}
    if(b.ti){const s=b.size||150;const t=add(b.ti,{style:sTi,font:"ExtraBold",size:s,lh:s-8,ls:-Math.round(s/25),fills:grad,name:"Título (degradê)",ul:false});
      let n=0;while(lines(t)>b.ti.split("\n").length&&n<8){const z=t.fontSize-8;t.fontSize=z;t.lineHeight={unit:"PIXELS",value:z-8};t.letterSpacing={unit:"PIXELS",value:-Math.round(z/25)};n++;}
      rep.push({f:f.name,n:"capa",lines:lines(t),exp:b.ti.split("\n").length,size:t.fontSize});}
    if(b.sub){sp(b.gap||26);add(b.sub,{font:b.subFont||"SemiBold",size:b.subSize||48,lh:(b.subSize||48)+10,ls:-0.5,fills:solid(OFF,0.92),name:"Apoio",ul:false});}
  }
  sp(40);const fil=figma.createRectangle();box.appendChild(fil);fil.resize(120,3);fil.fills=solid(GOLD);fil.name="Filete dourado";
  box.x=90;box.y=Math.round(cy-box.height/2)+10;
  rep.push({f:f.name,top:box.y,bottom:box.y+box.height});
}
// LÂMINA INTERNA (composição B, à esquerda): etiqueta opcional, frase de abertura forte, texto de apoio, itens numerados
function inner(f,c,i,N,d){
  counter(f,c,`0${i} / 0${N}`,78);arraste(f,c);
  const els=[];let hs=d.hs||66,bs=d.bs||40;
  const build=()=>{
    for(const [e] of els) e.remove();els.length=0;
    if(d.chip) els.push([chip(f,c,d.chip,110,0),40]);
    if(d.h) els.push([T(f,d.h,{font:"ExtraBold",size:hs,lh:Math.round(hs*1.1),ls:-Math.round(hs/30),fills:txt(c),w:860,x:110,name:"Frase principal",goldText:!c}),d.b||d.items?34:0]);
    if(d.items) d.items.forEach((it,k)=>{
      const g=figma.createFrame();f.appendChild(g);g.name="Item "+it.n;g.fills=[];g.resize(860,10);g.x=110;
      const num=T(g,it.n,{font:"ExtraBold",size:64,lh:64,ls:-2,fills:solid(GOLD),x:0,y:0,name:"Número"});
      const h=T(g,it.h,{font:"Bold",size:bs+6,lh:Math.round((bs+6)*1.25),ls:-0.5,fills:txt(c),w:760,x:100,y:4,name:"Item título"});
      let hh=h.y+h.height;
      if(it.b){const bb=T(g,it.b,{font:"Regular",size:bs,lh:Math.round(bs*1.35),fills:solid(ink(c),0.86),w:760,x:100,y:hh+10,name:"Item texto"});hh=bb.y+bb.height;}
      g.resize(860,Math.max(64,hh));els.push([g,k<d.items.length-1?40:(d.foot?40:0)]);});
    if(d.b) els.push([T(f,d.b,{font:"Regular",size:bs,lh:Math.round(bs*1.36),ls:-0.2,fills:solid(ink(c),0.86),w:860,x:110,name:"Texto de apoio",goldText:!c}),0]);
    if(d.foot) els.push([T(f,d.foot,{font:"SemiBold",size:bs,lh:Math.round(bs*1.36),ls:-0.2,fills:txt(c),w:860,x:110,name:"Fechamento"}),0]);
  };
  build();let H=stackH(els)+48+61;let n=0;
  while(H>780&&n<6){hs-=4;bs-=2;build();H=stackH(els)+48+61;n++;}
  const top=Math.max(300,Math.round(700-H/2));
  const end=stack(els,top);Lline(f,c,Math.round(end+48));
  const small=top<460;
  const num=T(f,`0${i-1}`,{font:"Thin",size:small?200:300,lh:small?200:300,ls:-6,fills:solid(GOLD,c?0.28:0.16),align:"RIGHT",w:400,x:570,y:small?110:140,name:"Número grande"});
  f.insertChild(c?0:1,num);
  rep.push({f:f.name,top,bottom:Math.round(end+109),hs,bs});
}
// LÂMINA FINAL (composição A, centralizada, clara)
function closing(f,N,d){
  counter(f,true,`0${N} / 0${N}`,78);wmark(f,true,600,620,760);
  const t=T(f,d.t,{font:"ExtraBold",size:d.size||84,lh:Math.round((d.size||84)*1.06),ls:-3,fills:txt(true),align:"CENTER",w:860,x:110,name:"Chamada",ulT:5,ulO:9});
  const fil=rect(f,504,0,72,3,solid(GOLD),"Filete dourado");
  const H=t.height+44+3;const top=Math.round(600-H/2);t.y=top;fil.y=top+t.height+44;
  rep.push({f:f.name,lines:lines(t),top,bottom:top+H});
}
// CARD DE FEED (composição do post avulso aprovado)
function card(f,c,d){
  const cen=!!d.center;const al=cen?"CENTER":"LEFT";
  wmark(f,c,560,560,820);
  const els=[];
  els.push([rect(f,cen?504:110,0,72,3,solid(GOLD),"Filete dourado"),40]);
  if(d.ab) els.push([T(f,d.ab,{style:sAb,font:"Regular",size:44,lh:52,ls:-0.5,fills:txt(c),align:al,w:860,x:110,name:"Abertura",boldFont:"Bold"}),24]);
  const s=d.size||104;
  const t=T(f,d.ti,{style:sTi,font:"ExtraBold",size:s,lh:Math.round(s*(s>130?0.95:1)),ls:-Math.round(s/26),fills:c?txt(true):grad,align:al,w:860,x:110,name:c?"Título":"Título (degradê)",ul:false});
  els.push([t,56]);rep.push({f:f.name,lines:lines(t),exp:d.ti.split("\n").length});
  if(d.comp) els.push([T(f,d.comp,{style:sAp,font:"Regular",size:38,lh:50,fills:txt(c),align:al,w:860,x:110,name:"Complemento",ulT:2.5,ulO:7,goldText:!c}),52]);
  const H=stackH(els)+(cen?0:52+61);const end=stack(els,Math.round(600-H/2));
  if(!cen) Lline(f,c,Math.round(end));
  rep.push({f:f.name,top:Math.round(600-H/2),bottom:Math.round(600+H/2)});
}
// STORIES 1080×1920 — área segura: 250 px no topo, 330 px na base (logo centrada acima dela)
function story(f,c,n,d){
  if(d.note) hidden(f,d.note);
  counter(f,c,`0${n} / 03`,280);
  if(c) wmark(f,c,560,1000,820);
  const big=!d.b&&!d.items;let hs=d.hs||(big?100:78),bs=d.bs||46;
  const els=[];
  const build=()=>{for(const [e] of els) e.remove();els.length=0;
    els.push([rect(f,110,0,72,3,solid(GOLD),"Filete dourado"),40]);
    if(d.h) els.push([T(f,d.h,{font:"ExtraBold",size:hs,lh:Math.round(hs*1.06),ls:-Math.round(hs/28),fills:(!c&&n===1)?grad:txt(c),w:860,x:110,name:"Frase principal",goldText:!c}),d.b?38:0]);
    if(d.b) els.push([T(f,d.b,{font:"Regular",size:bs,lh:Math.round(bs*1.36),ls:-0.2,fills:solid(ink(c),0.88),w:860,x:110,name:"Texto",goldText:!c}),0]);};
  build();
  const lim=d.stk?620:1000;let k=0;
  while(stackH(els)>lim&&k<8){hs-=4;bs-=2;build();k++;}
  const H=stackH(els);const top=d.stk?Math.max(400,Math.round(760-H/2)):Math.max(400,Math.round(900-H/2));
  const end=stack(els,top);
  if(d.stk&&end>1080) warn.push("sticker sem espaço "+f.name);
  rep.push({f:f.name,top,bottom:Math.round(end),hs,bs,stk:!!d.stk});
}
async function buildDate(idx,key,D){
  const N=D.car?D.car.s.length+2:0;
  const b=board(`Prancha ${key}`,idx,D.car?(N*1180-100):3440+(D.reel?1180:0));const P=`${key}_`;
  if(D.car){const c=D.car;
    const f1=newF(b,P+"FEED_01",1350,false,0,0);counter(f1,false,`01 / 0${N}`,78);arraste(f1,false);cover(f1,1350,c.cover);
    c.s.forEach((s,k)=>{const i=k+2;const cl=(i%2===1);const f=newF(b,P+"FEED_0"+i,1350,cl,(i-1)*1180,0);inner(f,cl,i,N,s);});
    const fz=newF(b,P+"FEED_0"+N,1350,true,(N-1)*1180,0);closing(fz,N,c.end);}
  if(D.card){const f=newF(b,P+"FEED_01",1350,!!D.card.clara,0,0);card(f,!!D.card.clara,D.card);}
  if(D.reel){const f=newF(b,P+"REEL_CAPA",1920,false,0,0);cover(f,1920,D.reel);if(D.reelNote) hidden(f,D.reelNote);}
  const sy=(D.car||D.card)?1450:0;const sx=D.reel?1180:0;
  D.st.forEach((s,i)=>{const cl=i===1;const f=newF(b,P+"STORY_0"+(i+1),1920,cl,sx+i*1180,sy);story(f,cl,i+1,s);});
  return b.id;
}
const out=[];
for(const [idx,key,D] of DATA){const old=pg.findChild(n=>n.name===`Prancha ${key}`);if(old) old.remove();out.push([key,await buildDate(idx,key,D)]);}
return {out,rep:rep.filter(r=>r.lines!==undefined&&r.exp!==undefined&&r.lines!==r.exp||r.bottom>1110&&!/STORY|REEL/.test(r.f)||r.top<300||(/STORY/.test(r.f)&&r.bottom>1420)),warn,n:rep.length};
