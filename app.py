# -*- coding: utf-8 -*-
# 💐 Regalo sorpresa en Streamlit: caja ASCII -> ramo ASCII 3D giratorio.
# Streamlit solo es el contenedor; toda la animación corre en el navegador (canvas + requestAnimationFrame).
import json
import streamlit as st
import streamlit.components.v1 as components

# ======================= VARIABLES FÁCILES DE CAMBIAR =======================
TEXTOS = {
    "arriba": "PARA LA FLOJI MÁS LINDA DE TODAS",
    "abajo": "Hay cosas que también se pueden programar con el corazón",
    "hint": "toca para abrir 🎁",
}
VELOCIDAD_GIRO = 0.55          # radianes/segundo (0.3 lento · 1.0 rápido)
CANTIDAD_PARTICULAS = 150      # partículas ambientales simultáneas (baja a ~80 si el celu va lento)
AUTO_ABRIR_SEG = 6             # segundos hasta que se abre sola
COLORES = {
    "pastel": "#ffd1dc", "fuerte": "#ff6fa5", "blanco": "#fff8f0",
    "verde1": "#3f8f5a", "verde2": "#6fbf73", "dorado": "#ffd77a",
}
# ============================================================================

st.set_page_config(page_title="Para vos flojita 💐", page_icon="💐", layout="wide")

# Oculta menú/header/footer, quita márgenes y deja el iframe a pantalla completa.
st.markdown("""
<style>
#MainMenu, header, footer, [data-testid="stHeader"], [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] {display:none !important;}
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
  background:#0f0a1f !important; overflow:hidden !important; margin:0 !important; padding:0 !important;}
.block-container, [data-testid="stMainBlockContainer"] {padding:0 !important; max-width:100% !important;}
[data-testid="stVerticalBlock"] {gap:0 !important;}
iframe {position:fixed !important; top:0; left:0; width:100vw !important; height:100vh !important;
        height:100dvh !important; border:0 !important; z-index:1000;}
</style>
""", unsafe_allow_html=True)

HTML = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>
html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;touch-action:manipulation;user-select:none;-webkit-user-select:none;
 background:radial-gradient(ellipse at 50% 52%,rgba(255,111,165,.13),transparent 62%),linear-gradient(165deg,#0f0a1f 0%,#1b0e2f 55%,#2a1038 100%)}
canvas{position:fixed;inset:0;z-index:1}
.t{position:fixed;left:0;right:0;z-index:2;text-align:center;opacity:0;transition:opacity 2.4s ease;padding:0 6vw;pointer-events:none;
 color:#ffe6ee;text-shadow:0 0 10px rgba(255,111,165,.85),0 0 26px rgba(255,209,220,.45);line-height:1.3}
#top{top:3.5vh;font-family:Georgia,'Palatino Linotype',serif;font-weight:600;letter-spacing:.14em;font-size:clamp(16px,3.5vw,34px)}
#bot{bottom:4vh;font-family:Georgia,'Palatino Linotype',serif;font-style:italic;font-size:clamp(14px,2.3vw,24px);letter-spacing:.04em}
#hint{bottom:7vh;font-family:Georgia,serif;font-size:clamp(14px,2.2vw,22px);letter-spacing:.12em;opacity:0;animation:bl 1.9s ease-in-out infinite}
#hint.gone{animation:none;opacity:0;transition:opacity .5s}
@keyframes bl{0%,100%{opacity:.25}50%{opacity:.95}}
.show{opacity:1}
</style></head><body>
<div id="top" class="t"></div><canvas id="c"></canvas><div id="bot" class="t"></div><div id="hint" class="t"></div>
<script>
(()=>{
"use strict";
const C=__CFG__, $=i=>document.getElementById(i);
const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,t)=>a+(b-a)*t;
const sm=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
const eo3=x=>1-Math.pow(1-clamp(x),3), ei3=x=>{x=clamp(x);return x*x*x};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const COL={};for(const k in C.col)COL[k]=hex(C.col[k]);
const WHITE=[255,255,255],Z0=[0,0,0];
const mix=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t];
const mul=(a,k)=>[a[0]*k,a[1]*k,a[2]*k];
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const nrm=a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l]};
const lin=(c,a,ka,b=Z0,kb=0,d=Z0,kd=0)=>[c[0]+a[0]*ka+b[0]*kb+d[0]*kd,c[1]+a[1]*ka+b[1]*kb+d[1]*kd,c[2]+a[2]*ka+b[2]*kb+d[2]*kd];
let seed=20240214;
function rnd(){seed=(seed+0x6D2B79F5)|0;let t=Math.imul(seed^(seed>>>15),1|seed);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}

