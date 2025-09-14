from app import app
from app import db
from flask import render_template
from flask import request, jsonify, session, flash
from app.model.user import User
from app.model.coffeeshop import Coffeeshop
from app.model.review import Review
from app.model.keyword import Keyword
from app.model.perhitungan import Perhitungan
from app.controller import UserController, CoffeeshopsController, ReviewController, PerhitunganController
from app.controller.PerhitunganController import proses_hitung_tfidf
from app.utils.rekomendasi import hitung_rekomendasi
from app.decorators import login_required
from sqlalchemy.orm import joinedload
from collections import Counter, defaultdict
import re
import math

@app.route('/')
def index():
    subquery = (
        db.session.query(
            Perhitungan.keyword_id,
            db.func.max(Perhitungan.bobot_tfidf).label('max_score')
        )
        .group_by(Perhitungan.keyword_id)
        .subquery()
    )

    top_keywords = (
        db.session.query(Keyword)
        .join(subquery, Keyword.id == subquery.c.keyword_id)
        .order_by(subquery.c.max_score.desc())
        .limit(20)
        .all()
    )
    return render_template('index.html', keywords=top_keywords)

# Login Admin
@app.route('/admin') 
@login_required # Hanya admin yang bisa mengakses halaman ini
def admin():
    total_users = User.query.count()
    total_keywords = min(20,Keyword.query.count())
    total_coffeeshops = Coffeeshop.query.count()
    return render_template('admin/dashboard.html', total_users=total_users, total_keywords=total_keywords, total_coffeeshops=total_coffeeshops) 

@app.route('/admin/daftar', methods=['GET','POST'])
def daftar():
    if request.method == 'POST':
        return UserController.buatAkun()
    else:
        return render_template('admin/daftar.html')
    
@app.route('/admin/masuk', methods=['GET','POST'])
def masuk():
    if request.method == 'POST':
        return UserController.masuk()
    else:
        return render_template('admin/masuk.html')
    
@app.route('/logout')
def logout():
    return UserController.logout()

# Untuk Pengguna
@app.route('/admin/pengguna')
def pengguna():
    users = User.query.all()
    return render_template('admin/pengguna.html', users=users)

@app.route('/admin/pengguna/add', methods=['POST'])
def buatAkun():
    return UserController.buatAkun()

@app.route('/admin/pengguna/update/<int:id>', methods=['POST'])
def updateUser(id):
    return UserController.updateUser(id)

@app.route('/admin/deleteUser/<int:user_id>', methods=['POST'])
def deleteUser(user_id):
    return UserController.deleteUser(user_id)

# Untuk Kedai kopi
@app.route('/admin/coffeeshops')
def coffeeshops():
    coffeeshop = Coffeeshop.query.all()
    return render_template('admin/coffeeshops.html', coffeeshops=coffeeshop)

@app.route('/admin/coffeeshops/add', methods=['POST'])
def saveKedai():
    return CoffeeshopsController.saveKedai()

@app.route('/admin/coffeeshops/update/<int:id>', methods=['POST'])
def updateKedai(id):
    return CoffeeshopsController.updateKedai(id)

@app.route('/admin/coffeeshops/delete/<int:id>', methods=['POST'])
def deleteKedai(id):
    return CoffeeshopsController.deleteKedai(id)

@app.route('/admin/review')
def review():
    reviews = Review.query.all()
    return render_template('admin/review.html', reviews=reviews)

@app.route('/admin/review/import', methods=['GET', 'POST'])
def importReviews():
    return ReviewController.importReviews()

@app.route('/admin/review', methods=['POST'])
def deleteReview():
    return ReviewController.deleteReview()

@app.route('/admin/keywords')
def keywords():
    subquery = (
        db.session.query(
            Perhitungan.keyword_id,
            db.func.max(Perhitungan.bobot_tfidf).label('max_score')
        )
        .group_by(Perhitungan.keyword_id)
        .subquery()
    )

    perhitungans = (
        db.session.query(Perhitungan)
        .join(subquery, (Perhitungan.keyword_id == subquery.c.keyword_id) & 
                        (Perhitungan.bobot_tfidf == subquery.c.max_score))
        .join(Keyword)
        .order_by(Perhitungan.bobot_tfidf.desc())
        .limit(20)
        .all()
    )
    
    labels = [p.keyword.keyword for p in perhitungans]
    data = [round(p.bobot_tfidf, 5) for p in perhitungans]
    return render_template("admin/keywords.html", perhitungans=perhitungans, labels=labels, data=data)

