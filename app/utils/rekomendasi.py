from app.model.perhitungan import Perhitungan
from app.model.keyword import Keyword
from app.model.coffeeshop import Coffeeshop
import numpy as np
import math

def hitung_rekomendasi(selected_keywords):
    if not selected_keywords:
        return []

    # Ambil semua keyword dan buat index
    all_keywords = Keyword.query.order_by(Keyword.id).all()
    keyword_to_index = {k.keyword: i for i, k in enumerate(all_keywords)}
    vector_len = len(all_keywords)

    # === Ambil semua data
    all_perhitungan = Perhitungan.query.all()
    all_kedai = Coffeeshop.query.all()
    N = len(all_kedai)

    # === Hitung DF (Document Frequency) untuk IDF
    df_count = {k: 0 for k in selected_keywords}
    for kedai in all_kedai:
        per_kedai_keywords = [
            p.keyword.keyword
            for p in all_perhitungan
            if p.coffeeshop_id == kedai.id and (p.frekuensi or 0) > 0
        ]
        for k in selected_keywords:
            if k in per_kedai_keywords:
                df_count[k] += 1

    # === Hitung IDF
    idf_dict = {}
    for k in selected_keywords:
        n_t = df_count[k]
        idf_dict[k] = round(math.log(N / n_t), 4) if n_t > 0 else 0.0

    # === Buat Query Vector (TF × IDF)
    tf_query_value = 1 / len(selected_keywords)
    query_vector = np.zeros(vector_len)
    for keyword in selected_keywords:
        idx = keyword_to_index.get(keyword)
        if idx is not None:
            query_vector[idx] = tf_query_value * idf_dict[keyword]

    # Panjang vektor query
    total_q = np.sum(query_vector ** 2)
    akar_q = math.sqrt(total_q)

    # === Buat Dokumen Vector dari TF-IDF database
    kedai_vectors = {}
    vektor_panjang_dok = {}

    for p in all_perhitungan:
        kedai_vectors.setdefault(p.coffeeshop_id, np.zeros(vector_len))
        keyword_idx = keyword_to_index.get(p.keyword.keyword)
        if keyword_idx is not None:
            kedai_vectors[p.coffeeshop_id][keyword_idx] = p.bobot_tfidf or 0

    for kedai_id, vec in kedai_vectors.items():
        total = 0
        for keyword in selected_keywords:
            idx = keyword_to_index.get(keyword)
            if idx is not None:
                total += vec[idx] ** 2
        vektor_panjang_dok[kedai_id] = math.sqrt(total)

    # === Hitung Cosine Similarity
    results = []
    for kedai_id, vec in kedai_vectors.items():
        dot_product = 0
        for keyword in selected_keywords:
            idx = keyword_to_index.get(keyword)
            if idx is not None:
                dot_product += query_vector[idx] * vec[idx]

        akar_d = vektor_panjang_dok.get(kedai_id, 0)

        if akar_q > 0 and akar_d > 0:
            similarity = dot_product / (akar_q * akar_d)
        else:
            similarity = 0.0

        similarity_percent = round(similarity * 100, 2)
        
        kedai = Coffeeshop.query.get(kedai_id)

        perhitungan_kedai = [p for p in all_perhitungan if p.coffeeshop_id == kedai_id]
        kedai_keywords = [p.keyword.keyword for p in perhitungan_kedai]
        kata_cocok = list(set(selected_keywords) & set(kedai_keywords))

        frekuensi_kata = {}
        for p in perhitungan_kedai:
            keyword = p.keyword.keyword
            if keyword in selected_keywords:
                frekuensi_kata[keyword] = frekuensi_kata.get(keyword, 0) + (p.frekuensi or 0)

        results.append({
            'id': kedai.id,
            'nama_kedai': kedai.nama_kedai,
            'foto_kedai': kedai.foto_kedai,
            'link_kedai': kedai.link_kedai,
            'similarity': similarity_percent,
            'kata_cocok': kata_cocok,
            'frekuensi_kata': frekuensi_kata
        })

    return sorted(results, key=lambda x: x['similarity'], reverse=True)[:5]