/* ---------- Generación de nubes de puntos 3D (modelo) ---------- */
const newSet=()=>({a:[],n:0});
function add(S,p,n,c,k){S.a.push(p[0],p[1],p[2],n[0],n[1],n[2],c[0],c[1],c[2],k||0);S.n++}
function fin(S){S.d=Float32Array.from(S.a);S.a=null;return S}
// Superficie paramétrica P(t,s) muestreada con jitter; normal por diferencias finitas.
function patch(S,P,Cl,NT,NS,ax,jit,kd){
 for(let i=0;i<=NT;i++)for(let j=-NS;j<=NS;j++){
  let t=i/NT,s=j/NS;
  if(jit){t=clamp(t+(rnd()-.5)*.8/NT);s=clamp(s+(rnd()-.5)*.8/NS,-1,1)}
  const p=P(t,s),e=.012,et=t>.98?-e:e,es=s>.98?-e:e;
  let n=nrm(cross(sub(P(t+et,s),p),sub(P(t,s+es),p)));
  if(ax&&dot(n,ax)<0)n=[-n[0],-n[1],-n[2]];
  add(S,p,n,Cl(t,s),kd);
 }
}
function frm(a){const h=Math.abs(a[1])<.9?[0,1,0]:[1,0,0];const u=nrm(cross(h,a));return[u,cross(a,u)]}

