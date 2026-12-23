// Model recebe a conexão por injeção (não importa o módulo de database).
const createUserModel = (db) => ({
  findByEmail: (email) => db.get('SELECT id, pass FROM users WHERE email = ?', [email]),
  // `executor` permite participar de uma transação aberta; por padrão usa a conexão injetada.
  create: async (name, email, passwordHash, executor = db) =>
    (await executor.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash])).lastID,
  // Remove o usuário e seus dados dependentes na mesma transação (sem órfãos).
  deleteWithDependents: (id) => db.runInTransaction(async (tx) => {
    await tx.run('DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [id]);
    await tx.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
    await tx.run('DELETE FROM users WHERE id = ?', [id]);
  }),
});

module.exports = { createUserModel };
