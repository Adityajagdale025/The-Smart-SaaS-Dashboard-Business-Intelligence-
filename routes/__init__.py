# Routes package initialization
from flask import Blueprint

# Create blueprints
auth_bp = Blueprint('auth', __name__)
dashboard_bp = Blueprint('dashboard', __name__)

from . import auth, dashboard