// Lirio: 6 pétalos alargados, puntiagudos y curvados + estambres
function lilyCol(t,s,pink,tv){
 let c;
 if(pink){c=mix(COL.fuerte,COL.pastel,sm(.05,.95,t));c=mix(c,WHITE,.12*sm(.5,1,t));
  if(Math.abs(s)<.1)c=mul(c,.86);
  if(t>.15&&t<.7&&rnd()<.035)c=mix(c,[170,40,90],.7)}
 else{c=mix([250,232,185],COL.blanco,sm(0,.5,t));if(t<.18)c=mix([200,225,150],c,t/.18);
  if(Math.abs(s)<.1)c=mul(mix(c,[225,238,210],.5),.97)}
 return mul(c,tv*(1-.22*sm(.8,1,Math.abs(s))));
}
function lily(S,c,a,L,pink,tv){
 const[u,v]=frm(a),rot=rnd()*6.283,curl=.8+rnd()*.5,Wd=L*(.27+rnd()*.05);
 for(let k=0;k<6;k++){
  const ph=rot+k*Math.PI/3,r=lin(Z0,u,Math.cos(ph),v,Math.sin(ph)),sd=cross(a,r),sz=k%2?.94:1;
  patch(S,(t,s)=>{const w=Wd*sz*Math.pow(Math.sin(Math.PI*Math.pow(clamp(t),.8)),.8);
    return lin(c,a,L*sz*(.62*t-.5*curl*t*t)+w*s*s*.28,r,L*sz*.92*t,sd,s*w)},
   (t,s)=>lilyCol(t,s,pink,tv),11,4,a,true,0);
  const ph2=ph+.52,r2=lin(Z0,u,Math.cos(ph2),v,Math.sin(ph2));
  for(let i=0;i<=9;i++){const t=i/9;add(S,lin(c,a,L*(.1+.5*t),r2,L*.3*t*t),a,mix([240,240,200],WHITE,t),0)}
  const tp=lin(c,a,L*.6,r2,L*.3);
  for(let q=0;q<2;q++)add(S,[tp[0]+(rnd()-.5)*.03,tp[1]+(rnd()-.5)*.03,tp[2]+(rnd()-.5)*.03],a,pink?[235,130,55]:[255,205,90],2);
 }
 for(let i=0;i<=8;i++){const t=i/8;add(S,lin(c,a,L*.72*t,u,L*.1*t*t),a,i>6?[140,200,110]:[205,235,150],0)}
}
// Amapola: pétalos anchos tipo copa, centro oscuro con estambres
function poppyCol(t,s,pink,tv){
 let c=pink?mix([255,111,165],[255,190,212],sm(.15,1,t)):mix([232,220,235],[255,252,246],sm(.2,1,t));
 if(pink)c=mix(c,COL.fuerte,.5*(1-sm(0,.6,t)));
 c=mul(c,.97+.03*Math.sin(s*14));
 const bl=1-sm(0,.3,t);if(bl>0)c=mix(c,[96,44,110],bl*.9);
 return mul(c,tv*(1-.2*sm(.85,1,Math.abs(s))));
}
function poppy(S,c,a,R,pink,tv){
 const[u,v]=frm(a),rot=rnd()*6.283;
 for(let ly=0;ly<2;ly++)for(let k=0;k<5;k++){
  const ph=rot+(k+ly*.5)*2*Math.PI/5+(rnd()-.5)*.15,r=lin(Z0,u,Math.cos(ph),v,Math.sin(ph)),sd=cross(a,r);
  const sz=ly?.82:1,lift=ly?.05*R:0,ck=ly?1.45:1.25,rp=rnd()*6;
  patch(S,(t,s)=>{const q=clamp(t),th=q*ck,rad=R*sz*Math.sin(th)/Math.sin(ck)*.98;
    const h=lift+R*sz*.5*(1-Math.cos(th))/(1-Math.cos(ck))+.05*R*Math.sin(s*5+q*4+rp);
    const e=(q-.56)/.46,w=R*sz*(.88*Math.sqrt(Math.max(0,1-e*e))+.1*(1-q));
    return lin(c,a,h,r,rad,sd,s*w)},(t,s)=>poppyCol(t,s,pink,tv),8,4,a,true,0);
 }
 for(let i=0;i<60;i++){const th=rnd()*6.283,rr=Math.sqrt(rnd())*.42*R;
  add(S,lin(c,u,Math.cos(th)*rr,v,Math.sin(th)*rr,a,.06*R+.1*R*(1-rr/(.42*R))),a,rr<.16*R?[170,195,110]:[58,22,70],0)}
 for(let i=0;i<22;i++){const th=rnd()*6.283,rr=(.2+rnd()*.28)*R,h=(.08+rnd()*.22)*R,g=rnd(),
  col=g<.5?COL.dorado:(g<.8?[50,18,60]:[235,220,240]);
  add(S,lin(c,u,Math.cos(th)*rr,v,Math.sin(th)*rr,a,h),a,col,g<.5?2:0)}
}
// Capullo cerrado
function bud(S,c,a,len,pink){
 const[u,v]=frm(a);
 patch(S,(t,s)=>{const th=s*Math.PI,rr=.085*len/.3*Math.pow(Math.sin(Math.PI*Math.pow(clamp(t),.8)),.7);
   return lin(c,a,len*t,u,Math.cos(th)*rr,v,Math.sin(th)*rr)},
  (t)=>t<.22?mix(COL.verde1,COL.verde2,t*4):(pink?mix(COL.fuerte,COL.pastel,t):mix(COL.blanco,[255,225,235],t*.5)),12,7,null,true,0);
}
// Hoja lanceolada
function leaf(S,b,d,len,wid,bend,tn){
 d=nrm(d);let sd=Math.abs(d[1])>.95?[1,0,0]:nrm(cross(d,[0,1,0]));const up=cross(sd,d);
 const g=mix(COL.verde1,COL.verde2,tn);
 patch(S,(t,s)=>{const w=wid*Math.pow(Math.sin(Math.PI*Math.pow(clamp(t),.75)),.9);
   const p=lin(b,d,len*t,[0,-1,0],bend*t*t,sd,s*w);return lin(p,up,.3*w*Math.abs(s))},
  (t,s)=>{let c=mix(mul(g,.85),mul(g,1.15),t*.6+rnd()*.15);if(Math.abs(s)<.08)c=mix(c,[170,225,150],.45);return c},10,4,null,true,0);
}
function stem(S,p0,p1,bow,col){
 const n=22;for(let i=0;i<=n;i++){const t=i/n,k=Math.sin(Math.PI*t)*bow;
  add(S,[lerp(p0[0],p1[0],t)+p0[0]*k,lerp(p0[1],p1[1],t),lerp(p0[2],p1[2],t)+p0[2]*k],nrm(p0),mul(col,.8+rnd()*.4),0)}
}
// Gypsophila (nube de novia)
function gyp(S,p,a){
 const nb=3+((rnd()*2)|0);
 for(let b=0;b<nb;b++){
  const d=nrm([a[0]+(rnd()-.5)*1.1,a[1]+(rnd()-.5)*1.1+.1,a[2]+(rnd()-.5)*1.1]),e=lin(p,d,.2+rnd()*.18);
  for(let i=0;i<=6;i++)add(S,lin(p,sub(e,p),i/6),d,mul(COL.verde1,1.1),0);
  for(let i=0;i<16;i++){const q=[e[0]+(rnd()-.5)*.1,e[1]+(rnd()-.5)*.1,e[2]+(rnd()-.5)*.1];
   add(S,q,nrm([rnd()-.5,rnd()-.5,rnd()-.5+.3]),rnd()<.7?WHITE:mix(COL.pastel,COL.fuerte,.2),3)}
 }
}
function loop(S,k,U,V,rx,ry,col,kd){
 const c=lin(k,U,rx*.92);
 patch(S,(t,s)=>{const th=t*6.2832,rho=1-.26*(s*.5+.5);return lin(c,U,Math.cos(th)*rx*rho,V,Math.sin(th)*ry*rho)},
  (t)=>mix(col,[255,170,200],.28*(.5+.5*Math.sin(t*12.566))),44,3,null,false,kd);
}
function ball(S,k,r,col,kd){
 patch(S,(t,s)=>lin(k,[1,0,0],r*Math.sin(Math.PI*t)*Math.cos(Math.PI*s),[0,1,0],r*Math.cos(Math.PI*t)*.8,[0,0,1],r*Math.sin(Math.PI*t)*Math.sin(Math.PI*s)),()=>col,9,9,null,false,kd);
}

