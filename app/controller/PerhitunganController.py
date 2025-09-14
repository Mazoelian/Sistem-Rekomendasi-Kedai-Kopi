from flask import request, redirect, url_for, flash, render_template
from app.model.review import Review
from app.model.keyword import Keyword
from app.model.perhitungan import Perhitungan
from app.utils.preprocessing import full_clean
from app import db
from sklearn.feature_extraction.text import TfidfVectorizer

def proses_hitung_tfidf():
    try:
        flash("🔍 Memulai proses perhitungan...", "info")
        print("🟡 Start proses_hitung_tfidf")

        # Ambil semua review dari DB
        kedai_reviews = {}
        reviews = Review.query.all()
        print(f"📥 Total review ditemukan: {len(reviews)}")

        for r in reviews:
            kedai_reviews.setdefault(r.coffeeshop_id, []).append(r.review_text)

        if not kedai_reviews:
            flash("❌ Tidak ada data review untuk dihitung.", "danger")
            print("❌ Tidak ada data review.")
            return redirect(url_for('keywords'))

        # Gabungkan dan preprocessing teks per kedai
        kedai_corpus = {}
        for kedai_id, texts in kedai_reviews.items():
            combined = " ".join(texts)
            cleaned = full_clean(combined)
            kedai_corpus[kedai_id] = cleaned

        cleaned_docs = list(kedai_corpus.values())
        doc_ids = list(kedai_corpus.keys())

        print(f"📊 Total dokumen setelah preprocessing: {len(cleaned_docs)}")
        flash(f"✅ Jumlah dokumen yang diproses: {len(cleaned_docs)}", "info")

        if all(not doc.strip() for doc in cleaned_docs):
            flash("❌ Semua dokumen kosong setelah dibersihkan.", "danger")
            print("❌ Semua dokumen kosong.")
            return redirect(url_for('keywords'))

        # Hitung TF-IDF
        vectorizer = TfidfVectorizer(max_df=0.8, min_df=2, sublinear_tf=True)
        tfidf_matrix = vectorizer.fit_transform(cleaned_docs)
        feature_names = vectorizer.get_feature_names_out()
        idf_values = dict(zip(feature_names, vectorizer.idf_))

        print(f"📝 Kata kunci ditemukan: {len(feature_names)}")
        flash(f"✅ Jumlah kata kunci ditemukan: {len(feature_names)}", "info")

        # Hapus perhitungan sebelumnya
        deleted = Perhitungan.query.delete()
        db.session.commit()
        print(f"🧹 Perhitungan lama dihapus: {deleted} baris")

        # Tambahkan keyword baru ke tabel Keyword jika belum ada
        inserted_keywords = 0
        for keyword in feature_names:
            if not Keyword.query.filter_by(keyword=keyword).first():
                db.session.add(Keyword(keyword=keyword))
                inserted_keywords += 1
        db.session.commit()
        print(f"🟢 Keyword baru disimpan: {inserted_keywords}")

        keyword_map = {k.keyword: k.id for k in Keyword.query.all()}
        print(f"🗺️ keyword_map dibentuk. Total keyword di DB: {len(keyword_map)}")

        # Simpan hasil perhitungan ke tabel Perhitungan
        inserted_count = 0
        for i, kedai_id in enumerate(doc_ids):
            row = tfidf_matrix.getrow(i)
            for j in row.nonzero()[1]:
                kata = feature_names[j]
                tfidf_score = row[0, j]
                tf = tfidf_score / idf_values[kata]
                idf = idf_values[kata]
                keyword_id = keyword_map.get(kata)
                if keyword_id:
                    db.session.add(Perhitungan(
                        coffeeshop_id=kedai_id,
                        keyword_id=keyword_id,
                        tf=tf,
                        idf=idf,
                        bobot_tfidf=tfidf_score
                    ))
                    inserted_count += 1
                else:
                    print(f"⚠️ Keyword '{kata}' tidak ditemukan di keyword_map")
                    
        db.session.commit()
        print(f"✅ Total perhitungan disimpan: {inserted_count}")
        flash(f"✅ TF-IDF berhasil dihitung dan disimpan untuk {inserted_count} data.", "success")

    except Exception as e:
        db.session.rollback()
        error_msg = f"Gagal menghitung TF-IDF: {str(e)}"
        print("❌ ERROR:", error_msg)
        flash(f"❌ {error_msg}", "danger")

    print("🟢 proses_hitung_tfidf selesai")
    return redirect(url_for('keywords'))

def deletePerhitungan():
    try:
        Perhitungan.query.delete()
        db.session.commit()
        flash('Perhitungan TF-IDF berhasil dihapus.', 'success')
    except Exception as e:
        flash(f'Terjadi kesalahan saat menghapus TF-IDF: {str(e)}', 'danger')
    return redirect(url_for('keywords'))
