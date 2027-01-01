// Optional browser regression suite. Requires Playwright Core and local Chrome.
const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const base='http://127.0.0.1:'+(process.argv[2]||8778);
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
  const errors=[];
  for (const width of [1360,390,320]) {
   const page=await browser.newPage({viewport:{width,height:900}});
   page.setDefaultTimeout(7000);
   page.on('pageerror',e=>errors.push(e.message));
   page.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   for(const route of ['/','/map',...['idea','thesis','knowledge','future','references','poc'].map(k=>'/islets/'+k)]){
    await page.goto(base+route);
    await page.waitForSelector(route.endsWith('poc')?'#focus':'main h1');
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),route+' overflow '+width);
    assert.equal(await page.locator('nav a').count(),7);
    if(route.endsWith('references'))assert.equal(await page.locator('article a').count(),13);
    if(process.env.SHOTS && (route==='/'||route.endsWith('poc'))){
     await page.screenshot({path:process.env.SHOTS+'/'+(route==='/'?'home':'lab')+width+'.png'});
    }
   }
   await page.locator('[data-focus="Mitochondrial_OXPHOS"]').click();
   await page.waitForSelector('aside:has-text("7/12")');
   await page.selectOption('#family','BH120');
   await page.waitForSelector('.pill:has-text("0 / 10")');
   for(const [key,val] of [['cell','Delta'],['pair','T2D-PD'],['gene','Alpha'],['focus','Apoptosis']]){
    await page.selectOption('#'+key,val);
    await page.waitForFunction(([k,v])=>new URL(location.href).searchParams.get(k)===v,[key,val]);
   }
   await page.reload();
   await page.waitForSelector('aside:has-text("Apoptosis")');
   for(const kind of ['csv','json']){
    const download=page.waitForEvent('download');
    await page.click('#'+kind);
    const data=fs.readFileSync(await (await download).path(),'utf8');
    if(kind==='json'){
      const result=JSON.parse(data);
      assert.equal(result.parameters.gene,'Alpha');
      assert.equal(result.parameters.cell,'Delta');
      assert.equal(result.focus.name,'Apoptosis');
      assert.equal(result.rows.length,10);
    }else{
      assert.equal(data.trim().split('\n').length,11);
      assert.ok(data.includes('checkTrendP'));
    }
   }
   await page.click('#reset');
   await page.waitForSelector('aside:has-text("Glycolysis")');
   assert.equal(page.url(),base+'/islets/poc');
   await page.click('nav a[href="/map"]');
   await page.waitForURL(base+'/map');
   await page.locator('a.map').first().waitFor({state:'visible'});
   assert.equal(await page.locator('a.map').count(),6);
   await page.close();
   console.log('Passed routes, width, filters, deep link, downloads, reset and map at',width);
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