/* ---------- Caja de regalo (cuerpo + tapa) ---------- */
function buildBox(){
 const S=newSet(),pa=COL.pastel,st=COL.fuerte;
 for(const[ax,sg]of[[0,1],[0,-1],[1,1],[1,-1]]){
  const nv=ax===0?[sg,0,0]:[0,0,sg];
  patch(S,(t,s)=>ax===0?[sg*.8,-.6+1.2*t,s*.8]:[s*.8,-.6+1.2*t,sg*.8],(t,s)=>{
    let c=mix(mul(pa,.88),pa,t);const as=Math.abs(s);
    if(as<.15)c=as>.12?mul(st,.8):st;
    if(as>.97||t<.02||t>.98)c=mix(c,WHITE,.25);return c},26,38,nv,true,1);
 }
 return fin(S);
}
function buildLid(){
 const S=newSet(),lc=mix(COL.fuerte,COL.pastel,.4),rb=mul(COL.fuerte,.95),H=.88;
 patch(S,(t,s)=>[(t*2-1)*H,.15,s*H],(t,s)=>{const x=t*2-1;
   let c=(Math.abs(x)<.16||Math.abs(s)<.16)?rb:lc;if(Math.max(Math.abs(x),Math.abs(s))>.96)c=mix(c,WHITE,.3);return c},34,34,[0,1,0],true,1);
 for(const[ax,sg]of[[0,1],[0,-1],[1,1],[1,-1]]){
  patch(S,(t,s)=>ax===0?[sg*H,-.15+.3*t,s*H]:[s*H,-.15+.3*t,sg*H],(t,s)=>Math.abs(s)<.16?rb:mix(mul(lc,.9),lc,t),6,38,ax===0?[sg,0,0]:[0,0,sg],true,1);
 }
 const k=[0,.2,0];
 for(const ph of[0,Math.PI/2])for(const sg of[1,-1]){
  const U=[sg*Math.cos(ph),0,sg*Math.sin(ph)],V=nrm([-sg*.3*Math.cos(ph),1,-sg*.3*Math.sin(ph)]);
  loop(S,k,U,V,.3,.24,rb,1);
 }
 ball(S,k,.1,mul(COL.fuerte,.85),1);
 return fin(S);
}