@app.route('/admin/keywords/hitung', methods=['POST'])
def hitungTFIDF():
    return proses_hitung_tfidf()

@app.route('/rekomendasi', methods=['POST'])
def tampilkan_rekomendasi():
    selected_keywords = request.form.getlist("keywords")
    session['selected_keywords'] = selected_keywords

    if len(selected_keywords) > 5:
        flash("⚠️ Maksimal hanya boleh memilih 5 kata kunci.", "warning")
        selected_keywords = selected_keywords[:5]

    hasil_rekomendasi = hitung_rekomendasi(selected_keywords)

    # Ambil ulang top keywords dengan logika sama
    subquery = (
        db.session.query(
            Perhitungan.keyword_id,
            db.func.max(Perhitungan.bobot_tfidf).label('max_score')
        )
        .group_by(Perhitungan.keyword_id)
        .subquery()
    )

    keywords = (
        db.session.query(Keyword)
        .join(subquery, Keyword.id == subquery.c.keyword_id)
        .order_by(subquery.c.max_score.desc())
        .limit(20)
        .all()
    )

    return render_template(
        "index.html",
        rekomendasi=hasil_rekomendasi,
        keywords=keywords,
        selected_keywords=selected_keywords
    )

@app.route('/admin/keywords', methods=['POST'])
def deletePerhitungan():
    return PerhitunganController.deletePerhitungan()

@app.route('/isi-frekuensi')
def isi_frekuensi():
    # Ambil semua keyword
    all_keywords = {k.id: k.keyword for k in Keyword.query.all()}

    # Ambil semua review dan kelompokkan berdasarkan coffeeshop_id
    reviews_by_kedai = {}
    for review in Review.query.all():
        reviews_by_kedai.setdefault(review.coffeeshop_id, []).append(review.cleaned_text.lower())

    for kedai_id, review_list in reviews_by_kedai.items():
        # Gabungkan semua ulasan jadi satu teks
        combined_text = ' '.join(review_list)
        words = re.findall(r'\w+', combined_text)  # pisah kata
        counted = Counter(words)  # hitung frekuensi tiap kata

        # Update frekuensi di tabel Perhitungan
        perhitungan_items = Perhitungan.query.filter_by(coffeeshop_id=kedai_id).all()
        for p in perhitungan_items:
            keyword = all_keywords.get(p.keyword_id)
            if keyword:
                p.frekuensi = counted.get(keyword, 0)  # isi nilai frekuensinya

    db.session.commit()
    return 'Frekuensi berhasil diisi.'


