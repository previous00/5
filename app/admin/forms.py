from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Optional, NumberRange
from app.models import Course


class CourseForm(FlaskForm):
    name = StringField('课程名称', validators=[DataRequired()])
    category = SelectField('分类', validators=[DataRequired()],
                           choices=[(c, c) for c in Course.CATEGORIES])
    description = TextAreaField('描述', validators=[Optional()])
    duration_minutes = IntegerField('时长(分钟)', validators=[DataRequired(), NumberRange(min=1)], default=30)
    submit = SubmitField('保存')
