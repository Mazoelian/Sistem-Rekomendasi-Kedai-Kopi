from app import db
from datetime import datetime

class Coffeeshop(db.Model):
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    nama_kedai = db.Column(db.String(250), nullable=False)
    alamat = db.Column(db.String(250),  nullable=False)
    foto_kedai = db.Column(db.String(250), nullable=False)
    link_kedai = db.Column(db.String(250), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    reviews = db.relationship("Review", backref="coffeeshop", lazy=True)
    perhitungans = db.relationship("Perhitungan", backref="coffeeshop", lazy=True)
    def __repr__(self):
        return "<Coffeeshop {}>".format(self.nama_kedai)