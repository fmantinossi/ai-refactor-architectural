const express = require('express');
const { requireAdmin } = require('../middlewares/auth');

// Encaminha erros de handlers async para o error handler do Express.
const wrap = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

const createRouter = ({ checkoutController, reportController, userController }) => {
  const router = express.Router();
  router.post('/checkout', wrap(checkoutController));
  router.get('/admin/financial-report', requireAdmin, wrap(reportController.financialReport));
  router.delete('/users/:id', requireAdmin, wrap(userController.deleteUser));
  return router;
};

module.exports = { createRouter };
