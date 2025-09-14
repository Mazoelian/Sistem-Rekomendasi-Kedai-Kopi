from app import db
from datetime import datetime

class Keyword(db.Model):
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    keyword = db.Column(db.String(250), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    perhitungans = db.relationship("Perhitungan", backref="keyword", lazy=True)
    
    def __repr__(self):
        
        return "<Keywords {}>".format(self.keyword)