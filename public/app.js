'use strict';
const $ = s => document.querySelector(s);
const app = $('#app');
const route = location.pathname.split('/').pop() || 'idea';
const pages = {idea:'Idea', poc:'Experiment', thesis:'Thesis', references:'References', knowledge:'Knowledge', future:'Future work', map:'Map'};
const link = key => key === 'map' ? '/map' : '/islets/' + key;
const mark = `<svg width="36" height="36" viewBox="0 0 40 40" aria-hidden="true"><g fill="currentColor">${[[18,6,4],[29,10,5],[8,15,5],[19,19,6],[34,22,3],[25,31,5],[11,29,4]].map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r}"/>`).join('')}</g></svg>`;
$('#nav').innerHTML = `<div class="bar"><a class="brand" href="/islets/idea">${mark}Islet Crosscheck</a><nav aria-label="Study pages">${Object.entries(pages).map(([k,v])=>`<a href="${link(k)}" ${route===k?'aria-current="page"':''}>${v}</a>`).join('')}</nav></div>`;
document.title = pages[route]+' · Islet Crosscheck';
const fmt = (x,d=3) => x.toFixed(d).replace('-', '−');
const pretty = n => ({Mean:'Donor mean',ER_stress_UPR:'ER stress / UPR',Mitochondrial_OXPHOS:'Mitochondrial OXPHOS',
  BH10:'BH · 10 tests', BH120:'BH · 120 tests',BY120:'BY · 120 tests'}[n] || n.replaceAll('_',' ').replace('-', ' − '));
const eyebrow = t=>`<div class="tag">${t}</div>`;
const launch = (t='Open experiment', q='')=>`<a class="action" href="/islets/poc${q}">${t} <span>↗</span></a>`;
const heading = (tag,title,desc)=>`${eyebrow(tag)}<h1>${title}</h1><p class="lede">${desc}</p>`;
const block = (title,body)=>`<section class="paper"><h2>${title}</h2>${body}</section>`;
const stat = (v,t)=>`<div><strong>${v}</strong><small>${t}</small></div>`;
function page(title,desc,sections){
  app.innerHTML=heading('Human islet RNA &nbsp; / &nbsp; '+pages[route],title,desc)+`<div class="grid">${sections.map(s=>block(...s)).join('')}</div>`+launch();
}
function studyArt(){
  // One circle per donor. Group positions carry no sample-level information.
  return `<svg viewBox="0 0 344 254" role="img" aria-label="Six ND, eight PD and six T2D donors shown schematically">
    ${[6,8,6].map((n,j)=>`<g transform="translate(0 ${20+80*j})"><text x="8" y="16">${['ND','PD','T2D'][j]}</text>
    ${Array.from({length:n},(_,i)=>`<g transform="translate(${80+i*34} ${10+(i%2)*22})">
    <circle r="18" fill="${['#a7dcd4','#d4ee94','#ffa98b'][j]}"/><circle cx="-5" cy="2" r="6"/><circle cx="6" cy="-4" r="5"/><circle cx="4" cy="7" r="3"/></g>`).join('')}</g>`).join('')}</svg>`;
}
function idea(){
  app.innerHTML=`<section class="cover"><div>${heading('Human islet RNA &nbsp; / &nbsp; Pilot study','How much can one donor change?', 'We compared groups of genes in pancreatic cells from 20 people. Two signals pass a common statistical test. Only one keeps passing every time a donor is left out.')}${launch('Explore the evidence')}</div>
    <figure class="dark">${studyArt()}<figcaption>One circle per donor · Three cell types each</figcaption></figure></section>
    <div class="grid">${block('What is being measured?',`<p>RNA gives a snapshot of gene expression. A programme is a predefined set of genes summarised as one score. Glycolysis relates to sugar metabolism and OXPHOS to energy production. The scores cannot tell us how quickly either process runs.</p><p>ND means normoglycaemia, PD means prediabetes and T2D means type 2 diabetes. These are different people measured once.</p>`)}
    ${block('Why look twice?',`<p>Thousands of cells from the same person share their background. Pool cells within a donor and cell type, then compare people. For the T2D versus ND comparison there are only twelve independent donors.</p><p>Start with glycolysis, switch to OXPHOS and widen the correction to 120 tests. The estimate stays put while the statistical decision changes.</p><a href="/islets/thesis">Read the thesis proposal →</a>`)}</div>`;
}
const control = (s,k,label,choices=s.choices[k])=>`<label>${label}<select id="${k}" name="${k}">${choices.map(v=>`<option value="${v}" ${v===s.parameters[k]?'selected':''}>${pretty(v)}</option>`).join('')}</select></label>`;
function forest(s){
  const extent=Math.max(...s.rows.flatMap(r=>[Math.abs(r.low),Math.abs(r.high)]));
  const bound=Math.ceil(extent*5)/5;
  const pos=x=>150+144*x/bound;
  const label=`<div class="axis"><span>Programme</span><span class="range"><span>−${fmt(bound,1)}</span><span>0</span><span>+${fmt(bound,1)}</span></span><span>Adj. p</span></div>`;
  return `<section class="paper forest"><div class="title"><h2>Programme effects</h2><b class="pill">${s.passed} / 10 pass</b></div>
    <p>Mean difference · 95% bootstrap interval</p>${label}
    ${s.rows.map(r=>`<button class="plotrow" data-focus="${r.name}" aria-pressed="${r.name===s.focus.name}">
      <span>${pretty(r.name)}</span><svg viewBox="0 0 300 32" preserveAspectRatio="none" aria-hidden="true">
      <path d="M150 0v32" stroke="#bdc7bf"/><path d="M${pos(r.low)} 16H${pos(r.high)}" stroke="currentColor" stroke-width="2.5"/>
      <path d="M${pos(r.effect)-6} 16l6 -6 6 6 -6 6Z" stroke="currentColor" stroke-width="2" fill="${r.passes?'currentColor':'white'}"/></svg>
      <span>${fmt(r.adjusted,4)}${r.passes?' ✓':''}</span><span class="sr">Effect ${fmt(r.effect)}, interval ${fmt(r.low)} to ${fmt(r.high)}</span></button>`).join('')}
    <p class="note">◆ Passes adjusted p &lt; 0.05 &nbsp; ◇ Does not pass. Select a row to inspect it. Negative means lower scores in the first group. Intervals are pointwise and unadjusted.</p></section>`;
}
function detail(s){
  const r=s.focus, [a,b]=s.parameters.pair.split('-');
  const means=r.means, high=Math.max(...means),low=Math.min(...means);
  const y=v=>95-70*(v-low)/(high-low||1);
  const pts=means.map((v,i)=>[38+103*i,y(v)]);
  return `<aside class="dark">${eyebrow('Selected programme')}<h2>${pretty(r.name)}</h2>
    <div class="effect">${fmt(r.effect)}</div><p>${a} − ${b} · log1p CPM score units<br>95% interval [${fmt(r.low)}, ${fmt(r.high)}]</p>
    <div class="numbers">${stat(fmt(r.p,4),'Exact p')+stat(fmt(r.adjusted,4),'Adjusted p')}</div>
    <h3>Leave one donor out</h3>
    <div class="numbers">${stat(r.same+'/'+s.n,'Same direction')+stat(r.retained+'/'+s.n,'Pass BH · 10')}</div>
    <p>Effects range from ${fmt(r.looLow)} to ${fmt(r.looHigh)}. Deletions always use the ten-test family.</p>
    <h3>Group means</h3>
    <svg class="means" viewBox="0 0 282 133" role="img" aria-label="ND, PD and T2D means ${means.map(v=>fmt(v))}">
    ${pts.map(([x,y],i)=>`<path d="M${x} ${y} V110" stroke="#658884" stroke-dasharray="2 3"/><circle cx="${x}" cy="${y}" r="5" fill="#def89b"/><text x="${x}" y="${y-11}">${fmt(means[i])}</text><text x="${x}" y="127">${['ND','PD','T2D'][i]}</text>`).join('')}</svg>
    <p>The PD mean ${r.between?'falls between':'falls outside or on'} the endpoint means. PD minus their midpoint is ${fmt(r.middle)} [${fmt(r.midLo)}, ${fmt(r.midHi)}]. These groups are cross-sectional.</p></aside>`;
}
function questions(s){
  const r=s.focus;
  return block('Three questions about '+pretty(r.name), `<p>These supplied mixed models always include all donor groups and all three cell types. Changing the experiment above changes only the separate pairwise test.</p>
    <div class="triplet">${stat(r.trendQ===undefined?'—':fmt(r.trendQ,5),'Ordered trend · BH over 4')+stat(fmt(r.groupQ,5),'Any group difference · BH over 10')+stat(fmt(r.interactionQ,5),'Group × cell type · BH over 10')}</div>
    <p class="note">Adjusted p-values. A dash means the programme was outside the trend family. The trend assumes equally spaced groups. The group test allows a different PD mean. The interaction tests whether patterns differ by cell type. <a href="/islets/knowledge">See model details →</a></p>`);
}
function filters(s){
  const r=s.geneAudit;
  const rows=[['Supplied table','provided'],['Python refit','default'],['Without independent filter','noFilter'],['Without Cook’s filter','noCook'],['Without either filter','neither']];
  return block('Why do some tests go missing?',`<div class="split"><div><p>This separate gene-level audit uses ${pretty(s.parameters.pair)}. Choose a cell type. Programme selection and correction above have no effect here.</p>${control(s,'gene','Gene audit cell type')}
    <p>In the refit, disabling Cook’s filter restores ${r.pRestored} raw p-values. Disabling independent filtering restores ${r.qRestored} adjusted values. A missing value is not evidence of no difference.</p></div>
    <table><caption>${r.genes.toLocaleString('en-US')} genes · adjusted p &lt; 0.05</caption><thead><tr><th>Analysis</th><th>No p</th><th>No adj. p</th><th>Pass</th></tr></thead><tbody>${rows.map(([label,k])=>`<tr><td>${label}</td><td>${r[k].noP}</td><td>${r[k].noQ}</td><td>${r[k].hits}</td></tr>`).join('')}</tbody></table></div>
    <p class="callout"><b>${r.hitMismatch} gene decisions differ</b> between the supplied and refit tables. Adjusted-value availability differs in ${r.padjMissingMismatch} rows. The cause remains open.</p>
    <p>Welch’s test passes ${r.welch} of 24,673 genes. Restrict both supplied methods to ${r.shared.toLocaleString('en-US')} shared finite p-values and rerun BH. The count model passes ${r.commonCount}, Welch passes ${r.commonWelch} and ${r.intersection} pass both. Changing the tested genes cannot make the estimators equivalent.</p>`);
}
function render(s){
  app.innerHTML=`<div class="title hero"><div>${eyebrow('Donor stability &nbsp; / &nbsp; Experiment')}<h1>Which signals hold up?</h1></div>
    <div class="tools"><button id="reset">Reset</button><button id="csv">↓ CSV</button><button id="json">↓ JSON</button></div></div>
    <div class="controls">${control(s,'cell','Cell type')+control(s,'pair','Comparison')+control(s,'family','Correction')+control(s,'focus','Programme')}</div>
    <p class="context" role="status">${s.n} donors · ${s.assignments.toLocaleString('en-US')} exact label assignments · ${s.tests} tests in family · ${s.familyPassed} pass overall</p>
    <div class="work">${forest(s)}${detail(s)}</div>
    <details><summary>How to read this experiment</summary><p>ND = normoglycaemia, PD = prediabetes, T2D = type 2 diabetes. Donor mean gives equal weight to Alpha, Beta and Delta within each person. Scores average natural log(1 + counts per million) over matched genes. This programme covers ${s.focus.coverage.join(' of ')} markers.</p>
    <p>BH adjusts ten programmes here or all ten × four views × three comparisons. BY adds a dependence penalty. The server recalculates adjusted values from stored permutation p-values. Exact enumeration assumes exchangeable donor labels. The bootstrap uses ${s.replicates} draws. This is exploratory.</p></details>
    ${questions(s)}${filters(s)}<p class="note">CSV exports the current programme table. JSON includes the model checks, filters and settings. <a href="/islets/references">Sources</a> · <a href="/islets/future">Open questions</a></p>`;
  $('#csv').onclick=()=>download(s,'csv');
  $('#json').onclick=()=>download(s,'json');
  $('#reset').onclick=()=>update({},'#reset');
  app.querySelectorAll('select').forEach(el=>el.onchange=()=>update({...s.parameters,[el.name]:el.value},'#'+el.name));
  app.querySelectorAll('.plotrow').forEach(el=>el.onclick=()=>update({...s.parameters,focus:el.dataset.focus},'[data-focus="'+el.dataset.focus+'"]'));
}
function download(s,kind){
  const rows=s.rows.map(({means,coverage,...row})=>({...s.parameters,...row,nd:means[0],pd:means[1],t2d:means[2],matched:coverage[0],requested:coverage[1]}));
  const keys=Array.from(new Set(rows.flatMap(r=>Object.keys(r))));
  const csv=[keys.join(','), ...rows.map(row=>keys.map(k=>row[k]??'').join(','))].join('\r\n')+'\r\n';
  const blob=new Blob([kind==='csv'?csv:JSON.stringify(s,null,2)],{type:kind==='csv'?'text/csv':'application/json'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob); a.download='islet-crosscheck.'+kind; a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1500);
}
let seq=0;
async function update(params,focus){
  const n=++seq;
  const query=new URLSearchParams(params).toString();
  const suffix=query?'?'+query:'';
  const response=await fetch('/api/islets'+suffix);
  if(n!==seq)return;
  if(!response.ok){app.innerHTML='<h1>Unknown settings</h1>'+launch('Reset experiment'); return;}
  const result=await response.json();
  if(n!==seq)return;
  if(focus)history.replaceState(null,'',location.pathname+suffix);
  render(result);
  if(focus)$(focus).focus({preventScroll:true});
}

async function start(){
  switch(route){
  case 'idea': return idea();
  case 'poc': return update(location.search);
  case 'references': {
    const refs=await (await fetch('/sources.json')).json();
    app.innerHTML=heading('Evidence library','Sources & context','What each source supports, and where the argument stops. The numbers in the experiment come from the local analysis documented in RESEARCH.md.')+
    `<div class="grid">${refs.map(([tag,authors,title,desc,url],i)=>`<article class="paper">${eyebrow(String(i+1).padStart(2,'0')+' / '+tag)}<h2><a href="${url}" rel="noreferrer">${title} ↗</a></h2><b>${authors}</b><p>${desc}</p></article>`).join('')}</div>`;
    return;
  }
  case 'thesis': return page('Can donor stability predict replication?', 'Proposed MSc study with a PhD extension. The pilot motivates the design and cannot serve as its validation sample.',[
    ['01 · Decision','<p>A lab can afford to follow up only a few gene programmes. Does requiring stability after each donor deletion improve directional replication over a significance-only shortlist?</p>'],
    ['02 · Freeze the comparison','<p>Before looking at another cohort, fix ND and T2D eligibility, three cell types, expression processing, marker coverage and the BH family. Baseline selects BH10 below 0.05. The stricter rule also requires the same direction and BH10 below 0.05 in every deletion.</p>'],
    ['03 · Evaluate','<p>Use independent discovery and replication cohorts with no donor overlap. Score the fraction of selected programmes with matching sign and absolute replication difference ≥ 0.15 score units. Report yield as well as precision. Empty lists are inconclusive.</p>'],
    ['04 · Try to disprove it','<p>Proposed improvement target is ten percentage points, with the paired bootstrap lower bound above zero and at least half the baseline yield. Resample donors within cohort and group, then repeat selection. A tiny shortlist may make the question unanswerable.</p>'],
    ['05 · MSc deliverable','<p>Produce a versioned audit, negative controls, a feasibility analysis and a registered replication plan. Report outcomes even when the candidate list vanishes. The thresholds are proposals, with no clinical meaning.</p>'],
    ['06 · PhD extension','<p>Estimate transfer across centres and assay platforms. Compare moderated count models, mixed models and studentized randomization under calibrated imbalance. Reserve entire centres for external tests.</p>']]);
  case 'knowledge': return page('From cells to decisions','The count chain has two verified sections. The intervening quality control, clustering and annotation still need a separate audit.',[
    ['01 · RNA merge','<p>All 20 input libraries agree with the merged RNA layer across 130,265 barcodes and 60,658 features. The archive summary lists 85,266 cells. Identify the original inclusion filters before calling this a replication.</p>'],
    ['02 · Profiles','<p>The final annotation contains 122,423 cells. Pooling 101,272 Alpha, Beta and Delta cells yields 60 profiles from 6 ND, 8 PD and 6 T2D donors. Exclude other labels, including 3,631 uncertain cells.</p>'],
    ['03 · Scores','<p>All 2,646,720 raw count entries match. Keep genes detected in at least five donors within each cell type, then normalise over the 24,673 retained genes. All 600 scores reproduce. OXPHOS uses 11/15 markers and inflammation 5/11.</p>'],
    ['04 · Model checks','<p>The ER stress trend tests a line through three equally spaced groups, with BH over four programmes. Its adjusted p is 0.00646. The categorical group test allows two degrees of freedom and adjusts ten programmes, giving 0.05812. Both use a donor intercept.</p>'+launch('Inspect ER stress','?focus=ER_stress_UPR')],
    ['05 · Counterexample','<p>For group means 1, 3 and 1 with balanced endpoints, a linear slope can be zero despite a large middle shift. A categorical test can detect a pattern the slope misses. Neither model measures how a person changes over time.</p>'],
    ['06 · Audit trail','<p>Study the equations in RESEARCH.md and the release limits in data/README.md. The analysis scripts reconstruct the tables with authorised inputs. A regular setup only needs the aggregate snapshot.</p><a href="/islets/references">Check the sources →</a>']]);
  case 'future': return page('What would change the conclusion?', 'Four investigations in priority order. Each has a concrete reason to pause before interpreting a discovery.',[
    ['01 · Reconcile inclusion','<p>Obtain the original barcode inclusion rules and assay-specific quality-control manifest. Produce a stage-by-stage flow table. If the 85,266 cells cannot be linked to this extract, retain the local-analysis label.</p>'],
    ['02 · Reconcile gene decisions','<p>Recover the original environment and dispersion fits. Track changes in raw p-values, filtering cutoffs and adjusted calls by gene under controlled software versions. Matching totals alone can hide swaps.</p>'],
    ['03 · Test sensitivity','<p>Repeat the workflow under a frozen alternative annotation, matched coverage and covariate checks. Simulate unequal variances, negative controls and donor imbalance before choosing a confirmatory estimator.</p>'],
    ['04 · Recruit independent evidence','<p>Check terms and permissions. Verify that a second dataset has independent donors and compatible assays. Register eligibility and the stopping rule before estimating replication.</p><a href="/islets/thesis">See the proposed test →</a>']]);
  case 'map':
    app.innerHTML=heading('Study map','Follow the evidence','Choose a starting point. Each page stays inside this study.')+`<div class="grid">${Object.entries(pages).slice(0,-1).map(([k,t],i)=>`<a class="paper map" href="${link(k)}">${eyebrow('0'+(i+1))}<h2>${t} ↗</h2><p>${['Meet the donors and the scientific question.','Change the comparison and inspect the results.','Design a test of external replication.','Trace the methods to primary sources.','Reconstruct the analysis and its assumptions.','See the unresolved checks in priority order.'][i]}</p></a>`).join('')}</div>`; return;
  }
}
function disconnected(){app.innerHTML='<h1>Could not load this view</h1><p>Check that the local service is running, then reload.</p>'+launch('Try again');}
window.addEventListener('unhandledrejection',disconnected);
start().catch(disconnected);
