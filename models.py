from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from datetime import datetime

class User:
    def __init__(self, username, email, password):
        self.username = username
        self.email = email
        self.password = password
        self.created_at = datetime.utcnow()
    
    def to_dict(self):
        return {
            "username": self.username,
            "email": self.email,
            "password": self.password,
            "created_at": self.created_at
        }

class Order:
    def __init__(self, user_id, amount, status="pending"):
        self.user_id = user_id
        self.amount = amount
        self.status = status
        self.created_at = datetime.utcnow()
    
    def to_dict(self):
        return {
            "user_id": self.user_id,
            "amount": self.amount,
            "status": self.status,
            "created_at": self.created_at
        }