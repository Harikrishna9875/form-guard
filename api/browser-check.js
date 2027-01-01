module.exports = async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'POST required' });
  const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
  if (!body.url) return res.status(400).json({ error: 'url is required' });
  try {
    const { checkForm } = require('../browser_check');
    const report = await checkForm({ url: body.url, fields: body.fields || {}, successText: body.successText || '' });
    return res.status(report.overall === 'PASS' ? 200 : 422).json(report);
  } catch (error) {
    return res.status(503).json({ overall: 'FAIL', stage: 'browser_runtime', error: `Browser worker unavailable: ${error.message}` });
  }
};
