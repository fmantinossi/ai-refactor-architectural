// Composition root: monta middlewares, rotas e inicializa o banco.
const express = require('express');
const config = require('./config');
const database = require('./database');
const passwordService = require('./services/passwordService');
const { createModels } = require('./models');
const { createCheckoutController } = require('./controllers/checkoutController');
const { createReportController } = require('./controllers/reportController');
const { createUserController } = require('./controllers/userController');
const { createRouter } = require('./routes');
const { errorHandler, notFound } = require('./middlewares/errorHandler');
const logger = require('./utils/logger');

// Único lugar que conhece a conexão concreta: cria os models com ela e injeta nos controllers.
function createApp(db = database) {
  const models = createModels(db);
  const router = createRouter({
    checkoutController: createCheckoutController({ db, models }),
    reportController: createReportController({ models }),
    userController: createUserController({ models }),
  });
  const instance = express();
  instance.use(express.json());
  instance.use('/api', router);
  instance.use(notFound);
  instance.use(errorHandler);
  return instance;
}

const app = createApp();

async function start() {
  await database.initSchema(passwordService.hashPassword);
  app.listen(config.port, () => logger.info(`LMS API rodando na porta ${config.port}`));
}

if (require.main === module) {
  start().catch((err) => { logger.error('Falha ao iniciar', err); process.exit(1); });
}

module.exports = app;
module.exports.createApp = createApp;
