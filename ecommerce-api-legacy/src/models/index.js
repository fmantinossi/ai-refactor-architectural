// Monta todos os models a partir de UMA conexão injetada.
const { createCourseModel } = require('./courseModel');
const { createUserModel } = require('./userModel');
const { createEnrollmentModel } = require('./enrollmentModel');
const { createReportModel } = require('./reportModel');

const createModels = (db) => ({
  course: createCourseModel(db),
  user: createUserModel(db),
  enrollment: createEnrollmentModel(db),
  report: createReportModel(db),
});

module.exports = { createModels };
