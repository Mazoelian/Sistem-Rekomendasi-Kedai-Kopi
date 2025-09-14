from app import db
from datetime import datetime

class Review(db.Model):
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    coffeeshop_id = db.Column(db.BigInteger, db.ForeignKey('coffeeshop.id'), nullable=False)
    review_text = db.Column(db.Text, nullable=False)
    cleaned_text = db.Column(db.Text) 
    jumlah_kata = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
    def __repr__(self):
        return f"<Review {self.review_text[:30]}>"