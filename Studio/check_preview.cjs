// Isolated offscreen test of the original, local identity card only.
const {app,BrowserWindow,session}=require("electron");
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const base=path.resolve(__dirname,".."),out=path.join(base,"Evidence");
const area=path.join(process.env.PW_QA,"suncloud","view-"+Date.now());
const name=JSON.parse(fs.readFileSync(path.join(base,"Identity.json"),"utf8")).displayName;
const log={scope:"Local identity card only",name,views:[],external:0};
fs.mkdirSync(area,{recursive:true});fs.mkdirSync(out,{recursive:true});
app.setPath("userData",area);
app.commandLine.appendSwitch("force-device-scale-factor","1");
app.commandLine.appendSwitch("disable-background-networking");
const delay=n=>new Promise(resolve=>setTimeout(resolve,n));
let win;
async function trial(){
 const part=session.fromPartition("private-brand-"+Date.now(),{cache:false});
 part.setPermissionRequestHandler((_w,_p,next)=>next(false));
 part.setPermissionCheckHandler(()=>false);
 part.webRequest.onBeforeRequest((r,finish)=>{
    const block=!/^(file|data|about):/.test(r.url);
    if(block)log.external++;
    finish({cancel:block});
 });
 win=new BrowserWindow({show:false,skipTaskbar:true,frame:false,width:1160,height:760,
    webPreferences:{session:part,offscreen:true,contextIsolation:true,sandbox:true,
        nodeIntegration:false,webSecurity:true,spellcheck:false,devTools:false,backgroundThrottling:false}});
 const web=win.webContents;
 web.setWindowOpenHandler(()=>({action:"deny"}));
 await win.loadFile(path.join(base,"Preview.html"));
 assert.ok(!win.isVisible());
 for(const [w,h] of [[1160,760],[390,844],[320,750]]){
   win.setContentSize(w,h);await delay(175);
   const summary=await web.executeJavaScript("document.fonts.ready.then(()=>({width:innerWidth,height:innerHeight,title:document.querySelector('h1').textContent,credit:document.querySelector('.credit').textContent,overflow:document.documentElement.scrollWidth>innerWidth||document.documentElement.scrollHeight>innerHeight||[...document.querySelectorAll('b,h1')].some(n=>n.scrollWidth>n.clientWidth+1),scripts:document.scripts.length,labels:[...document.querySelectorAll('b')].map(n=>n.textContent)}))");
   log.views.push(summary);assert.equal(summary.width,w);assert.equal(summary.title,name);
   const icons=await web.executeJavaScript("Promise.all([...document.images].map(async im=>{await im.decode();return [im.naturalWidth,im.naturalHeight,im.getBoundingClientRect().width,im.getBoundingClientRect().height,im.src]}))");
   const files=["CloudzSoftworksIcon.png","Powehi.png"];
   assert.equal(icons.length,2);
   for(const [idx,[iw,ih,rw,rh,src]] of icons.entries()){
      const png=fs.readFileSync(path.join(__dirname,files[idx]));
      assert.equal(iw,idx?128:512);assert.equal(ih,iw);assert.ok(Math.abs(rw-rh)<0.1&&rw>=22);
      assert.equal(src,"data:image/png;base64,"+png.toString("base64"));
   }
   assert.equal(await web.executeJavaScript("document.querySelector('link[rel=icon]').href===document.images[1].src"),true);
   summary.icon={publisher:512,product:128,widths:icons.map(i=>i[2]),exactSource:true,faviconMatch:true};
   assert.equal(summary.credit,"Modified by Cloudz Softworks");assert.equal(summary.scripts,0);assert.equal(summary.overflow,false);
   assert.deepEqual(summary.labels,[name+" Settings","Welcome to "+name,name+" DevTools"]);
   if(w!==320){
      const img=await new Promise((ok,bad)=>{
        const onpaint=(_a,_b,im)=>{if(im.getSize().width===w){clearTimeout(stop);web.off("paint",onpaint);ok(im);}};
        const stop=setTimeout(()=>bad(Error("render timeout")),3000);
        web.on("paint",onpaint);web.invalidate();
      });
      fs.writeFileSync(path.join(out,w===1160?"Identity.png":"Identity-narrow.png"),img.toPNG());
   }
 }
 assert.equal(log.external,0);
}
function end(code){
 fs.writeFileSync(path.join(out,"preview-checks.json"),JSON.stringify(log,null,2));
 console.log(JSON.stringify({states:log.views.length,offsite:log.external,exitCode:code}));
 if(win&&!win.isDestroyed())win.destroy();
 app.exit(code);
}
const stop=setTimeout(()=>end(1),16000);
app.whenReady().then(trial).then(()=>{clearTimeout(stop);end(0);}).catch(e=>{console.error(e.message);clearTimeout(stop);end(1);});
