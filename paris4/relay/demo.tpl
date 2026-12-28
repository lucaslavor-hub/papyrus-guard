<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Paris 4 · Papyrus Guard</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:4%;max-width:1080px;background:#f7f5ee;color:#18323a;font:16px/1.5 system-ui}
header{display:flex;justify-content:space-between;border-bottom:1px solid #9db4af;padding-bottom:12px}b,small{color:#016b61}
h1{font:clamp(30px,5vw,55px)/1.12 Georgia;margin:36px 0 14px}h2{font:30px Georgia;margin-top:36px}
button,select{font:inherit;color:inherit;border:1px solid #75948e;background:white;padding:8px;border-radius:5px;margin:3px;cursor:pointer}
button:hover{background:#d1e8df}section{display:grid;grid-template-columns:1fr 1fr;gap:12px}
figure{margin:0;min-width:0}figure img{display:block;width:100%;image-rendering:pixelated}figcaption{padding:6px 0;font-size:14px}
article{background:#e0ede8;padding:16px;margin:20px 0}summary{cursor:pointer;font-weight:bold;padding:14px 0}details{border-top:1px solid #abc}details img{width:100%}footer{font-size:13px;margin-top:40px}
</style><header><b>PAPYRUS GUARD &nbsp; / &nbsp; PHercParis4</b><span>Lucas Lavor</span></header>
<h1>Does a stroke cross the gap?</h1>
<p>Inspect a 28 × 16 pixel window across a real June gap. The outer columns are observed. The 26 interior pixels in each row are estimates. Brightness represents model output. Physical ink remains unverified.</p>
<select id="pick" aria-label="Example"></select><button id="prev">← Previous</button><button id="next">Next →</button>
<label><input type="checkbox" id="binary"> Above 128</label>
<p id="info" aria-live="polite"></p>
<div style="position:relative;width:100%;max-width:600px;margin:auto"><img id="context" style="display:block;width:100%" alt="Observed June ink probability map"><div style="position:absolute;left:41.875%;top:38.89%;width:16.25%;height:22.22%;border:2px solid #4effc8"></div></div><p>Original June context · green frame marks the interior shown below.</p><section></section>
<article id="explain"></article>
<p>Six evenly spaced examples per group, ordered by column and row. These groups are sampled equally for inspection. Among 1,512 real tiles the two methods agreed on a nonempty connection set in 231 tiles, disagreed in 25 and agreed on no connection in 1,256.</p>
<details open><summary>Control with known targets · 1,704 tiles</summary>
<p>Hide 26 pixels across each row in intact regions. Linear interpolation and the fallback both recovered 517 reference connections and introduced 27 extra links at threshold 128. The fallback enforces the same connections by design. Mean intensity error fell from 18.99 to 11.53. Direct transfer alone missed 39 links and added 13. All targets are June predictions from the same scan.</p></details>
<details><summary>Surface reconstruction and CT sampling</summary><img src="SURFACE_IMAGE" alt="Real June gap and neighboring withheld strip"><p>Three-dimensional surface proposals and two-dimensional map transfer are separate experiments. CT intensities come from the original scan.</p></details>
<details><summary>XY cross-sections · including a failure</summary><img src="CT_IMAGE" alt="Three CT projections"><p>On 133 additional held-out rows, broad Guard reduced sampling MAE from 7.743 to 6.953 against Hermite #3120. The optional July check gave no measured CT advantage on its small matched subset.</p></details>
<details><summary>Classifier consistency · 757 windows</summary><p>The top prediction agreed with the intact image in 709 relay windows versus 683 linear windows. This compares model outputs. No historical reading is inferred.</p></details>
<footer>Source · Vesuvius Challenge / PHercParis4, June and July 2026. Derived imagery by Lucas Lavor, CC BY-NC 4.0 where applicable. Offline review only.</footer>
<script>
const data=DATA_JSON, $=id=>document.getElementById(id),pick=$('pick');
data.forEach((a,i)=>pick.add(new Option((i+1)+' · '+a.group,i)));
function show(){
 const a=data[pick.selectedIndex],box=document.querySelector('section');box.replaceChildren();$('context').src=a.context;
 $('info').textContent='June ds8 · first interior x '+a.x+' · top row '+a.y+' · choice '+a.choice;
 $('explain').textContent=a.choice==='linear'?'The two connection sets disagree. The fallback retains the linear estimate for inspection. This can still produce false bridges.':a.group==='Agreement'?'Both methods connect the same border runs. The review keeps the registered July values.':'Neither method connects the borders above 128. The review keeps the registered July values.';
 a.images.forEach((src,i)=>{const f=document.createElement('figure'),im=new Image(),cap=document.createElement('figcaption');cap.textContent=['Original June gap','Linear estimate','Registered July','Review choice'][i];im.alt=cap.textContent;
 if($('binary').checked){im.onload=()=>{im.onload=null;const c=document.createElement('canvas');c.width=28;c.height=16;const g=c.getContext('2d');g.drawImage(im,0,0);const d=g.getImageData(0,0,28,16);for(let j=0;j<d.data.length;j+=4)d.data[j]=d.data[j+1]=d.data[j+2]=d.data[j]>128?255:0;g.putImageData(d,0,0);im.src=c.toDataURL()}}
 im.src=src;f.append(im,cap);box.append(f)});
}
pick.onchange=$('binary').onchange=show;function move(i){pick.selectedIndex=(pick.selectedIndex+i+data.length)%data.length;show()}
$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);show();
</script></html>
