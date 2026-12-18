// Gateway de pagamento simulado, isolado do controller.
const config = require('../config');
const logger = require('../utils/logger');

function charge(card, amount) {
  logger.info(`Processando pagamento de ${amount} no cartão ${logger.maskCard(card)}`);
  const approved = String(card).startsWith(config.approvedCardPrefix);
  return approved ? config.paymentStatus.paid : config.paymentStatus.denied;
}

module.exports = { charge };
