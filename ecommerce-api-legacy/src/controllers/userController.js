// Conexão injetada pelo composition root.
const createUserController = ({ db }) => ({
  // Remove o usuário e seus dados dependentes na mesma transação (sem órfãos).
  async deleteUser(req, res) {
    const id = Number(req.params.id);
    await db.runInTransaction(async (tx) => {
      await tx.run('DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [id]);
      await tx.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
      await tx.run('DELETE FROM users WHERE id = ?', [id]);
    });
    res.status(200).json({ msg: 'Usuário deletado junto com suas matrículas e pagamentos' });
  },
});

module.exports = { createUserController };