/* ---------- El ramo ---------- */
function buildBouquet(){
 const S=newSet(),c0=[0,.3,0],N=20,types=[];
 for(let i=0;i<N;i++)types.push(i%4);
 for(let i=N-1;i>0;i--){const j=(rnd()*(i+1))|0;[types[i],types[j]]=[types[j],types[i]]}
 const ga=2.39996,B=[0,-.3,0];
 // hojas y ramitas de relleno (detrás de las flores)
 for(let i=0;i<13;i++){const yn=-.5+rnd()*1.4,rr=Math.sqrt(1-yn*yn),az=rnd()*6.283,d=[rr*Math.cos(az),yn,rr*Math.sin(az)];
  leaf(S,lin(c0,d,.72),[d[0],d[1]*.6+.15-(yn<0?.35:0),d[2]],.5+rnd()*.35,.09+rnd()*.04,.12+rnd()*.2,rnd())}
 for(let i=0;i<N;i++){
  const yn=1-(i+.5)/N*1.42,rr=Math.sqrt(Math.max(0,1-yn*yn)),az=i*ga,d=[rr*Math.cos(az),yn,rr*Math.sin(az)],rad=.9+rnd()*.1;
  const p=[d[0]*rad,c0[1]+d[1]*rad*.92,d[2]*rad];
  const a=nrm([d[0]+(rnd()-.5)*.25,d[1]+.12+(rnd()-.5)*.25,d[2]+(rnd()-.5)*.25]),ty=types[i],tv=.94+rnd()*.1;
  if(ty<2)lily(S,p,a,.42+rnd()*.07,ty===1,tv);else poppy(S,p,a,.3+rnd()*.05,ty===3,tv);
  stem(S,p,B,.08,mix(COL.verde1,COL.verde2,rnd()));
 }
 for(let i=0;i<9;i++){const yn=-.2+rnd()*1.1,rr=Math.sqrt(1-yn*yn),az=rnd()*6.283,d=[rr*Math.cos(az),yn,rr*Math.sin(az)];
  const p=lin(c0,d,.95+rnd()*.15);bud(S,p,nrm([d[0],d[1]+.2,d[2]]),.26+rnd()*.12,rnd()<.5);stem(S,p,B,.1,COL.verde1)}
 for(let i=0;i<20;i++){const yn=-.4+rnd()*1.35,rr=Math.sqrt(1-yn*yn),az=rnd()*6.283,d=[rr*Math.cos(az),yn,rr*Math.sin(az)];
  gyp(S,lin(c0,d,.85+rnd()*.12),d)}
 // papel de envolver (cono) con cinta y moño
 const pa=COL.pastel,st=COL.fuerte;
 patch(S,(t,s)=>{const th=s*Math.PI,q=clamp(t),rad=(.16+.62*Math.pow(q,1.1))*(1+.07*Math.sin(th*7)*q*q);
   return[rad*Math.cos(th),-1.6+1.42*q+.035*Math.sin(th*11)*Math.pow(q,5),rad*Math.sin(th)]},(t,s)=>{
   const th=s*Math.PI,fold=.5+.5*Math.sin(th*7);let c=mix(mul(pa,.9),[255,240,244],.3*fold);
   if(Math.abs(t-.5)<.045)c=Math.abs(t-.5)>.035?mul(st,.85):st;
   if(t>.95)c=mix(c,WHITE,.4);if(t<.1)c=mul(c,.85);return c},22,70,null,true,0);
 for(let i=0;i<14;i++){const x=(rnd()-.5)*.18,z=(rnd()-.5)*.18;stem(S,[x*.5,-1.4,z*.5],[x,-1.9+rnd()*.06,z],0,mix(COL.verde1,COL.verde2,rnd()))}
 const kn=[0,-.89,.5];
 for(const sg of[1,-1]){
  const U=[sg*Math.cos(.45),Math.sin(.45),0],V=[-sg*.43,.9,0];loop(S,kn,U,V,.22,.12,st,0);
  patch(S,(t,s)=>[kn[0]+sg*(.03+.14*t)+s*.045,kn[1]-.42*t,kn[2]+.01*t],()=>mul(st,.95),12,2,null,false,0);
 }
 ball(S,kn,.06,mul(st,.8),0);
 return fin(S);
}

