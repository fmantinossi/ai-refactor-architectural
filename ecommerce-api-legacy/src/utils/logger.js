// Logger simples com níveis; nunca registre cartão completo nem segredos.
const stamp = () => new Date().toISOString();
const maskCard = (card) => `****${String(card).slice(-4)}`;

module.exports = {
  info: (msg) => console.log(`[${stamp()}] INFO ${msg}`),
  error: (msg, err) => console.error(`[${stamp()}] ERROR ${msg}`, err ? err.stack || err : ''),
  maskCard,
};
