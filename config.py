import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-inventory-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'mysql+pymysql://inventory_user:inventory_pass@localhost/inventory_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
