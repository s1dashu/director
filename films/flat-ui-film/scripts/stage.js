// stage.js — the app on the page. It is always one whole window with its own edges; nothing else ever frames it.
// push: the whole window comes towards the viewer and runs off the picture.   lens: the whole window stays, and the part to look at lifts off it, enlarged.
// Layouts say where the words are: L, R left or right of the window, T above it, B below it.
const LAY={
 L:{fit:(w,h)=>[630,(H-h*1240/w)/2,1240/w],keep:[650,24,1896,1056]},
 R:{fit:(w,h)=>[50,(H-h*1240/w)/2,1240/w],keep:[24,24,1290,1056]},
 T:{fit:(w,h)=>[(W-w*800/h)/2,232,800/h],keep:[24,240,1896,1056]},
 B:{fit:(w,h)=>[(W-w*800/h)/2,48,800/h],keep:[24,24,1896,866]}};
const DOTS=['#ff5f57','#febc2e','#28c840'];
// P = [x, y, scale]: the window's top left on the page, and page pixels to a window point
function app(n,f,P,o){const[x,y,s]=P,[ww,wh]=CLIPS[n].win,w=ww*s,h=wh*s,r=(o.radius??15)*s;
 g(()=>{shadow(80,28,o.dark?.6:.26);rr(x,y,w,h,r);ctx.fillStyle=o.dark?'#1c1c1e':'#fff';ctx.fill()});
 g(()=>{rr(x,y,w,h,r);ctx.clip();const im=clip(n,f);if(im)ctx.drawImage(im,x,y,w,h);if(o.lights)DOTS.forEach((c,i)=>{ctx.beginPath();ctx.arc(x+(o.lights[0]+i*20)*s,y+o.lights[1]*s,6*s,0,7);ctx.fillStyle=c;ctx.fill()})});
 g(()=>{rr(x,y,w,h,r);ctx.strokeStyle=o.dark?'rgba(255,255,255,.2)':'rgba(0,0,0,.14)';ctx.lineWidth=1.3;ctx.stroke()})}
function hand(n,f,P){const p=track(n,f);if(p)pointer(P[0]+p[0]*P[2],P[1]+p[1]*P[2],p[2]||0,1.1+P[2]*.42)}
function lens(n,f,P,K,t,keep,ptr){const o=sg(t,K[0][0],K[0][0]+.42);if(o<=0){if(ptr)hand(n,f,P);return}
 let q=K[0].slice(1);for(let i=1;i<K.length;i++){const k=io(sg(t,K[i][0],K[i][0]+.5));q=q.map((v,j)=>lerp(v,K[i][j+1],k))}
 const[x,y,s]=P,[ww,wh]=CLIPS[n].win,[a,b,c,d,M]=q,m=lerp(1,M,back(o)),w=c*s*m,h=d*s*m,e=out(o);
 let X=x+(a+c/2)*s-w/2,Y=y+(b+d/2)*s-h/2;X=lerp(X,cl(X,keep[0],keep[2]-w),e);Y=lerp(Y,cl(Y,keep[1],keep[3]-h),e);
 g(()=>{rr(x,y,ww*s,wh*s,15*s);ctx.clip();ctx.fillStyle=`rgba(28,26,34,${.2*e})`;ctx.fillRect(x,y,ww*s,wh*s)});
 const Q=[X-a*s*m,Y-b*s*m,s*m],r=24;g(()=>{shadow(80,30,.42*e);rr(X,Y,w,h,r);ctx.fillStyle='#fff';ctx.fill()});
 g(()=>{rr(X,Y,w,h,r);ctx.clip();const im=clip(n,f);if(im)ctx.drawImage(im,Q[0],Q[1],ww*Q[2],wh*Q[2]);if(ptr)hand(n,f,Q)});
 g(()=>{rr(X-2,Y-2,w+4,h+4,r+2);ctx.strokeStyle='#fff';ctx.lineWidth=4;ctx.stroke();rr(X-4,Y-4,w+8,h+8,r+4);ctx.strokeStyle='rgba(0,0,0,.12)';ctx.lineWidth=1;ctx.stroke()});
 const p=ptr&&track(n,f);if(p&&(p[0]<a||p[0]>a+c||p[1]<b||p[1]>b+d)){const u=x+p[0]*s,v=y+p[1]*s;if(u<X||u>X+w||v<Y||v>Y+h)hand(n,f,P)}}
/* scene(t, clip, frame, layout, o)
   o.push  {from, to, scale, at:[window x, y], on:[page x, y]} — between those seconds the window grows to `scale`, that point of it landing on that point of the page
   o.lens  [[t, x, y, w, h, times larger] …] — window points; the first opens it, the next ones move it
   o.lights [x, y] — draw a Mac window's three buttons there, when the recording leaves them out;  o.dark, o.radius, o.pointer:false */
function scene(t,n,f,lay,o={}){const L=LAY[lay];let P=L.fit(...CLIPS[n].win);const e=out(sg(t,0,.4)),z=lerp(.965,1,e),ptr=o.pointer!==false;
 if(o.push){const{from,to,scale,at,on}=o.push,k=io(sg(t,from,to)),q=[on[0]-at[0]*scale,on[1]-at[1]*scale,scale],d=1+.012*Math.max(0,t-to);P=P.map((v,i)=>lerp(v,q[i],k));P=[on[0]+(P[0]-on[0])*d,on[1]+(P[1]-on[1])*d,P[2]*d]}
 g(()=>{ctx.translate(W/2,H/2+(1-e)*46);ctx.scale(z,z);ctx.translate(-W/2,-H/2);app(n,f,P,o);if(o.lens)lens(n,f,P,o.lens,t,o.keep||L.keep,ptr);else if(ptr)hand(n,f,P)})}
// The words, one after another up out of the line. L and R take an array of lines; T and B one line.
function say(lines,t,lay,o={}){lines=[].concat(lines);const s=o.size||(lay=='L'||lay=='R'?92:100),sty={w:680,ls:-.035},side=lay=='L'||lay=='R',y0=side?H/2-(lines.length-1)*s*.54+s*.34:lay=='T'?158:990;let n=0;
 lines.forEach((l,i)=>{let u=side?(lay=='L'?86:1392):W/2-wide(l,s,sty)/2;const y=y0+i*s*1.08;l.split(' ').forEach(wd=>{const d=(o.at||0)+.06+n++*.085,k=out(sg(t,d,d+.38));if(k>0)g(()=>{ctx.beginPath();ctx.rect(0,y-s*1.02,W,s*1.34);ctx.clip();ctx.globalAlpha=cl(k*1.6);text(wd,u,y+(1-k)*s*.95,s,{...sty,c:o.c||INK})});u+=wide(wd+' ',s,sty)})})}
