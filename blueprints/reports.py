from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from models import Book, Student, Staff, BorrowRecord, Fine, Category, db
from sqlalchemy import func, desc

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/')
@login_required
def index():
    # Only admin can access reports
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
    return render_template('reports/index.html')

@reports_bp.route('/most-borrowed')
@login_required
def most_borrowed_books():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get most borrowed books
    most_borrowed = db.session.query(
        Book.title,
        Book.author,
        Book.unique_id,
        func.count(BorrowRecord.id).label('borrow_count')
    ).join(BorrowRecord).group_by(Book.id).order_by(desc('borrow_count')).limit(20).all()
    
    return render_template('reports/most_borrowed.html', books=most_borrowed)

@reports_bp.route('/active-students')
@login_required
def most_active_students():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get most active students
    active_students = db.session.query(
        Student.name,
        Student.identifier,
        func.count(BorrowRecord.id).label('borrow_count')
    ).join(BorrowRecord).group_by(Student.id).order_by(desc('borrow_count')).limit(20).all()
    
    return render_template('reports/active_students.html', students=active_students)

@reports_bp.route('/category-trends')
@login_required
def category_trends():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get borrowing trends by category
    category_stats = db.session.query(
        Category.name,
        func.count(BorrowRecord.id).label('borrow_count'),
        func.count(Book.id).label('total_books')
    ).join(Book).outerjoin(BorrowRecord).group_by(Category.id).all()
    
    # Include uncategorized books
    uncategorized_books = Book.query.filter_by(category_id=None).count()
    uncategorized_borrows = db.session.query(func.count(BorrowRecord.id)).join(Book).filter(Book.category_id.is_(None)).scalar()
    
    if uncategorized_books > 0:
        category_stats.append(('Uncategorized', uncategorized_borrows or 0, uncategorized_books))
    
    return render_template('reports/category_trends.html', categories=category_stats)

@reports_bp.route('/stock-status')
@login_required
def stock_status():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get stock information for all books
    books = Book.query.all()
    stock_data = []
    
    for book in books:
        stock_data.append({
            'title': book.title,
            'author': book.author,
            'unique_id': book.unique_id,
            'category': book.category_name,
            'total_copies': book.total_copies,
            'available_copies': book.available_copies,
            'borrowed_copies': book.total_copies - book.available_copies
        })
    
    return render_template('reports/stock_status.html', books=stock_data)

@reports_bp.route('/overdue-items')
@login_required
def overdue_items():
    # Get overdue items (students only have fines)
    overdue_borrows = BorrowRecord.query.filter(
        BorrowRecord.returned_at.is_(None),
        BorrowRecord.due_date < func.now()
    ).all()
    
    return render_template('reports/overdue_items.html', overdue_borrows=overdue_borrows)

@reports_bp.route('/staff-borrows')
@login_required
def staff_borrows():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Get all staff borrow records
    staff_borrows = BorrowRecord.query.filter(BorrowRecord.staff_id.isnot(None)).order_by(BorrowRecord.borrowed_at.desc()).all()
    
    return render_template('reports/staff_borrows.html', staff_borrows=staff_borrows)