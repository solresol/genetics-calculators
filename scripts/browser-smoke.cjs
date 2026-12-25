const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const opts={headless:true};
 const browser=await chromium.launch(opts);
 const page=await browser.newPage();
 let errors=[];
 page.on('pageerror',e=>errors.push(String(e).slice(0,170)));
 async function open(url,selector){errors=[];const resp=await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});assert.equal(resp.status(),200);await page.locator(selector).first().waitFor({timeout:10000});await page.waitForTimeout(300);}
 const domain=process.argv[2]||'canary';
 const learning=domain==='canary'?'https://learning-theory-games-canary.ifost.workers.dev':'https://learning-theory.arithmetic.guru';
 const p3=domain==='canary'?'https://p3-recommendation-canary.ifost.workers.dev':'https://p3.symmachus.org';
 const gen=domain==='canary'?'https://genetics-calculators-canary.ifost.workers.dev':'https://genes.arithmetic.guru';
 try {
 await open(gen+'/', '#pedigreeCanvas');
 await page.locator('#exampleSelect').selectOption('Hypothetical Child with Afflicted Sibling');
 await page.locator('#startBtn').click();
 await page.waitForTimeout(500); assert(await page.evaluate(()=>window.pedigreeChart.optimizationRunning));
 await page.locator('#stopBtn').click();assert.equal(await page.evaluate(()=>window.pedigreeChart.optimizationRunning),false);
 assert.deepEqual(errors,[]);console.log('Genetics: fictional example and optimization start/stop passed');
 }finally{await browser.close()}
})().catch(e=>{console.log(String(e));process.exitCode=1});
