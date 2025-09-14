from app import db
from datetime import datetime

class Perhitungan(db.Model):    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    coffeeshop_id = db.Column(db.BigInteger, db.ForeignKey('coffeeshop.id'), nullable=False)
    keyword_id = db.Column(db.BigInteger, db.ForeignKey('keyword.id'), nullable=False)
    tf = db.Column(db.Float, nullable=False)
    idf = db.Column(db.Float, nullable=False)
    bobot_tfidf = db.Column(db.Float, nullable=False)
    frekuensi = db.Column(db.BigInteger)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Perhitungan Kedai={self.coffeeshop_id} Keyword={self.keyword_id} TFIDF={self.bobot_tfidf}>"