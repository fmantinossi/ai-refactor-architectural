const express = require('express');
const checkoutController = require('../controllers/checkoutController');
const reportController = require('../controllers/reportController');
const userController = require('../controllers/userController');
const { requireAdmin } = require('../middlewares/auth');

// Encaminha erros de handlers async para o error handler do Express.
const wrap = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

const router = express.Router();
router.post('/checkout', wrap(checkoutController.checkout));
router.get('/admin/financial-report', requireAdmin, wrap(reportController.financialReport));
router.delete('/users/:id', requireAdmin, wrap(userController.deleteUser));

module.exports = router;
