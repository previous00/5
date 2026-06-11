from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    plans = db.relationship('TrainingPlan', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    records = db.relationship('TrainingRecord', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False, index=True)
    description = db.Column(db.Text)
    duration_minutes = db.Column(db.Integer, default=30)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    plan_items = db.relationship('PlanItem', backref='course', lazy='dynamic')
    records = db.relationship('TrainingRecord', backref='course', lazy='dynamic')

    CATEGORIES = ['力量训练', '有氧运动', '柔韧性', 'HIIT', '其他']


class TrainingPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship('PlanItem', backref='plan', lazy='dynamic', cascade='all, delete-orphan')


class PlanItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('training_plan.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)  # 1=Monday ... 7=Sunday
    order = db.Column(db.Integer, default=0)

    DAY_NAMES = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']


class TrainingRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('training_plan.id'), nullable=True)
    training_date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), nullable=False, default='completed')  # completed, partial, skipped
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    STATUS_CHOICES = [('completed', '已完成'), ('partial', '部分完成'), ('skipped', '已跳过')]