/* ---------- Render ASCII 3D (z-buffer por celda) ---------- */
const cv=$('c'),ctx=cv.getContext('2d');
const CHARS=[' ','.',':','-','=','+','*','#','%','@','░','▒','▓','█'];
const LT=nrm([-.45,.65,.62]),PITCH=.16,DCAM=7;
let W,H,dpr,SC,cw,ch,cols,rows,cx,cy,zb,chb,colb,touched,nt=0;
const FS=[];
function resize(){
 dpr=Math.min(window.devicePixelRatio||1,2);W=innerWidth;H=innerHeight;
 cv.width=W*dpr;cv.height=H*dpr;cv.style.width=W+'px';cv.style.height=H+'px';
 SC=Math.min(.66*H/3.7,.95*W/3.1);
 const fs=Math.max(8,Math.min(15,3.7*SC/46));
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.font=fs+'px "Courier New",Consolas,Menlo,monospace';
 ctx.textAlign='center';ctx.textBaseline='top';
 cw=ctx.measureText('M').width||fs*.6;ch=fs;
 cols=Math.ceil(W/cw)+1;rows=Math.ceil(H/ch)+1;
 zb=new Float32Array(cols*rows).fill(-1e9);chb=new Uint8Array(cols*rows);colb=new Uint16Array(cols*rows);touched=new Int32Array(cols*rows);
 cx=W/2;cy=H*.5;
}
const m3=(a,b)=>{const r=new Array(9);for(let i=0;i<3;i++)for(let j=0;j<3;j++)r[i*3+j]=a[i*3]*b[j]+a[i*3+1]*b[3+j]+a[i*3+2]*b[6+j];return r};
function mat(ry,rx,rz){
 const cy_=Math.cos(ry),sy=Math.sin(ry),cx_=Math.cos(rx),sx=Math.sin(rx),cz=Math.cos(rz),sz=Math.sin(rz);
 return m3([cz,-sz,0,sz,cz,0,0,0,1],m3([1,0,0,0,cx_,-sx,0,sx,cx_],[cy_,0,sy,0,1,0,-sy,0,cy_]));
}
const CP=Math.cos(PITCH),SP=Math.sin(PITCH);
function draw(S,m,k,tx,ty,zm,al,bri){
 const d=S.d,n=S.n,sc=SC*zm;
 for(let i=0;i<n;i++){
  if(al<1&&((i*.6180339887)%1)>al)continue;
  const o=i*10,x=d[o],y=d[o+1],z=d[o+2];
  const X=(m[0]*x+m[1]*y+m[2]*z)*k+tx,Y1=(m[3]*x+m[4]*y+m[5]*z)*k+ty,Z1=(m[6]*x+m[7]*y+m[8]*z)*k;
  const Y=CP*Y1-SP*Z1,Zc=SP*Y1+CP*Z1,f=DCAM/(DCAM-Zc);
  const sx=cx+X*f*sc,sy=cy-Y*f*sc;if(sx<0||sy<0)continue;
  const ci=(sx/cw)|0,ri=(sy/ch)|0;if(ci>=cols||ri>=rows)continue;
  const idx=ri*cols+ci;if(Zc<=zb[idx])continue;
  const nx=d[o+3],ny=d[o+4],nz=d[o+5];
  const a1=m[0]*nx+m[1]*ny+m[2]*nz,b1=m[3]*nx+m[4]*ny+m[5]*nz,c1=m[6]*nx+m[7]*ny+m[8]*nz;
  const nY=CP*b1-SP*c1,nZ=SP*b1+CP*c1,kd=d[o+9];
  let b=.5+.5*Math.abs(a1*LT[0]+nY*LT[1]+nZ*LT[2]),c;
  if(kd===1)c=11+Math.min(2,Math.max(0,((b-.5)/.5*3)|0));
  else if(kd===2){c=9;b=1.1}
  else if(kd===3)c=b>.85?6:(b>.65?5:1);
  else c=4+Math.min(5,Math.max(0,((b-.5)/.5*6)|0));
  const mm=(.62+.42*b)*bri*(.82+.18*clamp((Zc+1.3)/2.6));
  const r=Math.min(255,d[o+6]*mm),g=Math.min(255,d[o+7]*mm),bl=Math.min(255,d[o+8]*mm);
  if(zb[idx]<-1e8)touched[nt++]=idx;
  zb[idx]=Zc;chb[idx]=c;colb[idx]=((r>>3)<<10)|((g>>3)<<5)|(bl>>3);
 }
}
function flush(){
 let last=-1;
 for(let q=0;q<nt;q++){
  const idx=touched[q],row=(idx/cols)|0,col=idx-row*cols,cc=colb[idx];
  if(cc!==last){ctx.fillStyle=FS[cc]||(FS[cc]=`rgb(${((cc>>10)&31)*8+4},${((cc>>5)&31)*8+4},${(cc&31)*8+4})`);last=cc}
  ctx.fillText(CHARS[chb[idx]],col*cw+cw/2,row*ch);zb[idx]=-1e9;
 }
 nt=0;
}

/* ---------- Partículas (pétalos, brillos, corazones, puntitos) ---------- */
const PAL={p:[COL.blanco,COL.pastel,[255,160,190],COL.fuerte,WHITE],h:[COL.pastel,COL.fuerte,[255,140,180],[255,200,215]],
 s:[WHITE,COL.dorado,COL.blanco],d:[COL.dorado,WHITE,COL.pastel]};
const rgba=(c,a)=>`rgba(${c[0]|0},${c[1]|0},${c[2]|0},${a})`;
let PT=[],prefill=0;
function mk(ty,x,y,vx,vy,L,burst){
 const p={ty,x,y,vx,vy,l:0,L,s:ty==='d'?1.2+Math.random()*1.6:4+Math.random()*5,r:Math.random()*6.28,vr:(Math.random()-.5)*5,
  c:PAL[ty][(Math.random()*PAL[ty].length)|0],ph:Math.random()*6.28,b:!!burst};
 if(!burst&&prefill>0&&(ty==='p'||ty==='h')){p.l=Math.random()*L*.85;p.y+=vy*p.l}
 PT.push(p);
}
function spawn(ty,un){
 if(ty==='p'){const vy=(40+Math.random()*50)*un;mk('p',cx+(Math.random()-.5)*Math.min(W,SC*5.5),-12,(Math.random()-.5)*14*un,vy,(H+40)/vy)}
 else if(ty==='h'){const y0=cy+SC*1.3*(.6+Math.random()*.8),vy=-(35+Math.random()*45)*un;mk('h',cx+(Math.random()-.5)*SC*2.6,y0,0,vy,Math.max(2,Math.min(9,(y0-H*.08)/-vy)))}
 else if(ty==='s')mk('s',cx+(Math.random()-.5)*SC*3.2,cy+(Math.random()-.5)*SC*3.4,0,0,.9+Math.random()*1.6);
 else mk('d',cx+(Math.random()-.5)*Math.min(W,SC*4.4),cy+(Math.random()-.5)*SC*3.6,(Math.random()-.5)*10*un,-(4+Math.random()*14)*un,3+Math.random()*3);
}
function burst(x,y,un){
 const T=['p','p','p','s','s','s','h','d','d'];
 for(let i=0;i<200;i++){const ty=T[(Math.random()*T.length)|0],a=Math.random()*6.283,v=(120+Math.random()*520)*un;
  mk(ty,x,y,Math.cos(a)*v,Math.sin(a)*v*.9-60*un,1.2+Math.random()*1.6,true)}
}
function star(x,y,s){ctx.beginPath();ctx.moveTo(x,y-s);ctx.quadraticCurveTo(x,y,x+s,y);ctx.quadraticCurveTo(x,y,x,y+s);ctx.quadraticCurveTo(x,y,x-s,y);ctx.quadraticCurveTo(x,y,x,y-s);ctx.fill()}
function heart(x,y,s){ctx.beginPath();ctx.moveTo(x,y+.9*s);ctx.bezierCurveTo(x-1.3*s,y-.1*s,x-.6*s,y-1.1*s,x,y-.4*s);
 ctx.bezierCurveTo(x+.6*s,y-1.1*s,x+1.3*s,y-.1*s,x,y+.9*s);ctx.fill()}
