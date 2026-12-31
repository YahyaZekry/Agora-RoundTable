// Renders demo.html to assets/readme/debate.mp4 and debate.gif. Needs chromium, ffmpeg, node 22+.
import {spawn,execFileSync} from "node:child_process";
import {mkdtempSync,writeFileSync,rmSync,mkdirSync} from "node:fs";
import {tmpdir} from "node:os";import {join,dirname} from "node:path";import {fileURLToPath} from "node:url";
const here=dirname(fileURLToPath(import.meta.url)),out=join(here,"../../assets/readme"),tmp=mkdtempSync(join(tmpdir(),"agora-")),FPS=20,port=9377;
mkdirSync(out,{recursive:true});
const br=spawn("chromium",["--headless=new","--hide-scrollbars","--window-size=1280,720",`--remote-debugging-port=${port}`,`--user-data-dir=${tmp}/p`,"file://"+join(here,"demo.html")],{stdio:"ignore"});
let tgt;for(let i=0;i<60&&!tgt;i++){await new Promise(r=>setTimeout(r,250));try{tgt=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type=="page")}catch{}}
const ws=new WebSocket(tgt.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const w={};
ws.onmessage=e=>{const m=JSON.parse(e.data);if(w[m.id]){w[m.id](m.result);delete w[m.id]}};
const c=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))});
await c("Emulation.setDeviceMetricsOverride",{width:1280,height:720,deviceScaleFactor:1,mobile:false});
const dur=(await c("Runtime.evaluate",{expression:"document.fonts.ready.then(()=>DUR)",awaitPromise:true})).result.value,n=Math.round(dur*FPS);
for(let i=0;i<n;i++){await c("Runtime.evaluate",{expression:`seek(${i/FPS})`});const s=await c("Page.captureScreenshot",{format:"png"});writeFileSync(join(tmp,String(i).padStart(5,"0")+".png"),Buffer.from(s.data,"base64"))}
ws.close();br.kill();
const inp=["-y","-loglevel","error","-framerate",String(FPS),"-i",join(tmp,"%05d.png")];
execFileSync("ffmpeg",[...inp,"-c:v","libx264","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",join(out,"debate.mp4")]);
execFileSync("ffmpeg",[...inp,"-vf","fps=10,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle","-loop","0",join(out,"debate.gif")]);
await new Promise(r=>setTimeout(r,500));rmSync(tmp,{recursive:true,force:true,maxRetries:5});console.log(n,"frames",dur,"s");
