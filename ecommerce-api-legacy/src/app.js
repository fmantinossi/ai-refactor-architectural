// Composition root: monta middlewares, rotas e inicializa o banco.
const express = require('express');
const config = require('./config');
const database = require('./database');
const passwordService = require('./services/passwordService');
const routes = require('./routes');
const { errorHandler, notFound } = require('./middlewares/errorHandler');
const logger = require('./utils/logger');

const app = express();
app.use(express.json());
app.use('/api', routes);
app.use(notFound);
app.use(errorHandler);

async function start() {
  await database.initSchema(passwordService.hashPassword);
  app.listen(config.port, () => logger.info(`LMS API rodando na porta ${config.port}`));
}

if (require.main === module) {
  start().catch((err) => { logger.error('Falha ao iniciar', err); process.exit(1); });
}

module.exports = app;
