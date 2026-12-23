const groups=[['模型与框架',13,19],['规划与知识',19,25],['工程与评测',25,31],['项目原理',0,13]];
let group=0,boardKey='',prior=-1;
const watchSet=['命中数|路由决定|更新后路径|撤权结果','候选动作|预算|已执行动作|调用次数','向量排名|A 的融合分|融合排名|前两名','重排前|D 的分数|重排后|D 在前三','A 的距离|精确前二|交集|索引召回率','模型提议|字段有效|范围有效|授权任务','引用编号|线程键|当前话题|跨商户结果','尝试上限|退避秒数|总秒数|符合时限','各次用量|总用量|峰值调用|峰值占比','样本数|分位排名|毫秒|最大毫秒','相关数|命中数|命中与召回|精确率','标注数量|自动回复下标|答对数量|正确率','重复事件|回复率|独立解决率|全部占比','目的地|选中动作|候选方案|允许执行？','缩放后分数|注意力权重|加权项|输出','当前温度|调整后概率|候选数量|截断后概率','键值头数|字节 / 词元|单序列 MiB|八序列 GiB','模型原文|解析标签|合法标签|授权通过','模板结果|模拟返回|解析结果|整链结果','预算的依赖|第一批|第二批|全部完成','分支耗时|串行耗时|并行耗时|节约秒数','原始约束|摘要声称|遗漏条件|处理决定','总词元|权限范围|本轮工具|本轮词元','原文|子段数|命中父段|补全内容','乙向量|点积|余弦|甲排前面','协程定义|并发调度|返回内容|返回数量','事件数|待补事件|首条数据帧|空行结尾','当前动作|已确认动作|通过校验|下一步','单次成功|全失败|至少一次|全部成功','秩|原参数量|新增参数|相对比例','收到的任务|初始次数|已处理键|实际运行'];
function showGroup(){
 group=groups.findIndex(g=>ch>=g[1]&&ch<g[2]);$('groups').innerHTML=groups.map(([name,l,r],i)=>'<button data-g="'+i+'" class="'+(group===i?'chosen':'')+'">'+name+' · '+(r-l)+'</button>').join('')
}
function filterList(){let [,lo,hi]=groups[group];[...$('list').children].forEach((b,i)=>b.hidden=i<lo||i>=hi)}
$('groups').onclick=e=>{let g=e.target.dataset.g;if(g!==undefined)go(groups[+g][1],exam?4:0,!a.paused)}
function chapterLinks(){
 let [j,m]=refs[ch],links=[jobs[j],posts[m]];
 const active=$('list').querySelector('.on');if(active&&active.offsetTop>$('list').clientHeight)$('list').scrollTop=active.offsetTop-$('list').offsetTop-90;
 $('reading').innerHTML='<b>拓展阅读</b>'+links.map(([title,url],i)=>'<a href="'+url+'" target="_blank" rel="noopener">'+(i?'牛客 · ':'BOSS · ')+title+' ↗</a>').join('')+'<button id="download">下载 Python 示例 ↓</button>';
 $('download').onclick=()=>{let l=document.createElement('a');l.href=URL.createObjectURL(new Blob(['# '+D[ch].walk.name+'\n'+D[ch].walk.code.join('\n')+'\n'],{type:'text/plain;charset=utf-8'}));l.download='A'+String(ch+1).padStart(2,'0')+'.py';l.click();setTimeout(()=>URL.revokeObjectURL(l.href),2000)}
}
function highlight(s){
 let re=/("[^"]*"|'[^']*'|\b(?:print|sum|len|set|range|sorted|round|enumerate|zip|dict|max|str|int|type|list)\b|\b(?:async|await|from|import|def|for|in|if|else|and|not|return|True|None|False|continue|break)\b|\b\d+(?:\.\d+)?)|([^"'\w\d]+|\w+|.)/g;
 return [...s.matchAll(re)].map(m=>m[1]?'<span class="'+(/^["']/.test(m[0])?'str':/^\d/.test(m[0])?'num':/^(print|sum|len|set|range|sorted|round|enumerate|zip|dict|max|str|int|type|list)$/.test(m[0])?'fn':'kw')+'">'+esc(m[0])+'</span>':esc(m[0])).join('')
}
function applyPanel(w,f,key){
 const size=w.code.length
 if(boardKey!==key){
 $('walk').innerHTML='<div id="ide"><div class="cap"><i></i><i></i><i></i>　'+esc(w.name)+'</div>'+w.code.map((v,i)=>'<div class="line"><em>'+String(i+1).padStart(2,'0')+'</em>'+highlight(v)+'</div>').join('')+'</div><div id="values"><div class="tracehead">接入要点 <small>接口片段 · 非独立程序</small></div>'+w.labels.map((v,i)=>'<div class="val"><small>0'+(i+1)+'</small><strong>'+esc(v)+'</strong></div>').join('')+'</div>'
 }
 const cuts=w.cuts||[0,Math.ceil(size*.25),Math.ceil(size*.5),Math.ceil(size*.75),size]
 $('ide').querySelectorAll('.line').forEach((b,i)=>b.className='line '+(i>=cuts[f]&&i<cuts[f+1]?'lit':i>=cuts[f+1]?'future':''))
 $('values').querySelectorAll('.val').forEach((b,i)=>b.className='val '+(i===f?'active':i>f?'later':'past'))
 $('sequence').innerHTML=w.labels.map((v,i)=>'<button data-pos="'+i+'" class="'+(i===f?'here':'')+'">'+(i+1)+' · '+v+'</button>').join('')
}
function stage(){
 const d=D[ch],w=d.walk,code=k===2,oral=k>=4&&!hidden,step=w.steps[focus],key=ch+'-'+k+'-'+hidden;
 $('screen').className=code?'coding':oral?'oral':'anim';
 $('zoom').hidden=code||oral||hidden;
 $('ribbon').textContent='';$('lab').innerHTML='';
 $('sequence').innerHTML=hidden||oral?'':(code?watchSet[ch].split('|'):d.nodes).map((v,i)=>'<button data-pos="'+i+'" class="'+(i===focus?'here':'')+'">'+(i+1)+' · '+v+'</button>').join('');
 if(k===3){$('screen').className='coding';$('zoom').hidden=true;applyPanel(recipes[ch],focus,key);boardKey=key;return true}
 if(code){
  if(boardKey!==key){
   $('walk').innerHTML='<div id="ide"><div class="cap"><i></i><i></i><i></i>　A'+String(ch+1).padStart(2,'0')+'.py　 /　Python 3　 ·　教学示例</div>'+w.code.map((v,i)=>'<div class="line"><em>'+String(i+1).padStart(2,'0')+'</em>'+highlight(v)+'</div>').join('')+'</div><div id="values"><div class="tracehead">执行快照 <small>真实运行 · 示例输入</small></div>'+w.steps.map((s,i)=>'<div class="val"><small>'+watchSet[ch].split('|')[i]+'</small><strong>'+esc(s.value)+'</strong></div>').join('')+'</div>'
  }
  Array.from($('ide').querySelectorAll('.line')).forEach((b,i)=>{b.className='line '+(i>=step.start&&i<=step.end?'lit':i>step.end?'future':'')});
  Array.from($('values').querySelectorAll('.val')).forEach((b,i)=>{b.className='val '+(i===focus?'active':i>focus?'waiting':'past')});
  $('cue').textContent=w.name+'　·　'+(focus+1)+' / 4';boardKey=key;return true
 }
 if(oral){
  const points=cur().body.match(/[^。！？；]+[。！？；]?/g)||[cur().body];
  if(boardKey!==key){$('reply').innerHTML='<div class="oralhead"><span>'+S[k]+'</span>'+esc(cur().cue)+'？</div><div id="points">'+points.map((v,i)=>'<div class="point"><b>0'+(i+1)+'</b><div>'+esc(v)+'</div></div>').join('')+'</div>'}
  $('ribbon').textContent='回答线索　'+tips[ch];boardKey=key;return true
 }
 boardKey=key;return false
}
function tickScene(){
 if(hidden)return;
 let t=a.currentTime/safeDur(),s=cur(),d=D[ch],lead=1-s.body.length/s.speech.length;
 if(k>=4){
  let n=0,idx=0;const ps=[...document.querySelectorAll('.point')];ps.forEach((p,i)=>{if((t-lead)/(1-lead)>=n/s.body.length)idx=i;n+=p.lastElementChild.textContent.length});
  ps.forEach((p,i)=>p.className='point '+(i===idx?'current':i>idx?'coming':''));
  $('cue').textContent='参考答法 · '+(idx+1)+' / '+ps.length;$('body').textContent=ps[idx]?.lastElementChild.textContent||'';return
 }
 if(k===2||k===3)return;
 let g=$('diagram').querySelector('svg');if(!g)return;
 if(k===0){
 let parts=[...g.children].filter(x=>x.tagName.toLowerCase()!=='defs');
 parts.forEach((el,i)=>{el.style.transition='opacity .4s,transform .4s';let reveal=a.currentTime===0||t>=.70*i/parts.length;el.style.opacity=reveal?1:.09;el.style.transform=reveal?'':'translateY(6px)'})
 }
 const nodes=[...g.querySelectorAll('rect,circle')].filter(x=>x.tagName==='rect'||x.getAttribute('r')>=6);
 if(nodes.length){
 let active=Math.min(nodes.length-1,Math.floor(t*nodes.length));
 nodes.forEach((el,i)=>{el.classList.toggle('reading',active===i);if(k!==0)el.style.opacity='1'})
 }
}
function safeDur(){return cur().duration||1}
$('sequence').onclick=e=>{let i=e.target.dataset.pos;if(i==null)return;a.currentTime=k===2?D[ch].walk.steps[i].at+.02:(+i*.25+.002)*safeDur();update()};
$('fs').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.querySelector('.sheet').requestFullscreen().catch(()=>{$('hint').textContent='当前浏览器不支持全屏，可以使用横屏观看。'});
function jump(n){a.currentTime=Math.max(0,Math.min(a.currentTime+n,safeDur()-.01));update()}
function cut(){if(!a.paused&&!hidden){document.documentElement.style.setProperty('--seen',100*a.currentTime/safeDur()+'%');if(k===2){let nf=Math.max(0,D[ch].walk.steps.filter(b=>b.at<=a.currentTime+.015).length-1);if(nf!==focus)update()}}requestAnimationFrame(cut)}
requestAnimationFrame(cut);
