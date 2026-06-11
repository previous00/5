from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, IntegerField, DateField, SubmitField
from wtforms.validators import DataRequired, Optional, NumberRange
from app.models import Course, TrainingRecord, PlanItem


class TrainingPlanForm(FlaskForm):
    name = StringField('计划名称', validators=[DataRequired()])
    description = TextAreaField('描述', validators=[Optional()])
    submit = SubmitField('保存')


class PlanItemForm(FlaskForm):
    course_id = SelectField('课程', coerce=int, validators=[DataRequired()])
    day_of_week = SelectField('星期', coerce=int, validators=[DataRequired()],
                              choices=[(i, name) for i, name in enumerate(PlanItem.DAY_NAMES, 1)])
    submit = SubmitField('添加')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.course_id.choices = [(c.id, c.name) for c in Course.query.order_by(Course.name).all()]


class TrainingRecordForm(FlaskForm):
    course_id = SelectField('训练项目', coerce=int, validators=[DataRequired()])
    plan_id = SelectField('关联计划', coerce=int, validators=[Optional()])
    training_date = DateField('训练日期', validators=[DataRequired()])
    duration_minutes = IntegerField('训练时长(分钟)', validators=[DataRequired(), NumberRange(min=1)])
    status = SelectField('完成情况', validators=[DataRequired()],
                         choices=TrainingRecord.STATUS_CHOICES)
    notes = TextAreaField('备注', validators=[Optional()])
    submit = SubmitField('保存')

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.course_id.choices = [(c.id, c.name) for c in Course.query.order_by(Course.name).all()]
        plans = [(0, '无')] + [(p.id, p.name) for p in user.plans.all()]
        self.plan_id.choices = plans
