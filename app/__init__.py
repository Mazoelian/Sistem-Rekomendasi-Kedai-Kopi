import os
from dotenv import load_dotenv
from flask import Flask
from config import Config
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')
db = SQLAlchemy(app)
migrate = Migrate(app, db)

from app.model import user, coffeeshop, review, keyword, perhitungan
from app import routes


