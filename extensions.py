"""Các đối tượng mở rộng dùng chung của ứng dụng Flask."""

from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

# Khởi tạo độc lập, sau đó liên kết với Flask app bằng init_app().
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
