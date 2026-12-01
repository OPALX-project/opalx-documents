const fs=require('fs');const path=require('path');
const {chromium}=require('/Users/adelmann/git/opalx-manual/node_modules/playwright');
const out=__dirname;const base=JSON.parse(fs.readFileSync(path.join(out,'server.json'))).url;
const pages=[
 ['review','/cof-match-maps-review.html'],['matching','/user-guide/matching.html'],
 ['tracking','/user-guide/tracking.html#opalx-cof-command'],['options','/user-guide/options.html#numerical-linear-transfer-maps'],
 ['physics','/physics/linear-transfer-maps.html#periodic-transverse-covariance'],
 ['distribution','/user-guide/beam-distributions.html#kv'],['solver','/user-guide/field-solver/index.html#solver-kv'],
 ['formats','/reference/file-formats.html#match-result-json'],['commands','/reference/commands.html']
];
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});const results=[];
 try{
  for(const width of [1440,390]){
   const context=await browser.newContext({viewport:{width,height:1000}});
   for(const [name,href]of pages){
    const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
    const response=await page.goto(base+href,{waitUntil:'networkidle',timeout:60000});
    if(response.status()!==200)throw Error(`${href}: ${response.status()}`);
    await page.evaluate(async()=>{if(window.MathJax?.startup?.promise)await window.MathJax.startup.promise;});
    await page.locator('main').waitFor();
    const info=await page.evaluate(()=>({title:document.querySelector('h1')?.textContent.trim(),width:innerWidth,scrollWidth:document.documentElement.scrollWidth,math:document.querySelectorAll('mjx-container').length,mathErrors:document.querySelectorAll('mjx-merror,.MathJax_Error').length}));
    if(info.scrollWidth>width+2)throw Error(`Document overflow ${name}/${width}: ${info.scrollWidth}`);
    if(info.mathErrors||errors.length)throw Error(`Render error ${name}/${width}: ${JSON.stringify({info,errors})}`);
    if(name==='physics'&&info.math<10)throw Error('Physics equations did not typeset.');
    await page.screenshot({path:path.join(out,`${name}-${width}.png`)});
    if(name==='matching'){
     await page.locator('#match-attributes').scrollIntoViewIfNeeded();
     await page.screenshot({path:path.join(out,`matching-options-${width}.png`)});
     const text=await page.locator('#match-attributes').innerText();
     for(const key of ['ORBIT','SPACECHARGE','CURRENT','NS','MAXIT','DAMPING','FDSTEP','RICHARDSON','MODEEMITTANCES_N','EMITTANCES_N','OUTPUT'])if(!text.includes(key))throw Error(`Missing option ${key}`);
    }
    if(name==='physics'){
     await page.locator('#coasting-kv-matching').scrollIntoViewIfNeeded();
     await page.screenshot({path:path.join(out,`physics-kv-${width}.png`)});
    }
    results.push({name,href,width,...info,errors});await page.close();
   }
   await context.close();
  }
  fs.writeFileSync(path.join(out,'browser-results.json'),JSON.stringify(results,null,2)+'\n');
  console.log(`Passed ${results.length} desktop/mobile page checks, including MathJax and document width.`);
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
