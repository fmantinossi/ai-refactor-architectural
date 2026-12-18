const logger = require('../utils/logger');
const { AppError } = require('../utils/errors');

// eslint-disable-next-line no-unused-vars
function errorHandler(err, req, res, next) {
  if (err instanceof AppError) return res.status(err.status).json({ erro: err.message });
  if (err.type === 'entity.parse.failed') return res.status(400).json({ erro: 'JSON inválido' });
  logger.error('Erro não tratado', err); // detalhe só no log
  return res.status(500).json({ erro: 'Erro interno do servidor' });
}

const notFound = (req, res) => res.status(404).json({ erro: 'Rota não encontrada' });

module.exports = { errorHandler, notFound };
