const { chromium } = require('playwright-core');
async function checkForm({ url, fields = {}, successText = '' }) {
  const report = { url, page:{status:'NOT_TESTED',detail:''}, form:{status:'NOT_TESTED',detail:''}, fields:{status:'NOT_TESTED',detail:''}, submission:{status:'NOT_TESTED',detail:''}, confirmation:{status:'NOT_TESTED',detail:''}, overall:'FAIL' };
  const m = await import('@sparticuz/chromium'); const bin = m.default || m;
  const browser = await chromium.launch({headless:true,args:bin.args,executablePath:await bin.executablePath()}); const page = await browser.newPage();
  try {
    const response = await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});
    report.page={status:response&&response.ok()?'PASS':'FAIL',detail:'HTTP '+(response?response.status():'unknown')};
    const form=page.locator('form').first(); if(!await form.count()){report.form={status:'FAIL',detail:'No form element found'};return report;}
    report.form={status:'PASS',detail:'Form element found'};
    for(const [selector,value] of Object.entries(fields)) await page.locator(selector).fill(String(value));
    report.fields={status:'PASS',detail:Object.keys(fields).length+' configured fields filled'};
    const submit=form.locator('button[type="submit"],input[type="submit"]').first(); if(!await submit.count()){report.submission={status:'FAIL',detail:'No submit control found'};return report;}
    await submit.click(); report.submission={status:'PASS',detail:'Submit action completed'};
    if(!successText){ report.confirmation={status:'NOT_VERIFIED',detail:'No confirmation text configured; submission was not claimed as confirmed'}; report.overall='FAIL'; return report; }
    try { await page.getByText(successText,{exact:false}).waitFor({state:'visible',timeout:10000}); report.confirmation={status:'PASS',detail:'Confirmation text found: '+successText}; }
    catch { report.confirmation={status:'FAIL',detail:'Configured confirmation text was not found'}; }
    report.overall=[report.page,report.form,report.fields,report.submission,report.confirmation].every(item=>item.status==='PASS')?'PASS':'FAIL'; return report;
  } catch(error) { report.submission={status:'FAIL',detail:error.message}; return report; } finally { await browser.close(); }
}
module.exports={checkForm};
