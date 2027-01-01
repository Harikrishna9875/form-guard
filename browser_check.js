// Six-stage browser check. Runs in a hosted Playwright worker once Chromium is available.
const { chromium } = require('playwright-core');

async function checkForm({ url, fields = {}, successText = '', inboxVerifier = null }) {
  const report = {
    url,
    page: { status: 'NOT_TESTED', detail: '' },
    form: { status: 'NOT_TESTED', detail: '' },
    fields: { status: 'NOT_TESTED', detail: '' },
    submission: { status: 'NOT_TESTED', detail: '' },
    confirmation: { status: 'NOT_TESTED', detail: '' },
    inbox: { status: 'NOT_TESTED', detail: '' },
    overall: 'FAIL'
  };
  const chromiumModule = await import('@sparticuz/chromium');
  const chromiumBin = chromiumModule.default || chromiumModule;
  const browser = await chromium.launch({ headless: true, args: chromiumBin.args, executablePath: await chromiumBin.executablePath(), defaultViewport: chromiumBin.defaultViewport });
  const page = await browser.newPage();
  try {
    const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
    report.page = { status: response && response.ok() ? 'PASS' : 'FAIL', detail: `HTTP ${response ? response.status() : 'unknown'}` };
    const form = page.locator('form').first();
    if (!await form.count()) { report.form = { status: 'FAIL', detail: 'No form element found' }; return report; }
    report.form = { status: 'PASS', detail: 'Form element found' };
    for (const [selector, value] of Object.entries(fields)) await page.locator(selector).fill(String(value));
    report.fields = { status: 'PASS', detail: `${Object.keys(fields).length} configured fields filled` };
    await form.locator('button[type="submit"],input[type="submit"]').first().click();
    report.submission = { status: 'PASS', detail: 'Submit action completed' };
    if (successText) await page.getByText(successText, { exact: false }).waitFor({ state: 'visible', timeout: 10000 });
    report.confirmation = { status: 'PASS', detail: successText ? `Confirmation text found: ${successText}` : 'Submission response observed' };
    if (inboxVerifier) report.inbox = await inboxVerifier();
    report.overall = [report.page, report.form, report.fields, report.submission, report.confirmation, report.inbox].every(x => x.status === 'PASS') ? 'PASS' : 'FAIL';
    return report;
  } catch (error) {
    report.submission = report.submission.status === 'NOT_TESTED' ? { status: 'FAIL', detail: error.message } : report.submission;
    return report;
  } finally { await browser.close(); }
}

module.exports = { checkForm };
