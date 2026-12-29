// lib.js — drawing on a 1920×1080 page, every frame a pure function of the second: easing, pictures, clips, type, the paper, the pointer.
const W=1920,H=1080,cv=document.getElementById('c'),ctx=cv.getContext('2d',{alpha:false});
const SANS='-apple-system,system-ui,Inter,sans-serif',INK='#1d1d1f';
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lerp=(a,b,k)=>a+(b-a)*k,sg=(t,a,b)=>b<=a?+(t>=a):cl((t-a)/(b-a));
const out=k=>1-Math.pow(1-cl(k),4),inn=k=>cl(k)**3,io=k=>{k=cl(k);return k<.5?8*k**4:1-Math.pow(-2*k+2,4)/2};
const back=k=>{k=cl(k);const c=1.5;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
function g(f){ctx.save();f();ctx.restore()}
function rr(x,y,w,h,r){ctx.beginPath();ctx.roundRect(x,y,w,h,r)}
function shadow(blur,y,a){ctx.shadowColor=`rgba(40,34,28,${a})`;ctx.shadowBlur=blur*SC;ctx.shadowOffsetY=y*SC}

// Pictures load on demand: a frame that misses some is painted again once they are in (see paint).
const PIC=new Map();let miss=[];
function pic(p){const o=PIC.get(p);if(o){o.at=performance.now();return o.im}miss.push(p);return null}
async function load(){const L=[...new Set(miss)];miss=[];await Promise.all(L.map(p=>new Promise(ok=>{const im=new Image();im.onload=async()=>{try{await im.decode()}catch(e){}PIC.set(p,{im,at:performance.now()});ok()};im.onerror=()=>{console.log('NO PICTURE '+p.slice(0,160));PIC.set(p,{im:null,at:0});ok()};im.src=p})));
 if(PIC.size>150){const s=[...PIC].filter(e=>e[0].includes('/clips/')).sort((a,b)=>a[1].at-b[1].at);for(const e of s.slice(0,Math.max(0,PIC.size-110)))PIC.delete(e[0])}}
const clip=(n,f)=>pic(ROOT+'clips/'+n+'/'+String(Math.round(cl(f,CLIPS[n].first,CLIPS[n].last))).padStart(5,'0')+'.jpg');
const track=(n,f)=>{const T=CLIPS[n].track;return T&&T.length?T[cl(Math.round(f),0,T.length-1)]:null};
function cover(im,x,y,w,h){if(!im)return;const r=w/h;let sw=im.width,sh=im.height,sx=0,sy=0;if(sw/sh>r){sx=(sw-sh*r)/2;sw=sh*r}else{sy=(sh-sw/r)/2;sh=sw/r}ctx.drawImage(im,sx,sy,sw,sh,x,y,w,h)}

// Type. o: w weight, c colour, a align, ls letter spacing in ems, f family
function face(size,o){ctx.font=`${o.w||500} ${size}px ${o.f||SANS}`;ctx.letterSpacing=(o.ls||0)*size+'px'}
function text(s,x,y,size,o={}){face(size,o);ctx.textAlign=o.a||'left';ctx.textBaseline='alphabetic';ctx.fillStyle=o.c||INK;ctx.fillText(s,x,y);ctx.letterSpacing='0px'}
function wide(s,size,o={}){face(size,o);const m=ctx.measureText(s).width;ctx.letterSpacing='0px';return m}

// The ground: matte paper in one colour, soft light, fine grain, a few dashed guides
let GR;function grain(){if(GR)return GR;const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d'),d=x.createImageData(512,512);for(let i=0;i<512*512;i++){const v=rnd(i)*255;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=11}x.putImageData(d,0,0);return GR=c}
function paper(c='#edeceb',lines=.6){ctx.fillStyle=c;ctx.fillRect(0,0,W,H);
 g(()=>{ctx.globalAlpha=.5;for(let i=0;i<4;i++){const x=[260,1500,900,1720][i],y=[220,300,980,900][i],q=ctx.createRadialGradient(x,y,0,x,y,460);q.addColorStop(0,i%2?'rgba(255,255,255,.55)':'rgba(214,212,208,.45)');q.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=q;ctx.fillRect(0,0,W,H)}});
 if(lines>0)g(()=>{ctx.globalAlpha=lines;ctx.strokeStyle='rgba(120,135,150,.28)';ctx.lineWidth=1;ctx.setLineDash([5,9]);ctx.beginPath();for(const x of[320,W-320]){ctx.moveTo(x,0);ctx.lineTo(x,H)}for(const y of[180,H-180]){ctx.moveTo(0,y);ctx.lineTo(W,y)}ctx.stroke()});
 g(()=>{ctx.globalCompositeOperation='multiply';ctx.fillStyle=ctx.createPattern(grain(),'repeat');ctx.fillRect(0,0,W,H)})}
function pointer(x,y,press=0,s=1.5){g(()=>{ctx.translate(x,y);s*=1-.16*press;ctx.scale(s,s);shadow(6,3,.35);const p=new Path2D('M0 0 L0 21.5 L5 16.9 L8.4 24.6 L12 23 L8.7 15.5 L15.4 15.2 Z');ctx.lineJoin='round';ctx.strokeStyle='#fff';ctx.lineWidth=3.4;ctx.stroke(p);ctx.shadowColor='transparent';ctx.fillStyle='#111';ctx.fill(p)})}

// FILM = {dur, cuts:[[start second, draw(t since the cut)] …]} — set by the film
async function paint(t){for(let n=0;n<6;n++){let c=FILM.cuts[0];for(const q of FILM.cuts)if(t>=q[0]-1e-6)c=q;ctx.setTransform(SC,0,0,SC,0,0);ctx.globalAlpha=1;ctx.fillStyle='#fff';ctx.fillRect(0,0,W,H);g(()=>c[1](t-c[0]));if(!miss.length)return;await load()}}
