from app.model.user import User
from app import app, db
from flask import request, session, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
import os
from datetime import datetime

UPLOAD_FOLDER = 'app/static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Pastikan folder uploads ada
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def buatAkun():
    if request.method == 'POST':
        try:
            # Ambil data dari form
            nama = request.form.get('nama')
            email = request.form.get('email')
            password = request.form.get('password')

            file = request.files.get('foto')
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\', '/')
                file.save(filepath)
                print(f"File saved at: {filepath}")
            else:
                print("Invalid file format or no file uploaded")
                filepath = None

            users = User(nama=nama, email=email, foto=filepath)
            users.setPassword(password)
            db.session.add(users)
            db.session.commit()

            flash('Registrasi berhasil! Silakan login.', 'success')
            return redirect(url_for('pengguna'))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Error saat registrasi: {str(e)}')
            flash('Terjadi kesalahan saat registrasi.', 'danger')
            return redirect(url_for('masuk'))

def masuk():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        # Perhatikan: password dibandingkan langsung karena tidak di-hash
        if user and user.checkPassword(password):
            session['user_id'] = user.id
            session['user_nama'] = user.nama
            session['user_email'] = user.email
            flash('Login berhasil!', 'success')
            return redirect(url_for('admin'))
        else:
            flash('Email atau password salah!', 'danger')
            return redirect(url_for('masuk'))

def logout():
    session.clear()
    flash('Anda telah berhasil logout.', 'success')
    return redirect(url_for('masuk'))

def deleteUser(user_id):
    try:
        user = User.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        flash('Pengguna berhasil dihapus.', 'success')
    except Exception as e:
        flash(f'Terjadi kesalahan saat menghapus pengguna: {str(e)}', 'danger')
    return redirect(url_for('pengguna'))


def updateUser(id):
    user = User.query.get_or_404(id)
    try:
        # Perbarui data dari form
        user.nama = request.form.get('nama')
        user.email = request.form.get('email')
        user.password = request.form.get('password')

        # Update gambar jika ada file baru
        file = request.files.get('foto')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\', '/')
            file.save(filepath)
            user.gambar = filepath

        db.session.commit()
        flash('Pengguna berhasil diperbarui!', 'success')
    except Exception as e:
        flash(f'Gagal memperbarui pengguna: {str(e)}', 'danger')
    return redirect(url_for('pengguna'))
