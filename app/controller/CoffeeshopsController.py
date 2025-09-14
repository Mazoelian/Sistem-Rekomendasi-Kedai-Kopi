from app.model.coffeeshop import Coffeeshop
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
    
def saveKedai():
    try:
        nama_kedai = request.form.get('nama_kedai')
        alamat = request.form.get('alamat')
        link_kedai = request.form.get('link_kedai')
        
        # Validasi file gambar
        file = request.files.get('foto_kedai')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\', '/')
            file.save(filepath)
            print(f"File saved at: {filepath}")
        else:
            print("Invalid file format or no file uploaded")
            filepath = None

        # Tambah kedai
        coffeeshop = Coffeeshop(
            nama_kedai=nama_kedai,
            alamat=alamat,
            link_kedai=link_kedai,
            foto_kedai=filepath
        )
        db.session.add(coffeeshop)
        db.session.commit()
        flash('Kedai kopi berhasil ditambahkan!', 'success')
    except Exception as e:
        flash(f'Gagal menyimpan kedai kopi: {str(e)}', 'danger')
    return redirect(url_for('coffeeshops'))


def updateKedai(id):
    coffeeshop = Coffeeshop.query.get_or_404(id)
    try:
        # Perbarui data dari form
        coffeeshop.nama_kedai = request.form.get('nama_kedai')
        coffeeshop.alamat = request.form.get('alamat')
        coffeeshop.link_kedai = request.form.get('link_kedai')

        # Update gambar jika ada file baru
        file = request.files.get('foto_kedai')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename).replace('\\', '/')
            file.save(filepath)
            coffeeshop.foto_kedai = filepath

        db.session.commit()
        flash('Kedai kopi berhasil diperbarui!', 'success')
    except Exception as e:
        flash(f'Gagal memperbarui kedai kopi: {str(e)}', 'danger')
    return redirect(url_for('coffeeshops'))


def deleteKedai(id):
    coffeeshop = Coffeeshop.query.get_or_404(id)
    try:
        # Hapus file gambar jika ada
        if coffeeshop.foto_kedai and os.path.exists(coffeeshop.foto_kedai):
            os.remove(coffeeshop.foto_kedai)
        db.session.delete(coffeeshop)
        db.session.commit()
        flash('Kedai kopi berhasil dihapus!', 'success')
    except Exception as e:
        flash(f'Gagal menghapus kedai kopi: {str(e)}', 'danger')
    return redirect(url_for('coffeeshops'))