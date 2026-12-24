<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>PHercParis4 · Ink comparison</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#101b20;color:#f5f3e8;font:16px/1.45 system-ui}main{max-width:1050px;margin:auto;padding:clamp(16px,4vw,45px)}header,nav,.row,footer{display:flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:space-between}header{font-size:12px;letter-spacing:2px;color:#8edcca;border-bottom:1px solid #365057;padding-bottom:13px}h1{font:normal clamp(29px,5vw,49px) Georgia;margin:20px 0 10px}p,footer{color:#b9cace;font-size:14px}button,select{border-radius:6px;padding:11px 15px;background:#21343d;color:white;border:1px solid #425760;font-size:14px;cursor:pointer}button.on{background:#8edcca;color:#112729}section{position:relative;margin:14px 0;display:grid;grid-template-columns:1fr 1fr;gap:12px}canvas{display:block;width:100%;border-radius:5px}figure{margin:0;min-width:0}figcaption{font-size:13px;margin-bottom:6px;color:#8edcca}#info{background:#192b33;padding:13px;border-radius:6px;min-height:62px;font-size:14px}#meta{font:14px monospace;color:#91dacc}footer{border-top:1px solid #365057;margin-top:22px;padding-top:13px;font-size:12px}a{color:#8edcca}input{accent-color:#8edcca;width:100%}nav{margin:18px 0} @media(max-width:660px){section{grid-template-columns:1fr;gap:9px}body{font-size:14px}button,select{padding:8px 10px}figcaption{font-size:12px}}
</style>
<main><header><span>PAPYRUS GUARD &nbsp; / &nbsp; PHercParis4</span><span>LUCAS LAVOR</span></header>
<h1>Across the missing stripes</h1>
<p>Strict review · One selected detail per stripe. The right panel samples a July ink prediction at matching positions in the June grid. Neither panel is a photograph or an authenticated reading.</p>
<nav><button id=prev>← Previous</button><select id=pick aria-label="Choose stripe"></select><button id=next>Next →</button><span id=meta></span></nav>
<section><figure><figcaption>01 &nbsp; June · recorded prediction</figcaption><canvas width=400 height=240 id=left></canvas></figure><figure><figcaption>02 &nbsp; July samples on June · review only</figcaption><canvas width=400 height=240 id=right></canvas></figure></section>
<div class=row><button id=highlight>Show source mask</button><button id=toggle class=on>Transfer on</button><span>Inspect a row ↓</span></div>
<input type=range min=0 max=239 id=seek value=120 aria-label="Sample row">
<div id=info aria-live=polite></div>
<p>Teal marks the proposed area when the mask is on. Blank rows were left untouched. Coordinates refer to downsampled prediction images. The error compares neighboring pixels on both sides of the gap, on a 0–255 scale. Smaller is better. The shifted control moves the July image 125 pixels vertically.</p>
<footer><span>Vesuvius Challenge CT-derived predictions · 20260411134726 · selected high-contrast examples</span><a href="https://github.com/lucaslavor-hub/papyrus-guard/tree/main/paris4/relay">Methods and limits ↗</a></footer>
</main>
<script>
const data=@@DATA@@, el=id=>document.getElementById(id), pick=el('pick'),slider=el('seek');
let i=0,mask=false,on=true,base,strip,ready=false;
data.forEach((d,j)=>pick.add(new Option((j+1)+' / 43   ·   x '+d.x,j)));
async function load(j){
 i=(j+data.length)%data.length;pick.value=i;ready=false;
 const k=i,d=data[i],a=new Image(),b=new Image();a.src=d.im;b.src=d.strip;
 await Promise.all([a.decode(),b.decode()]);if(k!==i)return;
 base=a;strip=b;ready=true;slider.value=d.rows.reduce((a,b)=>Math.abs(b-120)<Math.abs(a-120)?b:a);
 el('meta').textContent=d.count+' rows across this stripe';render()
}
function render(){
 if(!ready)return;
 const d=data[i],y=+slider.value,j=d.rows.indexOf(y);
 for(const id of ['left','right']){
 const c=el(id).getContext('2d');c.drawImage(base,0,0);
 if(id==='right'&&on)c.drawImage(strip,189,0);
 if(mask){c.fillStyle='rgba(25,235,200,.42)';d.rows.forEach(z=>c.fillRect(189,z,22,1));}
 c.fillStyle='#8edcca';c.fillRect(0,y,12,2);c.fillRect(388,y,12,2)
 }
 const msg='June ('+(d.x+11)+', '+(d.top+y)+')';
 el('info').textContent=msg+(j<0?'  ·  No transfer on this row.':'  →  July ('+d.src[j].map(v=>v.toFixed(1)).join(', ')+')   ·   Flank error '+d.error[j].toFixed(1)+'   ·   Shifted control '+d.shift[j].toFixed(1));
}
el('next').onclick=()=>load(i+1);el('prev').onclick=()=>load(i-1);pick.onchange=()=>load(+pick.value);slider.oninput=render;
el('highlight').onclick=()=>{mask=!mask;el('highlight').classList.toggle('on',mask);render()};
el('toggle').onclick=()=>{on=!on;el('toggle').classList.toggle('on',on);el('toggle').textContent=on?'Transfer on':'Transfer off';render()};
for(const id of ['left','right'])el(id).onclick=e=>{slider.value=Math.floor(240*e.offsetY/e.target.clientHeight);render()};
load(0);
</script></html>
