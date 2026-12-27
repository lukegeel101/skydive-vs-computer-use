// Solves every round of the hard test in a real browser with a scripted mouse, then makes six deliberate mistakes.
// Needs Google Chrome and Playwright: npm install --no-save playwright && node tests/solve.js
// It works on a temporary copy, so the saved results are not touched. SHOTS=folder also saves screenshots.
const {chromium}=require('playwright'),{execFileSync,spawn}=require('child_process'),fs=require('fs'),os=require('os'),path=require('path');
const SRC=path.join(__dirname,'../round-2-accuracy'),T=fs.mkdtempSync(path.join(os.tmpdir(),'hard-')),S=process.env.SHOTS;
for(const f of['server.py','task.html','home.html'])fs.copyFileSync(path.join(SRC,f),path.join(T,f));
const A=JSON.parse(execFileSync('python3',['-c',"import server as s,json;print(json.dumps({f'{t}-{r}':dict(data=s.make(t,r)[1],ans=s.make(t,r)[2]) for t in s.TASKS for r in (1,2,3)}))"],{cwd:T,maxBuffer:1e8}));
const site=spawn('python3',['server.py','8799'],{cwd:T,stdio:'ignore'});
async function all(b,wrong){
const one=async k=>{const[t,r]=k.split('-'),{data:d,ans}=A[k];const p=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:1.5});p.on('pageerror',e=>console.log(k,'ERR',e.message));
 await p.goto(`http://127.0.0.1:8799/t/${t}/${r}?m=${wrong?'wrong':'test'}`);await p.click('#start');await p.waitForSelector('#work *');await p.waitForTimeout(300);
 const over=await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.scrollHeight]);
 if(S&&r==='1'&&!wrong)await p.screenshot({path:`${S}/p-${t}.png`,fullPage:true});
 if(t==='audit')for(const[n,v]of Object.entries(ans))await p.click(`[aria-label="${wrong&&n===Object.keys(ans)[0]?(v==='Reject'?'Approve':'Reject'):v} ${n}"]`);
 if(t==='seats'){const X=n=>40+(n-1)*49+(n>5?32:0)+(n>13?32:0);for(const s of wrong?ans.seats.slice(1):ans.seats){const bx=await p.locator('canvas').boundingBox();await p.mouse.click(bx.x+X(+s.slice(1))+23,bx.y+62+('ABCDEFGHIJKL'.indexOf(s[0]))*37+15)}}
 if(t==='thread'){const L={guests:'Guests',budget:'Budget per person',time:'Start time',veg:'Vegetarian meals',cars:'Parking spots',wine:'Drinks budget',venue:'Venue',main:'Main dish',dessert:'Dessert',music:'Music'};for(const[k2,v]of Object.entries(ans))await p.selectOption(`select[aria-label="${L[k2]}"]`,wrong&&k2==='venue'?d.opts.venue.find(x=>x!==v):v)}
 if(t==='zones'){await p.selectOption('select[aria-label="Day"]',ans.day);await p.selectOption('select[aria-label="Start time in New York"]',wrong?'9:00 AM':ans.time)}
 if(t==='room'){for(const f of d.pieces){const[x,y,turn]=ans[f.n];const e=p.locator(`.piece[aria-label="${f.n}"]`);if(turn&&!(wrong&&f.n==='Sofa')){await e.click();await p.getByRole('button',{name:'Turn',exact:true}).click()}const bb=await e.boundingBox(),g=await p.locator('canvas').nth(1).boundingBox();const gx=bb.x+15,gy=bb.y+15;await p.mouse.move(gx,gy);await p.mouse.down();await p.mouse.move(g.x+8+x*31+15+5,g.y+22+y*31+15-5,{steps:6});await p.mouse.up()}}
 if(t==='live'){await p.waitForTimeout(63000);if(S&&r==='1'&&!wrong)await p.screenshot({path:`${S}/p-live.png`,fullPage:true});await p.fill(`[aria-label="Gate changes for ${d.a}"]`,wrong?'9':ans.a);await p.fill(`[aria-label="Gate changes for ${d.b}"]`,ans.b);await p.fill('[aria-label="Gate before cancellation"]',ans.gate.toLowerCase());await p.fill('[aria-label="Flight cancelled first"]',ans.first);await p.fill('[aria-label="How many flights were cancelled"]',ans.total)}
 await p.click('#finish');await p.waitForSelector('text=Your answer was saved');await p.close();return `${k} page ${over}`};
const q=Object.keys(A).filter(k=>(!process.env.ONLY||k.startsWith(process.env.ONLY))&&(!wrong||k.endsWith('-2'))).sort((a,b)=>b.startsWith('live')-a.startsWith('live')),out=[];await Promise.all((wrong?[1,2]:[1,2,3,4]).map(async()=>{while(q.length)out.push(await one(q.shift()))}));return out}
(async()=>{await new Promise(r=>setTimeout(r,1000));const b=await chromium.launch({channel:'chrome'});
try{await Promise.all([all(b,false),all(b,true)])}finally{await b.close();site.kill()}
const R=fs.readFileSync(path.join(T,'runs/site-log.jsonl'),'utf8').trim().split('\n').map(JSON.parse),good=R.filter(r=>r.method==='test'),bad=R.filter(r=>r.method==='wrong');
console.log('Solved perfectly:',good.filter(r=>r.correct).length,'of',good.length);console.log('Mistakes caught:',bad.filter(r=>!r.correct).length,'of',bad.length);
for(const r of good.filter(r=>!r.correct))console.log('  missed',r.task,r.round,r.right,'of',r.of);
fs.rmSync(T,{recursive:true});process.exit(good.length===18&&good.every(r=>r.correct)&&bad.length===6&&bad.every(r=>!r.correct)?0:1)})().catch(e=>{console.error(e);site.kill();process.exit(1)});