let amb=.25,isOpen=false;
function particles(dt){
 const un=clamp(SC/150,.6,1.5),cnt={p:0,h:0,s:0,d:0};
 for(const p of PT)if(!p.b)cnt[p.ty]++;
 const tot=C.particles*amb,tg={p:isOpen?.34:0,h:isOpen?.2:0,s:.28,d:.18};
 for(const ty in tg){let n=0;while(cnt[ty]<tg[ty]*tot&&n++<(prefill>0?5:2)){spawn(ty,un);cnt[ty]++}}
 const dr=Math.pow(.18,dt);
 for(let i=PT.length-1;i>=0;i--){
  const p=PT[i];p.l+=dt;if(p.l>=p.L){PT.splice(i,1);continue}
  const f=p.l/p.L;let al;
  if(p.b){p.vx*=dr;p.vy=p.vy*dr+(p.ty==='p'?60*un*dt:0);al=1-f;al*=al}
  else al=Math.pow(Math.sin(Math.PI*f),.5);
  if(p.ty==='p'&&!p.b)p.x+=Math.sin(p.l*1.6+p.ph)*26*un*dt;
  if(p.ty==='h'&&!p.b)p.x+=Math.sin(p.l*1.5+p.ph)*20*un*dt;
  p.x+=p.vx*dt;p.y+=p.vy*dt;p.r+=p.vr*dt;
  const tw=.5+.5*Math.sin(p.l*9+p.ph),s=p.s*un;
  if(p.ty==='p'){const k=.35+.65*Math.abs(Math.cos(p.l*2.2+p.ph)),co=Math.cos(p.r)*dpr,si=Math.sin(p.r)*dpr;
   ctx.globalCompositeOperation='source-over';ctx.fillStyle=rgba(p.c,al*.9);
   ctx.setTransform(co,si,-si,co,p.x*dpr,p.y*dpr);ctx.beginPath();ctx.ellipse(0,0,s*1.7,s*.8*k,0,0,6.2832);ctx.fill();ctx.setTransform(dpr,0,0,dpr,0,0)}
  else if(p.ty==='h'){ctx.globalCompositeOperation='source-over';ctx.fillStyle=rgba(p.c,al*.85);heart(p.x,p.y,s*1.3)}
  else if(p.ty==='s'){ctx.globalCompositeOperation='lighter';ctx.fillStyle=rgba(p.c,al*.07);ctx.beginPath();ctx.arc(p.x,p.y,s*1.3,0,6.2832);ctx.fill();
   ctx.fillStyle=rgba(p.c,al*(.5+.5*tw));star(p.x,p.y,s*(.6+.9*tw))}
  else{ctx.globalCompositeOperation='lighter';ctx.fillStyle=rgba(p.c,al*(.35+.65*tw));ctx.beginPath();ctx.arc(p.x,p.y,s,0,6.2832);ctx.fill()}
 }
 ctx.globalCompositeOperation='source-over';
}