@app.route('/perhitungan')
def perhitungan_manual():
    selected_keywords = session.get("selected_keywords", [])
    all_kedai = Coffeeshop.query.all()
    hasil_perhitungan = []
    tf_table = []
    idf_table = []
    tfidf_table = []

    # ===================== IDF untuk TF-IDF Query ========================
    df_count = {k: 0 for k in selected_keywords}
    N = len(all_kedai)

    for kedai in all_kedai:
        per_kedai_keywords = Perhitungan.query.filter_by(coffeeshop_id=kedai.id).all()
        keyword_ada = set()
        for p in per_kedai_keywords:
            if p.keyword.keyword in selected_keywords and (p.frekuensi or 0) > 0:
                keyword_ada.add(p.keyword.keyword)
        for k in keyword_ada:
            df_count[k] += 1

    idf_dict = {}
    for k in selected_keywords:
        n_t = df_count[k]
        idf_value = round(math.log(N / n_t), 4) if n_t > 0 else 0.0
        idf_dict[k] = idf_value
        idf_table.append({
            'keyword': k,
            'df': n_t,
            'idf': idf_value
        })

    tf_query_value = 1 / len(selected_keywords)
    query_tfidf = {k: round(tf_query_value * idf_dict[k], 4) for k in selected_keywords}

    # TF dan TF-IDF dari database
    for i, kedai in enumerate(all_kedai, start=1):
        perhitungan_kedai = Perhitungan.query.filter_by(coffeeshop_id=kedai.id).all()

        tf_row = {'no': i, 'nama_kedai': kedai.nama_kedai}
        tfidf_row = {'no': i, 'nama_kedai': kedai.nama_kedai}
        kata_cocok = []
        frekuensi_kata = {}

        for p in perhitungan_kedai:
            keyword = p.keyword.keyword
            if keyword in selected_keywords:
                tf_row[keyword] = round(p.tf or 0.0, 4)
                tfidf_row[keyword] = round(p.bobot_tfidf or 0.0, 4)
                kata_cocok.append(keyword)
                frekuensi_kata[keyword] = p.frekuensi or 0

        if kata_cocok:
            tf_table.append(tf_row)
            tfidf_table.append(tfidf_row)
            hasil_perhitungan.append({
                'no': i,
                'nama_kedai': kedai.nama_kedai,
                'kata_cocok': kata_cocok,
                'frekuensi_kata': frekuensi_kata
            })

    # Perhitungan Skalar
    skalar_table = []
    for row in tfidf_table:
        skor_total = 0
        skor_per_kata = {}

        for k in selected_keywords:
            tfidf_dok = row.get(k, 0.0)
            tfidf_q = query_tfidf.get(k, 0.0)
            skor = round(tfidf_dok * tfidf_q, 4)
            skor_per_kata[k] = skor
            skor_total += skor

        skalar_table.append({
            'no': row['no'],
            'nama_kedai': row['nama_kedai'],
            'skor': skor_per_kata,
            'total': round(skor_total, 4)
        })

    # ===================== Panjang Vektor Query ===========================
    panjang_per_kata_q = {}
    total_q = 0

    for k in selected_keywords:
        tfidf_q = query_tfidf[k]
        kuadrat = tfidf_q ** 2
        panjang_per_kata_q[k] = round(kuadrat, 4)
        total_q += kuadrat

    akar_q = round(math.sqrt(total_q), 4)

    panjang_vektor = [{
        'no': 'Q',
        'nama_kedai': 'Query',
        'panjang_per_kata': panjang_per_kata_q,
        'total': round(total_q, 4),
        'akar': akar_q
    }]

    # ===================== Panjang Vektor Setiap Kedai ====================
    for i, row in enumerate(tfidf_table, start=1):
        panjang_per_kata = {}
        total = 0

        for k in selected_keywords:
            tfidf_val = row.get(k, 0.0)
            kuadrat = tfidf_val ** 2
            panjang_per_kata[k] = round(kuadrat, 4)
            total += kuadrat

        panjang_vektor.append({
            'no': i,
            'nama_kedai': row['nama_kedai'],
            'panjang_per_kata': panjang_per_kata,
            'total': round(total, 4),
            'akar': round(math.sqrt(total), 4)
        })

    # Ranking berdasarkan cosine similarity
    ranking_table = []
    for row in skalar_table:
        nama = row['nama_kedai']
        total_skalar = row['total']
        dokumen_row = next((v for v in panjang_vektor if v['nama_kedai'] == nama), None)
        akar_dok = dokumen_row['akar'] if dokumen_row else 0

        if akar_q > 0 and akar_dok > 0:
            cosine = round(total_skalar / (akar_q * akar_dok), 4)
        else:
            cosine = 0.0

        ranking_table.append({
            'no': row['no'],
            'nama_kedai': nama,
            'skor_kemiripan': cosine
        })

    ranking_table.sort(key=lambda x: x['skor_kemiripan'], reverse=True)

    return render_template(
        "perhitungan.html",
        selected_keywords=selected_keywords,
        hasil=hasil_perhitungan,
        tf_table=tf_table,
        idf_table=idf_table,
        tfidf_table=tfidf_table,
        skalar_table=skalar_table,
        panjang_vektor=panjang_vektor,
        ranking_table=ranking_table,
        labels=[f"D{row['no']}" for row in ranking_table],
        data=[row['skor_kemiripan'] for row in ranking_table]
    )