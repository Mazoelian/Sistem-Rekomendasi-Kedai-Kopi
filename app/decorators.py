from flask import session, redirect, url_for, flash
from app.model.user import User
from functools import wraps

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Silakan login terlebih dahulu untuk mengakses halaman ini.', 'danger')
            return redirect(url_for('masuk'))  # Ganti dengan nama fungsi/route login kamu
        return f(*args, **kwargs)
    return decorated_function