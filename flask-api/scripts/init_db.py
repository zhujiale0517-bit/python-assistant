"""手动初始化数据库 - 建表 + 种子数据"""
import sys
import os

# 将 flask-api 目录加入 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from extensions import db
from db_init import init_db

print("正在初始化数据库...")
app = create_app()

with app.app_context():
    db.drop_all()   # 清空所有表（谨慎！）
    init_db()
    print("数据库初始化完成！")
    print("  - 演示账号: admin / 123456")
