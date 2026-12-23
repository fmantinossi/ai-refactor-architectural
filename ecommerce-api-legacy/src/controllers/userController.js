// Models injetados pelo composition root; o SQL fica no userModel.
const createUserController = ({ models }) => ({
  async deleteUser(req, res) {
    await models.user.deleteWithDependents(Number(req.params.id));
    res.status(200).json({ msg: 'Usuário deletado junto com suas matrículas e pagamentos' });
  },
});

module.exports = { createUserController };
