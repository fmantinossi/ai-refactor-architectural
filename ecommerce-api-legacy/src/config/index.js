// Configuração central. Segredos vêm de variáveis de ambiente.
module.exports = {
  port: Number(process.env.PORT || 3000),
  dbPath: process.env.DB_PATH || ':memory:',
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
  // Rotas administrativas só funcionam quando um token é configurado.
  adminToken: process.env.ADMIN_TOKEN || '',
  // Regra de pagamento simulada: cartões que começam com este prefixo são aprovados.
  approvedCardPrefix: '4',
  paymentStatus: { paid: 'PAID', denied: 'DENIED' },
};
