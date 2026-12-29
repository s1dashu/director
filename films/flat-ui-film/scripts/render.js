// render.js — paint a film's frames in headless Chromium.
//   node render.js <project> still <out-%.jpg> <t> …          look at moments (% is the number)
//   node render.js <project> film  <out.mp4> [workers]        2560×1440, 60 fps, no sound
// <project>/film.js sets FILM; <project>/clips/<name>/00001.jpg … are the frames (clip.sh makes them), clips/<name>.json is {"win":[w,h],"track":[[x,y,pressed] per frame]}.
// Needs ffmpeg and playwright-core (npm i playwright-core, in the project). CHROME=<path> picks the browser; SC is page scale (1.3333).
const fs=require('fs'),path=require('path'),cp=require('child_process');
const[proj,mode,o,...rest]=process.argv.slice(2);if(!o||!['still','film'].includes(mode)){console.error('render.js <project> still|film <out> …');process.exit(2)}
const C=path.resolve(proj),{chromium}=require(require.resolve('playwright-core',{paths:[C,process.cwd(),__dirname]})),SC=+(process.env.SC||4/3),CLIPS={};
if(fs.existsSync(C+'/clips'))for(const n of fs.readdirSync(C+'/clips')){const d=C+'/clips/'+n;if(!fs.statSync(d).isDirectory())continue;const F=fs.readdirSync(d).map(x=>parseInt(x)).filter(x=>x>=0).sort((a,b)=>a-b),j=JSON.parse(fs.readFileSync(d+'.json'));CLIPS[n]={win:j.win,track:j.track,first:F[0],last:F[F.length-1]}}
const src=f=>`<script src="file://${f}"></script>`,page=C+`/.page-${process.pid}.html`;
fs.writeFileSync(page,`<meta charset=utf-8><body style="margin:0"><canvas id=c width=${Math.round(1920*SC)} height=${Math.round(1080*SC)}></canvas><script>let FILM;const ROOT='file://${C}/',SC=${SC},CLIPS=${JSON.stringify(CLIPS)};</script>${src(__dirname+'/lib.js')}${src(__dirname+'/stage.js')}${src(C+'/film.js')}`);process.on('exit',()=>fs.rmSync(page,{force:true}));
let bad=false;const open=async()=>{const b=await chromium.launch({...(process.env.CHROME?{executablePath:process.env.CHROME}:{}),args:['--allow-file-access-from-files','--disable-web-security']}),p=await b.newPage();p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>{bad=true;console.error('PAGE',e.message)});await p.goto('file://'+page);return[b,p]};
const shot=(p,t,q)=>p.evaluate(async([t,q])=>{await paint(t);return cv.toDataURL('image/jpeg',q).slice(23)},[t,q]).then(s=>Buffer.from(s,'base64'));
// JPEGs are BT.601 full range; the film is BT.709: say so on the way in, or every colour drifts
const VF='scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv';
(async()=>{if(mode=='still'){const T=rest.map(Number),N=Math.min(4,T.length);await Promise.all([...Array(N)].map(async(_,w)=>{const[b,p]=await open();for(let i=w;i<T.length;i+=N)fs.writeFileSync(o.replace('%',String(i).padStart(3,'0')),await shot(p,T[i],.9));await b.close()}))}
 else{const N=+(rest[0]||4),FPS=60;const[b0,p0]=await open(),D=Math.round(await p0.evaluate(()=>FILM.dur)*FPS);await b0.close();const dir=fs.mkdtempSync(C+'/.seg-');
  try{await Promise.all([...Array(N)].map(async(_,w)=>{const a=Math.floor(D*w/N),z=Math.floor(D*(w+1)/N),[b,p]=await open(),ff=cp.spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',''+FPS,'-c:v','mjpeg','-i','-','-vf',VF,'-c:v','libx264','-preset','medium','-crf','14','-threads','3','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',`${dir}/${w}.mp4`],{stdio:['pipe','inherit','inherit']});
    for(let i=a;i<z;i++)if(!ff.stdin.write(await shot(p,i/FPS,.95)))await new Promise(k=>ff.stdin.once('drain',k));ff.stdin.end();await new Promise((k,no)=>ff.on('close',c=>c?no(Error('ffmpeg '+c)):k()));await b.close();console.log(`part ${w}: ${z-a} frames`)}));
   fs.writeFileSync(dir+'/l.txt',[...Array(N)].map((_,w)=>`file ${w}.mp4`).join('\n'));cp.execFileSync('ffmpeg',['-v','error','-y','-f','concat','-i',dir+'/l.txt','-c','copy',o]);console.log('film',o,D,'frames')}finally{fs.rmSync(dir,{recursive:true,force:true})}}
 if(bad)process.exitCode=1})().catch(e=>{console.error(e);process.exit(1)});
