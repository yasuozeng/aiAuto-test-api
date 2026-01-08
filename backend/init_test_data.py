"""
初始化测试数据
创建测试用户账号
"""
import sys
from pathlib import Path

# 添加项目路径到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.core.database import Base, engine, SessionLocal
from app.models import User, Project


def init_test_data():
    """初始化测试数据"""
    # 创建所有数据库表
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成！")

    db = SessionLocal()

    try:
        # 检查是否已存在测试用户
        existing_user = db.query(User).filter(User.username == "admin").first()
        if existing_user:
            print("测试用户已存在，跳过创建")
            print_existing_users(db)
            return

        # 创建测试用户
        test_users = [
            User(
                username="admin",
                email="admin@example.com",
                hashed_password="hashed_123456",  # 临时密码，登录时使用123456
                full_name="系统管理员",
                is_active=True,
                is_superuser=True
            ),
            User(
                username="testuser",
                email="test@example.com",
                hashed_password="hashed_123456",
                full_name="测试用户",
                is_active=True,
                is_superuser=False
            )
        ]

        for user in test_users:
            db.add(user)

        db.commit()

        print("=" * 50)
        print("测试账号创建成功！")
        print("=" * 50)
        print_existing_users(db)
        print("=" * 50)
        print("\n登录说明：")
        print("1. 打开前端页面: http://localhost:5174")
        print("2. 使用以下账号密码登录")
        print("=" * 50)

    except Exception as e:
        print(f"初始化失败: {e}")
        db.rollback()
    finally:
        db.close()


def print_existing_users(db: Session):
    """打印现有用户"""
    users = db.query(User).all()
    print("\n可用账号列表：")
    print("-" * 50)
    for user in users:
        superuser_tag = " [管理员]" if user.is_superuser else ""
        print(f"用户名: {user.username}{superuser_tag}")
        print(f"邮箱: {user.email}")
        print(f"密码: 123456")
        print(f"姓名: {user.full_name or '未设置'}")
        print("-" * 50)


if __name__ == "__main__":
    init_test_data()
