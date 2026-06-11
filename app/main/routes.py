from datetime import date
from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.main import bp
from app.main.forms import TrainingPlanForm, PlanItemForm, TrainingRecordForm
from app.models import TrainingPlan, PlanItem, TrainingRecord, Course


@bp.route('/')
@login_required
def dashboard():
    today_records = TrainingRecord.query.filter_by(
        user_id=current_user.id, training_date=date.today()
    ).all()
    plans_count = current_user.plans.count()
    total_records = current_user.records.count()
    return render_template('main/dashboard.html',
                           today_records=today_records,
                           plans_count=plans_count,
                           total_records=total_records)


@bp.route('/plans')
@login_required
def plans():
    plans = current_user.plans.order_by(TrainingPlan.created_at.desc()).all()
    return render_template('main/plans.html', plans=plans)


@bp.route('/plans/create', methods=['GET', 'POST'])
@login_required
def create_plan():
    form = TrainingPlanForm()
    if form.validate_on_submit():
        plan = TrainingPlan(name=form.name.data, description=form.description.data, user_id=current_user.id)
        db.session.add(plan)
        db.session.commit()
        flash('训练计划创建成功', 'success')
        return redirect(url_for('main.plan_detail', plan_id=plan.id))
    return render_template('main/plan_form.html', form=form, title='创建训练计划')


@bp.route('/plans/<int:plan_id>')
@login_required
def plan_detail(plan_id):
    plan = TrainingPlan.query.filter_by(id=plan_id, user_id=current_user.id).first_or_404()
    items = plan.items.order_by(PlanItem.day_of_week, PlanItem.order).all()
    form = PlanItemForm()
    return render_template('main/plan_detail.html', plan=plan, items=items, form=form)


@bp.route('/plans/<int:plan_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_plan(plan_id):
    plan = TrainingPlan.query.filter_by(id=plan_id, user_id=current_user.id).first_or_404()
    form = TrainingPlanForm(obj=plan)
    if form.validate_on_submit():
        plan.name = form.name.data
        plan.description = form.description.data
        db.session.commit()
        flash('训练计划已更新', 'success')
        return redirect(url_for('main.plan_detail', plan_id=plan.id))
    return render_template('main/plan_form.html', form=form, title='编辑训练计划')


@bp.route('/plans/<int:plan_id>/delete', methods=['POST'])
@login_required
def delete_plan(plan_id):
    plan = TrainingPlan.query.filter_by(id=plan_id, user_id=current_user.id).first_or_404()
    db.session.delete(plan)
    db.session.commit()
    flash('训练计划已删除', 'success')
    return redirect(url_for('main.plans'))


@bp.route('/plans/<int:plan_id>/add_item', methods=['POST'])
@login_required
def add_plan_item(plan_id):
    plan = TrainingPlan.query.filter_by(id=plan_id, user_id=current_user.id).first_or_404()
    form = PlanItemForm()
    if form.validate_on_submit():
        item = PlanItem(plan_id=plan.id, course_id=form.course_id.data, day_of_week=form.day_of_week.data)
        db.session.add(item)
        db.session.commit()
        flash('课程已添加到计划', 'success')
    return redirect(url_for('main.plan_detail', plan_id=plan.id))


@bp.route('/plans/<int:plan_id>/remove_item/<int:item_id>', methods=['POST'])
@login_required
def remove_plan_item(plan_id, item_id):
    plan = TrainingPlan.query.filter_by(id=plan_id, user_id=current_user.id).first_or_404()
    item = PlanItem.query.filter_by(id=item_id, plan_id=plan.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    flash('课程已从计划中移除', 'success')
    return redirect(url_for('main.plan_detail', plan_id=plan.id))


@bp.route('/records/add', methods=['GET', 'POST'])
@login_required
def add_record():
    form = TrainingRecordForm(current_user)
    if form.validate_on_submit():
        record = TrainingRecord(
            user_id=current_user.id,
            course_id=form.course_id.data,
            plan_id=form.plan_id.data or None,
            training_date=form.training_date.data,
            duration_minutes=form.duration_minutes.data,
            status=form.status.data,
            notes=form.notes.data
        )
        db.session.add(record)
        db.session.commit()
        flash('训练记录已保存', 'success')
        return redirect(url_for('main.history'))
    if not form.training_date.data:
        form.training_date.data = date.today()
    return render_template('main/record_form.html', form=form)


@bp.route('/records/<int:record_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_record(record_id):
    record = TrainingRecord.query.filter_by(id=record_id, user_id=current_user.id).first_or_404()
    form = TrainingRecordForm(current_user, obj=record)
    if form.validate_on_submit():
        record.course_id = form.course_id.data
        record.plan_id = form.plan_id.data or None
        record.training_date = form.training_date.data
        record.duration_minutes = form.duration_minutes.data
        record.status = form.status.data
        record.notes = form.notes.data
        db.session.commit()
        flash('训练记录已更新', 'success')
        return redirect(url_for('main.history'))
    return render_template('main/record_form.html', form=form)


@bp.route('/records/<int:record_id>/delete', methods=['POST'])
@login_required
def delete_record(record_id):
    record = TrainingRecord.query.filter_by(id=record_id, user_id=current_user.id).first_or_404()
    db.session.delete(record)
    db.session.commit()
    flash('训练记录已删除', 'success')
    return redirect(url_for('main.history'))


@bp.route('/history')
@login_required
def history():
    page = request.args.get('page', 1, type=int)
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')

    if date_from and date_to and date_to < date_from:
        flash('结束日期不能早于开始日期，请重新选择', 'danger')
        return render_template('main/history.html', pagination=None,
                               date_from=date_from, date_to=date_to)

    query = TrainingRecord.query.filter_by(user_id=current_user.id)

    if date_from:
        query = query.filter(TrainingRecord.training_date >= date_from)
    if date_to:
        query = query.filter(TrainingRecord.training_date <= date_to)

    pagination = query.order_by(TrainingRecord.training_date.desc()).paginate(
        page=page, per_page=current_app.config['RECORDS_PER_PAGE'], error_out=False
    )
    return render_template('main/history.html', pagination=pagination,
                           date_from=date_from, date_to=date_to)
