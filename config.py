import os

class Config:
    SECRET_KEY = os.urandom(24)
    SQLALCHEMY_DATABASE_URI = 'sqlite:///repair_service.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