/* ---------- Secuencia principal ---------- */
$('top').textContent=C.top;$('bot').textContent=C.bottom;$('hint').textContent=C.hint;
const boxSet=buildBox(),lidSet=buildLid(),bqSet=buildBouquet();
resize();addEventListener('resize',resize);addEventListener('orientationchange',()=>setTimeout(resize,200));
setTimeout(()=>$('hint').classList.add('show'),400);
let state='idle',tStart=-1,tShake=0,tOpen=0,ryS=0,ang=-.6,flash=0,lt=0,topOn=false,botOn=false,zmCur=1.35;
const nowS=()=>performance.now()/1000;
function open(t){if(state!=='idle')return;state='shake';tShake=t;ryS=.45*Math.sin(t*.8);$('hint').classList.remove('show');$('hint').classList.add('gone')}
addEventListener('pointerdown',()=>open(nowS()));
function frame(ms){
 const t=ms/1000;if(tStart<0){tStart=t;lt=t}
 const dt=Math.min(.05,t-lt);lt=t;
 if(state==='idle'&&t-tStart>C.auto)open(t);
 const sh=state==='idle'?0:t-tShake;
 if(state==='shake'&&sh>.75){state='opened';tOpen=t;isOpen=true;prefill=2.5;flash=1;burst(cx,cy,clamp(SC/150,.6,1.5))}
 const u=state==='opened'?t-tOpen:-1;
 if(prefill>0)prefill-=dt;
 let ry=.45*Math.sin(t*.8),sc=1,bx=0,by=.03*Math.sin(t*1.7),rz=0,zm=1.35;
 if(state==='idle'){sc=1+.045*Math.pow(Math.max(0,Math.sin(t*3.4)),10)+.01*Math.sin(t*1.6);amb=.25}
 else{
  const e=sm(0,.7,sh);ry=lerp(ryS,0,e);const amp=.012+.05*clamp(sh/.75);
  if(state==='shake'){bx=Math.sin(sh*70)*amp;by+=Math.cos(sh*55)*amp*.5;rz=Math.sin(sh*62)*amp*.8;sc=1+.04*e}
  if(state==='opened'){sc=1.04;amb=Math.min(1,.25+u/1.5)}
 }
 let lidY=0,lidX=0,lidRz=rz,lidRy=ry,lidA=1,boxA=1,boxY=by;
 let bk=.16,bty=-.25,eu=0;
 if(state==='opened'){
  const lu=clamp(u/1.5),el=eo3(lu);lidY=2.4*el;lidX=1.4*el;lidRz=-1.1*el;lidRy=ry+2.2*lu;lidA=1-sm(.45,1,lu);
  const bu=clamp((u-.3)/1.1);boxA=1-sm(.1,.9,bu);boxY=by-1.2*ei3(bu);
  eu=clamp((u-.3)/3);const e=eo3(eu);bk=lerp(.16,1,e);bty=lerp(-.25,.22,e);
  zm=lerp(1.35,1,sm(0,1,eu));ang+=C.spin*dt*sm(0,.6,eu);
  if(u>2.2&&!topOn){topOn=true;$('top').classList.add('show')}
  if(u>3.8&&!botOn){botOn=true;$('bot').classList.add('show')}
 }
 zmCur=zm;
 ctx.clearRect(0,0,W,H);
 if(boxA>.02)draw(boxSet,mat(ry,0,rz),sc,bx,boxY,zm,boxA,.55+.45*boxA);
 if(lidA>.02)draw(lidSet,mat(lidRy,0,lidRz),sc,bx+lidX,.75*sc+boxY+lidY,zm,lidA,.55+.45*lidA);
 if(state==='opened'){
  const sw=state==='opened'&&u>2?1:sm(0,2,u);
  draw(bqSet,mat(ang,.03*Math.sin(t*.9),.025*Math.sin(t*.7+1)),bk,0,bty+.02*Math.sin(t*1.3)*sw,zm,1,1);
 }
 flush();
 particles(dt);
 if(flash>.01){
  const R=Math.max(W,H)*.8,g=ctx.createRadialGradient(cx,cy,0,cx,cy,R);
  g.addColorStop(0,`rgba(255,240,246,${flash*.95})`);g.addColorStop(.35,`rgba(255,150,190,${flash*.35})`);g.addColorStop(1,'rgba(255,111,165,0)');
  ctx.globalCompositeOperation='lighter';ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  ctx.strokeStyle=`rgba(255,220,235,${flash*.8})`;ctx.lineWidth=3;ctx.beginPath();ctx.arc(cx,cy,(1-flash)*Math.max(W,H)*.7,0,6.2832);ctx.stroke();
  ctx.globalCompositeOperation='source-over';flash*=Math.exp(-dt*3.2);
 }
 requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
})();
</script></body></html>"""

cfg = {
    "top": TEXTOS["arriba"], "bottom": TEXTOS["abajo"], "hint": TEXTOS["hint"],
    "spin": VELOCIDAD_GIRO, "particles": CANTIDAD_PARTICULAS, "auto": AUTO_ABRIR_SEG, "col": COLORES,
}
components.html(HTML.replace("__CFG__", json.dumps(cfg, ensure_ascii=False)), height=800, scrolling=False)
