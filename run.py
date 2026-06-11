from app import create_app, db
from app.models import User, Course

app = create_app()


def init_db():
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', email='admin@example.com', is_admin=True)
            admin.set_password('admin123')
            db.session.add(admin)

            sample_courses = [
                Course(name='深蹲', category='力量训练', description='杠铃深蹲，锻炼腿部和核心', duration_minutes=45),
                Course(name='卧推', category='力量训练', description='平板杠铃卧推，锻炼胸肌', duration_minutes=40),
                Course(name='硬拉', category='力量训练', description='传统硬拉，锻炼后链', duration_minutes=45),
                Course(name='跑步', category='有氧运动', description='中等强度跑步', duration_minutes=30),
                Course(name='动感单车', category='有氧运动', description='室内骑行训练', duration_minutes=45),
                Course(name='瑜伽', category='柔韧性', description='基础瑜伽拉伸', duration_minutes=60),
                Course(name='Tabata', category='HIIT', description='4分钟高强度间歇训练', duration_minutes=20),
                Course(name='波比跳', category='HIIT', description='全身性HIIT动作', duration_minutes=15),
            ]
            db.session.add_all(sample_courses)
            db.session.commit()
            print('数据库初始化完成：已创建管理员账号(admin/admin123)和示例课程')


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5002)
