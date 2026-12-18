// Cache em memória com interface (o Map não é exportado).
const store = new Map();

module.exports = {
  set: (key, value) => { store.set(key, value); },
  get: (key) => store.get(key),
};
