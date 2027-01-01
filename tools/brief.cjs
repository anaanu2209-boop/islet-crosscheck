// Run in the repository root with Playwright Core and a local Chrome installation.
const {chromium}=require('playwright-core');
const data=require('../data/evidence.json');
const d=data.views.Mean.contrasts['T2D-ND'].data;
const rows=[['Glycolysis','Glycolysis'],['Mitochondrial_OXPHOS','OXPHOS'],['ER_stress_UPR','ER stress'],['Oxidative_stress','Oxidative stress']];
const f=x=>x.toFixed(4).replace('-','−');
const ref=i=>{const a=require('../public/sources.json')[i-1];return `<a href="${a[4]}">${a[1]}</a>`};
const html=`<!doctype html><meta charset="utf-8"><title>Islet Crosscheck | Research brief</title>
<style>@page{size:A4;margin:0}*{box-sizing:border-box}
body{margin:0;font:10.5pt/1.4 Helvetica,Arial;color:#153938}section{padding:14mm 17mm;width:210mm;height:297mm;position:relative;break-after:page}
section:last-child{break-after:auto}header,footer{display:flex;justify-content:space-between;align-items:center;font-size:9pt;letter-spacing:.6pt;color:#066b61}
header{border-bottom:1pt solid #237366;padding-bottom:9pt}footer{position:absolute;left:17mm;right:17mm;bottom:12mm;border-top:1px solid #abc6ba;padding-top:8pt}
h1,h2{font:normal 29pt/1.07 Georgia;letter-spacing:-1.1pt;margin:22pt 0 10pt}h2{font-size:18pt;margin-top:17pt;letter-spacing:-.4pt}
.lead{font:13pt/1.4 Georgia;color:#325c54}p{margin:7pt 0}table{width:100%;border-collapse:collapse;font-size:10pt;margin:14pt 0}th,td{text-align:right;border-bottom:1px solid #bdcec8;padding:7pt 4pt}td:first-child,th:first-child{text-align:left}
aside{background:#113d3b;color:white;margin:16pt 0;padding:14pt 17pt;border-radius:8pt}strong{color:#dcf79e;font-size:15pt}small{font-size:9pt;color:#3f5b59}
a{color:#006a5f}.steps{display:flex;gap:10pt;margin-top:15pt}.steps div{flex:1;border-top:3pt solid #2b887a;padding:8pt 0}b{color:#006454}
</style><section><header><b>ISLET CROSSCHECK</b> HUMAN ISLET RNA &nbsp; / &nbsp; RESEARCH BRIEF</header>
<h1>Which signals survive the loss<br>of a single donor?</h1>
<p class="lead">Two gene programmes pass a ten-test screen. Only one keeps passing after every donor deletion. Neither survives correction across the full search.</p>
<div class="steps"><div><b>20 donors</b><br>6 ND · 8 PD · 6 T2D</div><div><b>101,272 cells</b><br>60 pooled profiles</div><div><b>10 programmes</b><br>4 views × 3 contrasts</div></div>
<h2>T2D versus normoglycaemia</h2>
<p>Average three cell types within each donor. Compare six people in each group. The table shows four of the ten programmes, with differences in natural log1p CPM score units.</p>
<table><tr><th>Programme</th><th>Effect</th><th>Exact p</th><th>BH10</th><th>BH120</th><th>Deletions¹</th></tr>
${rows.map(([k,label])=>`<tr><td>${label}</td>${['effect','p','q','globalQ'].map(m=>`<td>${f(d[k][m])}</td>`).join('')}<td>${d[k].retained}/12</td></tr>`).join('')}</table>
<small>¹ Number passing BH10 below 5% after removing one donor. Direction is stable in all four rows. The twelve deletion tests overlap. They are not replication samples.</small>
<aside><strong>Effect size and stability tell different stories.</strong><p>OXPHOS has a larger estimated difference than glycolysis. Yet five single-donor deletions move it above the adjusted cutoff. Widening the family to 120 tests changes the decision for both.</p></aside>
<h2>What the data can say</h2>
<p>ND, prediabetes (PD) and type 2 diabetes (T2D) are separate groups observed once. Expression scores cannot establish progression, metabolic flux or causation. The candidate list warrants a new cohort and a frozen analysis plan.</p>
<p><small>Evidence · Aggregate snapshot v1, donor means, endpoint contrast. See RESEARCH.md. Biological replication and inference · ${ref(3)} · ${ref(6)} · ${ref(7)}</small></p>
<footer>01 JAN 2027 &nbsp; / &nbsp; EXPLORATORY <b>01 / 02</b></footer></section>
<section><header><b>ISLET CROSSCHECK</b> AUDIT &nbsp; / &nbsp; REPLICATION PLAN</header>
<h1>What reproduced, and what<br>still needs checking?</h1>
<h2>01 &nbsp; A count chain with an open middle</h2>
<p>The RNA merge agrees with all 20 input libraries. Re-aggregating selected cells from the final annotation reproduces 2,646,720 matrix entries. All 600 programme scores match. The intermediate quality control and cell labels were inherited.</p>
<p>The public summary reports 85,266 cells. The local merge has 130,265 RNA barcodes and the final annotation has 122,423 cells. Compare inclusion manifests before describing this as a replication of the published analysis.</p>
<h2>02 &nbsp; Different questions about ER stress</h2>
<p>An ordered trend across ND, PD and T2D gives adjusted p = 0.00646 over four programmes. The categorical group test gives 0.05812 over ten. The first tests a slope. The second allows the middle group to move independently. The pairwise permutation answers a third question.</p>
<aside><strong>200 calls in each table. Four changed decisions.</strong><p>In beta cells, the T2D versus ND count rerun reproduces the number of discoveries but two genes enter and two leave. The original environment is unknown. Compare gene-level decisions and filter masks before endorsing a list.</p></aside>
<h2>03 &nbsp; Proposed replication study</h2>
<p>In independent discovery and replication cohorts, compare BH10 alone with BH10 plus deletion stability. Require the same sign and at least 0.15 score units in replication. The proposed goal is a ten-point improvement in precision while preserving half the yield. Empty lists are inconclusive. See PROTOCOL.md for calibration and stopping rules.</p>
<p><b>Reopen the project</b> &nbsp; Send <b>setup</b> from the repository root in Codex. For manual startup see SETUP.md. The source inventory and any participant-level material remain outside the repository.</p>
<p><small>Study context · ${ref(1)} · ${ref(2)}<br>Methods · ${ref(9)} · ${ref(10)} · More sources in RESEARCH.md</small></p>
<footer>01 JAN 2027 &nbsp; / &nbsp; EXPLORATORY <b>02 / 02</b></footer></section>`;
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try {
  const page=await browser.newPage();
  await page.setContent(html);
  const room=await page.evaluate(()=>[...document.querySelectorAll('footer')].map(f=>f.getBoundingClientRect().top-f.previousElementSibling.getBoundingClientRect().bottom));
  console.log('Clearance in pixels',room);
  if(Math.min(...room)<8)throw Error('Content overlaps footer');
  await page.pdf({path:'BRIEF.pdf',preferCSSPageSize:true,printBackground:true});
 }finally{await browser.close()}
})();
