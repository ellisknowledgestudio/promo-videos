// Shared helpers. JOB = the job file, TM = [[start,end],...] of each spoken caption in video seconds.
var JOB,TM,SND=[];const $=q=>document.querySelector(q),cl=p=>Math.max(0,Math.min(1,p)),io=p=>{p=cl(p);return p*p*p*(p*(p*6-15)+10)},ou=p=>1-Math.pow(1-cl(p),4),mix=(a,b,p)=>a+(b-a)*p;
// cue(3.5) = halfway through caption 3 (captions count from 0); "plus" adds seconds
const cue=(c,plus)=>{const i=Math.min(TM.length-1,Math.floor(c));return mix(TM[i][0],TM[i][1],c-i)+(plus||0)};
function caption(t){let n=TM.length-1;while(n&&TM[n][0]-.04>t)n--;const e=$('#cap div'),c=JOB.captions[n];if(e.dataset.n!=n){e.innerHTML=c.show||c.say;e.dataset.n=n;e.style.fontSize='';let s=47;while((e.scrollHeight>136||e.scrollWidth>492)&&s>30)e.style.fontSize=--s+'px'}
 e.style.transform=`scale(${n?mix(.86,1,ou((t-TM[n][0]+.04)/.22)):1})`}
