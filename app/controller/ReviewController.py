from app.model.review import Review 
from app.model.coffeeshop import Coffeeshop 
import pandas as pd
from app import app, db
from flask import request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from app.utils.preprocessing import full_clean
import os
from datetime import datetime  

def importReviews():
    try:
        file = request.files.get('excel_file')
        if not file:
            flash('File tidak ditemukan.', 'danger')
            return redirect(url_for('review'))

        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1].lower()

        if ext not in ['.xlsx', '.csv']:
            flash('Format file tidak didukung. Harus .xlsx atau .csv', 'danger')
            return redirect(url_for('review'))

        # Baca file
        if ext == '.xlsx':
            df = pd.read_excel(file)
        else:
            df = pd.read_csv(file, delimiter=';')  # gunakan delimiter jika CSV pakai ';'

        # Validasi kolom
        if 'coffeeshop_id' not in df.columns and 'coffeeshop_nama' not in df.columns:
            flash('Kolom "coffeeshop_id" atau "coffeeshop_nama" wajib ada di file.', 'danger')
            return redirect(url_for('review'))

        if 'review_text' not in df.columns:
            flash('Kolom "review_text" wajib ada di file.', 'danger')
            return redirect(url_for('review'))

        inserted = 0
        for index, row in df.iterrows():
            review_text = str(row['review_text']).strip()
            if not review_text:
                continue

            if 'coffeeshop_id' in df.columns:
                coffeeshop_id = int(row['coffeeshop_id'])
            else:
                nama_kedai = str(row['coffeeshop_nama']).strip()
                kedai = Coffeeshop.query.filter(Coffeeshop.nama_kedai.ilike(f"%{nama_kedai}%")).first()
                if not kedai:
                    continue
                coffeeshop_id = kedai.id
                
            cleaned_text = full_clean(review_text)

            review = Review(
                coffeeshop_id=coffeeshop_id,
                review_text=review_text,
                cleaned_text=full_clean(review_text),
                jumlah_kata=len(cleaned_text.split())
            )
            db.session.add(review)
            inserted += 1

        db.session.commit()
        flash(f'Import review berhasil: {inserted} data masuk.', 'success')

    except Exception as e:
        db.session.rollback()
        flash(f'Terjadi kesalahan saat import: {str(e)}', 'danger')

    return redirect(url_for('review'))

def deleteReview():
    try:
        Review.query.delete()
        db.session.commit()
        flash('Dataset berhasil dihapus.', 'success')
    except Exception as e:
        flash(f'Terjadi kesalahan saat menghapus dataset: {str(e)}', 'danger')
    return redirect(url_for('review'))
