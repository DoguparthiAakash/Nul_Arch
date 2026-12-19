// Behavioral model of the NUL-PHM policy (JavaScript). The RTL is rtl/nul_phm.v and rtl/nul_cluster.v.
(function(){
const root=document.getElementById('demo'); if(!root) return;
const CLS=[3,2,2,1], NAMES=['high','medium','medium','low'], N=4, WAKE=3, HB=4, JOBLEN=[14,22,9,16,12,18,10,20];
let S;
function init(){S={t:0,cores:CLS.map((c,i)=>({i,cls:c,st:'off',w:0,hb:0,job:-1,prog:0,silent:false,failed:false})),
 jobs:JOBLEN.map(l=>({len:l,st:'p'})),pc:0,log:['Power manager ready. Click a core to cut it.']};}
function healthy(){return S.cores.filter(c=>!c.failed)}
function leader(){const h=healthy();for(const k of [2,3,1]){const f=h.find(c=>c.cls===k);if(f)return f.i}return -1}
function tick(){
 S.t++;const L=leader();
 const pending=S.jobs.filter(j=>j.st!=='d').length;
 const target=new Set(); if(L>=0)target.add(L);
 S.cores.forEach(c=>{if(!c.failed&&c.job>=0)target.add(c.i)});
 const order=healthy().filter(c=>!target.has(c.i)).sort((a,b)=>b.cls-a.cls||a.i-b.i);
 for(const c of order){if(target.size>=Math.min(N,pending))break;target.add(c.i)}
 S.cores.forEach(c=>{
  if(c.failed){c.st='dead';return}
  if(c.st==='off'&&target.has(c.i)){c.st='wake';c.w=0}
  else if(c.st==='wake'){if(!target.has(c.i)){c.st='off'}else if(++c.w>=WAKE)c.st='on'}
  else if(c.st==='on'){
   if(c.silent){ if(++c.hb>=HB){c.failed=true;c.st='dead';S.log.unshift('Core '+c.i+' silent for '+HB+' ticks: marked failed, power cut.');
        if(c.job>=0){S.jobs[c.job].st='p';S.log.unshift('Job '+(c.job+1)+' returned to the pool.');c.job=-1}
        if(c.i===L){const nl=leader();S.log.unshift(nl>=0?'Leader lost. Core '+nl+' ('+NAMES[nl]+') takes over.':'No healthy core left.')}}
      return}
   if(c.job>=0){c.prog++;if(c.prog>=S.jobs[c.job].len){S.jobs[c.job].st='d';c.job=-1;c.prog=0}}
   if(c.job<0){const j=S.jobs.findIndex(j=>j.st==='p');if(j>=0){S.jobs[j].st='r';c.job=j;c.prog=0}
     else if(!target.has(c.i)){c.st='off'}}
  }});
 S.pc+=S.cores.filter(c=>c.st==='on'||c.st==='wake').length;
 render();
}
function render(){
 const L=leader();
 root.querySelectorAll('.core').forEach((el,i)=>{const c=S.cores[i];el.dataset.s=c.st;
  const lbl={off:'Asleep, no power',wake:'Powering up',on:c.silent?'Not responding':(c.job>=0?'Running job '+(c.job+1):'Idle, powered'),dead:'Failed, isolated'}[c.st];
  el.querySelector('small').textContent=NAMES[i]+' class';el.querySelector('.st').textContent=lbl;
  el.querySelector('.lead').style.display=(i===L&&c.st!=='dead')?'block':'none';
  el.querySelector('.bar i').style.width=c.job>=0?Math.round(100*c.prog/S.jobs[c.job].len)+'%':'0';
  el.setAttribute('aria-label','Core '+i+', '+NAMES[i]+' class. '+lbl+'. Press to cut this core.');});
 const done=S.jobs.filter(j=>j.st==='d').length;
 root.querySelector('.jobs').innerHTML=S.jobs.map(j=>'<i class="'+j.st+'"></i>').join('');
 root.querySelector('[data-k=done]').textContent=done+' / '+S.jobs.length;
 root.querySelector('[data-k=pc]').textContent=S.pc;root.querySelector('[data-k=base]').textContent=S.t*N;
 root.querySelector('[data-k=alive]').textContent=healthy().length+' / '+N;
 root.querySelector('.log').textContent=S.log.slice(0,3).join('\n');
}
root.querySelectorAll('.core').forEach((el,i)=>el.addEventListener('click',()=>{const c=S.cores[i];
 if(c.failed||c.silent)return; if(c.st==='off'||c.st==='wake'){c.failed=true;c.st='dead';S.log.unshift('Core '+i+' cut while asleep.')}
 else{c.silent=true;S.log.unshift('Core '+i+' cut. Waiting for its heartbeat.')} render();}));
root.querySelector('[data-a=reset]').addEventListener('click',()=>{init();render()});
const mq=matchMedia('(prefers-reduced-motion: reduce)');let timer;
function run(){clearInterval(timer);timer=setInterval(tick,mq.matches?600:260)}
root.querySelector('[data-a=pause]').addEventListener('click',e=>{if(timer){clearInterval(timer);timer=0;e.target.textContent='Resume'}else{run();e.target.textContent='Pause'}});
init();render();run();
})();
