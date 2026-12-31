// Renders the README animations into assets/readme. Needs chromium, ffmpeg and node 22+.
// Usage: node tools/readme/render.mjs [philosophy sports business]
import {spawn,execFileSync} from "node:child_process";
import {mkdtempSync,writeFileSync,rmSync,mkdirSync} from "node:fs";
import {tmpdir} from "node:os";import {join,dirname} from "node:path";import {fileURLToPath} from "node:url";
const here=dirname(fileURLToPath(import.meta.url)),out=join(here,"../../assets/readme"),FPS=20,WORKERS=6;
const JOBS={philosophy:{page:"demo.html",w:1280,h:720,gif:960,mp4:true},sports:{page:"clip.html?d=sports",w:720,h:720,gif:560},business:{page:"clip.html?d=business",w:720,h:720,gif:560}};
mkdirSync(out,{recursive:true});
async function worker(job,tmp,k){
  const port=9400+k,br=spawn("chromium",["--headless=new","--hide-scrollbars",`--window-size=${job.w},${job.h}`,`--remote-debugging-port=${port}`,`--user-data-dir=${tmp}/p${k}`,"file://"+join(here,job.page)],{stdio:"ignore"});
  let tgt;for(let i=0;i<80&&!tgt;i++){await new Promise(r=>setTimeout(r,250));try{tgt=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type=="page")}catch{}}
  const ws=new WebSocket(tgt.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const w={};
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(w[m.id]){w[m.id](m.result);delete w[m.id]}};
  const c=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))});
  await c("Emulation.setDeviceMetricsOverride",{width:job.w,height:job.h,deviceScaleFactor:1,mobile:false});
  let dur;while(!(dur>0)){await new Promise(r=>setTimeout(r,100));dur=(await c("Runtime.evaluate",{expression:"document.readyState=='complete'&&typeof seek=='function'?DUR:0"})).result.value}
  const n=Math.round(dur*FPS);
  for(let i=k;i<n;i+=WORKERS){await c("Runtime.evaluate",{expression:`seek(${i/FPS})`});const s=await c("Page.captureScreenshot",{format:"png",optimizeForSpeed:true});writeFileSync(join(tmp,String(i).padStart(5,"0")+".png"),Buffer.from(s.data,"base64"))}
  ws.close();br.kill();return n;
}
for(const name of process.argv.length>2?process.argv.slice(2):Object.keys(JOBS)){
  const job=JOBS[name],tmp=mkdtempSync(join(tmpdir(),"agora-"));
  const [n]=await Promise.all([...Array(WORKERS).keys()].map(k=>worker(job,tmp,k)));
  const inp=["-y","-loglevel","error","-framerate",String(FPS),"-i",join(tmp,"%05d.png")];
  if(job.mp4)execFileSync("ffmpeg",[...inp,"-c:v","libx264","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",join(out,name+".mp4")]);
  execFileSync("ffmpeg",[...inp,"-vf",`fps=10,scale=${job.gif}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle`,"-loop","0",join(out,name+".gif")]);
  await new Promise(r=>setTimeout(r,500));rmSync(tmp,{recursive:true,force:true,maxRetries:5});console.log(name,n,"frames");
}
