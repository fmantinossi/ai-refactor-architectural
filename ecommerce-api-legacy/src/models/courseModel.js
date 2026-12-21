// Model recebe a conexão por injeção (não importa o módulo de database).
const createCourseModel = (db) => ({
  findActiveById: (id) => db.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]),
});

module.exports = { createCourseModel };
