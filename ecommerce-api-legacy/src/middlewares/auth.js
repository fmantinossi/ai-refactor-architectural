const crypto = require('crypto');
const config = require('../config');
const { AuthenticationError, ForbiddenError } = require('../utils/errors');

function requireAdmin(req, res, next) {
  if (!config.adminToken) return next(new ForbiddenError('Endpoints administrativos desabilitados'));
  const sent = Buffer.from(String(req.get('X-Admin-Token') || ''));
  const expected = Buffer.from(config.adminToken);
  const valid = sent.length === expected.length && crypto.timingSafeEqual(sent, expected);
  return valid ? next() : next(new AuthenticationError('Token administrativo inválido'));
}

module.exports = { requireAdmin };
