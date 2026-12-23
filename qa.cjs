const {chromium}=require('@playwright/test'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url'),path=require('node:path');
(async()=>{const b=await chromium.launch({channel:'msedge'});try{
const p=await b.newPage({viewport:{width:1366,height:850},offline:true});let errors=[];p.on('pageerror',e=>{errors.push(e.message);if(errors.length<3)console.log(e.message)});
await p.goto(pathToFileURL(path.resolve('index.html')).href);await p.waitForSelector('#tabs button',{timeout:3000});
const shot=async(n)=>{await p.waitForTimeout(400);await p.screenshot({path:n+'.png'})}
await shot('.build/start');await p.evaluate(()=>go(14,2,false,D[14].walk.steps[2].at+.3));await shot('preview');await p.evaluate(()=>go(7,3,false,8));await shot('.build/impl');await p.evaluate(()=>go(20,5,false,10));await shot('.build/answer');
await p.click('#mode');assert(await p.locator('#reveal').isVisible());await p.click('#reveal');await p.waitForFunction(()=>a.currentTime>.25);await p.click('#next');assert(await p.locator('#reveal').isVisible());await p.click('#mode');
let report=await p.evaluate(async()=>{let ctx=new AudioContext({sampleRate:24000}),m=[],r=[];
for(let [i,c] of D.entries()){
 for(let j=0;j<7;j++){go(i,j);if(!cur().audio.startsWith('data:audio'))throw Error('missing');if(document.body.scrollWidth>innerWidth)throw Error('overflow');}
 go(i,0);for(let j=0;j<labs[i].length;j++){opt=j;draw();for(let t of document.querySelectorAll('#diagram text')){let q=t.getBBox();if(q.x<0||q.x+q.width>820||q.y<0||q.y+q.height>267)m.push([i,j,t.textContent])}}
 go(i,2);for(let j=0;j<4;j++){a.currentTime=c.walk.steps[j].at+.03;update();if(focus!==j||!document.querySelector('.line.lit'))throw Error('trace '+i+' '+j)}
}
for(let s of D.flatMap(c=>c.scenes)){const decoded=await ctx.decodeAudioData(await (await fetch(s.audio)).arrayBuffer()); if(decoded.duration<4||!decoded.getChannelData(0).some(x=>Math.abs(x)>.01))throw Error('Silent audio');r.push(decoded.duration);if(Math.abs(decoded.duration-s.duration)>.6)throw Error('duration '+s.cue)}
return [m,r.length,Math.min(...r),Math.max(...r)]});console.log(report);
await p.evaluate(()=>go(30,6,true));await p.waitForFunction(()=>a.currentTime>.1);await p.evaluate(()=>a.currentTime=a.duration-.15);await p.waitForFunction(()=>ch===0&&k===0);await p.evaluate(()=>go(0,1,true));await p.waitForFunction(()=>a.currentTime>.15);await p.evaluate(()=>a.currentTime=a.duration-.15);await p.waitForFunction(()=>k===2&&a.currentTime>.1);await p.evaluate(()=>{a.pause();a.currentTime=D[ch].walk.steps[3].at+.05;update()});await shot('.build/lang');
await p.setViewportSize({width:390,height:844});await p.evaluate(()=>go(25,2,false,9));await shot('.build/phone');
console.log(await p.evaluate(()=>{let bad=[];for(let i=0;i<D.length;i++)for(let j=0;j<7;j++){go(i,j);if(document.documentElement.scrollWidth>innerWidth)bad.push([i,j])}return bad}));assert.equal(errors.length,0);console.log('OK')
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})

