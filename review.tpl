<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sheet review · PHerc0009B</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0b1820;color:#eef6f5;font:15px/1.48 system-ui,sans-serif}main{max-width:1130px;margin:auto;padding:24px}header,nav,section,.tools{display:flex;gap:12px;align-items:center;flex-wrap:wrap}header{justify-content:space-between;border-bottom:1px solid #34515b;padding-bottom:14px}strong,.key{font-size:12px;letter-spacing:1.7px;text-transform:uppercase;color:#75ddc9}h1{font-size:clamp(23px,3.5vw,36px);margin:16px 0 2px;font-weight:600}p,small,footer{color:#b7cbd3;margin:5px 0 14px}button,select,input{font:inherit;color:inherit;background:#192f3b;border:1px solid #405967;border-radius:7px;padding:9px 13px}button,select{cursor:pointer}button:hover,button.active{color:#09191e;background:#78e4ce}button:disabled{opacity:.5;cursor:default}nav{margin:16px 0}nav span{margin-left:auto}section{display:grid;grid-template-columns:1fr 1fr;gap:14px}article{min-width:0;background:#122632;padding:13px;border-radius:10px}h2{margin:0 0 10px;font-size:17px}svg{width:100%;display:block;background:#091318}article img{width:100%;height:132px;object-fit:contain;background:#091318;display:block;margin-top:10px}.key{letter-spacing:.4px;margin:8px 0;display:block}#answer{padding:16px 0;border-bottom:1px solid #34515b}#status{color:#ffdf83;min-height:22px;margin-top:8px}footer{font-size:12px;margin:20px 0}a{color:inherit}.tools{gap:7px}#note{width:100%;margin:10px 0;font-size:14px}progress{accent-color:#6fdec8;width:130px}label{display:flex;gap:5px;align-items:center}
@media(max-width:620px){main{padding:13px}section{gap:7px}article{padding:6px}article img{height:95px}button,select{padding:8px;font-size:14px}nav span{margin-left:0;font-size:13px}h2{font-size:14px}header{gap:4px}.key{font-size:10px}}
</style><main>
<header><strong>Papyrus Guard &nbsp; / &nbsp; Lucas Lavor</strong><div class="tools"><progress id="progress" max="33" value="0"></progress><span id="count"></span><button id="export">Save CSV</button></div></header>
<h1>Which trace follows the same sheet?</h1>
<p>PHerc0009B · Natural gaps · Compare both overlays on the same CT slice. Check neighboring slices before choosing. Sheet identity is unknown.</p>
<nav><button id="prev">‹</button><select id="gap" aria-label="Gap"></select><button id="next">›</button><select id="slice" aria-label="Slice"></select><label><input type="checkbox" checked id="trace"> Trace</label><span id="info"></span></nav>
<section><article><h2 id="a">A</h2><div id="left"></div></article><article><h2 id="b">B</h2><div id="right"></div></article></section>
<div id="answer"><span class="key">Independent judgment</span><div class="tools" id="buttons"></div>
<input id="note" placeholder="Optional observation, such as a possible layer jump" maxlength="300" aria-label="Observation">
<div class="tools"><button id="reveal">Reveal after voting</button><button id="go">Next unreviewed →</button></div><div id="status" role="status"></div></div>
<footer>Yellow · surface intersection including rim. Teal · missing footprint on a maximum projection over nine normal offsets. Some XY views are narrow because adjacent source blocks were unavailable. A trace can fall outside the view. Choose “Unclear” when context is insufficient. Assignment is randomized per session and locked per case after reveal. Save before closing. Responses stay on this device. No recorded response constitutes proof of correct sheet identity.<br><br>Scan 20250521125136 · <a href="https://scrollprize.org/data">Vesuvius Challenge</a> · Adapted CT views by Lucas Lavor · <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a></footer>
</main><script>
const data=CARDS, $=id=>document.getElementById(id), names=['Stock','Guard v2'],labels=['A','B','Similar','Neither','Unclear'];
let i=0,j=0;const ticks=crypto.getRandomValues(new Uint8Array(data.length));
const rows=data.map((d,k)=>({flip:ticks[k]%2,choice:'',note:'',revealed:false,z:''}));
function view(d,n){
const [z,src,la,lb,w,h]=d.slices[j], paths=$( 'trace').checked?[la,lb][n]:[];
const W=2*w+1,H=2*h+1;
return '<svg viewBox="0 0 '+W+' '+H+'"><image href="'+src+'" width="'+W+'" height="'+H+'"/><g stroke="#ffda64" stroke-width="'+(W/245)+'" transform="translate('+(w-110)+' '+(h-62)+')">'+paths.map(p=>'<line x1="'+p[0]+'" y1="'+p[1]+'" x2="'+p[2]+'" y2="'+p[3]+'"/>').join('')+'</g></svg><img alt="Surface projection" src="'+d.views[n]+'">'
}
function render(){
const d=data[i],r=rows[i],n=rows.filter(a=>a.choice).length,s=d.slices[j];
$('gap').value=i;$('slice').innerHTML=d.slices.map((a,b)=>'<option value="'+b+'">Z '+a[0]+'</option>').join('');$('slice').value=j;
$('info').textContent='XY '+d.xy.join(', ')+' · '+(2*s[4]+1)+' × '+(2*s[5]+1)+' voxels';
$('count').textContent=n+' / '+data.length;$('progress').value=n;
$('a').textContent=r.revealed?'A · '+names[r.flip]:'A';$('b').textContent=r.revealed?'B · '+names[1-r.flip]:'B';
$('left').innerHTML=view(d,r.flip);$('right').innerHTML=view(d,1-r.flip);
$('note').value=r.note;$('note').disabled=r.revealed;
$('buttons').replaceChildren(...labels.map(v=>{let b=document.createElement('button');b.textContent=v;b.disabled=r.revealed;b.className=v==r.choice?'active':'';b.onclick=()=>{r.choice=v;r.z=s[0];render()};return b}));
$('reveal').disabled=!r.choice||r.revealed;$('export').disabled=!n;$('go').disabled=n===data.length;
$('status').textContent=r.revealed?'Vote locked.':r.choice?'Recorded for this session. Save the CSV before closing.':'';
}
$('note').oninput=e=>{rows[i].note=e.target.value};
function move(k){i=(k+data.length)%data.length;j=0;render()}
$('gap').innerHTML=data.map((a,b)=>'<option value="'+b+'">Gap '+a.id+' · '+a.nodes+' nodes</option>').join('');
$('gap').onchange=e=>move(+e.target.value);$('slice').onchange=e=>{j=+e.target.value;render()};$('trace').onchange=render;$('prev').onclick=()=>move(i-1);$('next').onclick=()=>move(i+1);
$('reveal').onclick=()=>{rows[i].revealed=true;render()};
$('go').onclick=()=>{for(let k=1;k<=data.length;k++)if(!rows[(i+k)%data.length].choice){move(i+k);break}};
$('export').onclick=()=>{
let lines=['gap,z,A,B,choice,method,revealed,note'];
rows.forEach((r,k)=>{if(!r.choice)return;let v=r.choice,m=v==='A'?names[r.flip]:v==='B'?names[1-r.flip]:v;
let note=r.note.replace(/^\s*[=+@-]/,"'$&").replaceAll('"','""');
lines.push([data[k].id,r.z,names[r.flip],names[1-r.flip],v,m,r.revealed,'"'+note+'"'].join(','))});
const a=document.createElement('a');a.download='PHerc0009B-review.csv';a.href=URL.createObjectURL(new Blob([lines.join('\r\n')],{type:'text/csv'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)};
render();
</script></html>
