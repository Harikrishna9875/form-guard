const { chromium } = require('playwright-core');
async function checkForm({url,fields={},successText=''}){
 const report={url,page:{status:'NOT_TESTED',detail:''},form:{status:'NOT_TESTED',detail:''},fields:{status:'NOT_TESTED',detail:''},submission:{status:'NOT_TESTED',detail:''},confirmation:{status:'NOT_TESTED',detail:''},overall:'FAIL'};
 const m=await import('@sparticuz/chromium'),bin=m.default||m,browser=await chromium.launch({headless:true,args:bin.args,executablePath:await bin.executablePath()}),page=await browser.newPage();
 try{
  const response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000}); report.page={status:response&&response.ok()?'PASS':'FAIL',detail:'HTTP '+(response?response.status():'unknown')};
  const form=page.locator('form').first(); if(!await form.count()){report.form={status:'FAIL',detail:'No form element found'};return report;} report.form={status:'PASS',detail:'Form element found'};
  const inputs=form.locator('input,textarea,select'),count=await inputs.count(); let filled=0;
  for(let i=0;i<count;i++){const el=inputs.nth(i),type=(await el.getAttribute('type')||'text').toLowerCase(),name=((await el.getAttribute('name'))||'').toLowerCase(),ph=((await el.getAttribute('placeholder'))||'').toLowerCase(); if(['hidden','submit','button','file','checkbox','radio'].includes(type))continue; let value=fields['input:nth-of-type('+(i+1)+')']||((type==='email'||name.includes('email')||ph.includes('email'))?'formguard.test@example.com':(name.includes('phone')||type==='tel'?'9999999999':(name.includes('message')||ph.includes('message')||el.toString().includes('textarea')?'FormGuard controlled test enquiry':'FormGuard Test User'))); try{await el.fill(String(value));filled++;}catch{}}
  report.fields={status:filled>0?'PASS':'NOT_VERIFIED',detail:filled+' field(s) filled automatically'};
  const submit=form.locator('button[type="submit"],input[type="submit"],button').first(); if(!await submit.count()){report.submission={status:'FAIL',detail:'No submit control found'};return report;}
  const before=page.url(); await submit.click(); report.submission={status:'PASS',detail:'Submit action completed'}; await page.waitForTimeout(1500);
  const body=(await page.locator('body').innerText()).toLowerCase(),after=page.url(); const match=successText&&body.includes(successText.toLowerCase()); const changed=after!==before; const generic=/(thank you|thanks|success|submitted|received|sent successfully|message sent)/i.test(body);
  if(match||changed||generic)report.confirmation={status:'PASS',detail:match?'Configured confirmation text found':changed?'URL changed after submission':'Success/confirmation wording detected'}; else report.confirmation={status:'NOT_VERIFIED',detail:'No confirmation text or post-submit URL change detected'};
  report.overall=[report.page,report.form,report.fields,report.submission,report.confirmation].every(x=>x.status==='PASS')?'PASS':'FAIL'; return report;
 }catch(error){report.submission={status:'FAIL',detail:error.message};return report;}finally{await browser.close();}}
module.exports={checkForm};
