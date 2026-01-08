"""
认证服务
负责用户认证、授权和JWT Token管理
"""
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.models import User
from app.config import settings


class AuthService:
    """认证服务类"""

    def __init__(self, db: Session):
        """
        初始化服务

        Args:
            db: 数据库会话
        """
        self.db = db
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        验证密码

        Args:
            plain_password: 明文密码
            hashed_password: 哈希密码

        Returns:
            是否匹配
        """
        return self.pwd_context.verify(plain_password, hashed_password)

    def get_password_hash(self, password: str) -> str:
        """
        获取密码哈希值

        Args:
            password: 明文密码

        Returns:
            哈希密码
        """
        return self.pwd_context.hash(password)

    def create_access_token(
        self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        创建访问令牌

        Args:
            data: 要编码的数据
            expires_delta: 过期时间增量

        Returns:
            JWT Token
        """
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )

        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
        )

        return encoded_jwt

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """
        验证用户凭据

        Args:
            username: 用户名
            password: 密码

        Returns:
            用户对象（验证成功）或None（验证失败）
        """
        user = self.db.query(User).filter(User.username == username).first()

        if not user:
            return None

        # 兼容旧密码格式（以"hashed_"开头的临时密码）
        if user.hashed_password.startswith("hashed_"):
            temp_password = user.hashed_password.replace("hashed_", "")
            if password == temp_password:
                return user
            return None

        # 正常的密码验证
        if not self.verify_password(password, user.hashed_password):
            return None

        if not user.is_active:
            return None

        return user

    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        根据用户名获取用户

        Args:
            username: 用户名

        Returns:
            用户对象
        """
        return self.db.query(User).filter(User.username == username).first()

    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        根据邮箱获取用户

        Args:
            email: 邮箱

        Returns:
            用户对象
        """
        return self.db.query(User).filter(User.email == email).first()

    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        full_name: Optional[str] = None,
        is_active: bool = True,
        is_superuser: bool = False,
    ) -> User:
        """
        创建新用户

        Args:
            username: 用户名
            email: 邮箱
            password: 密码
            full_name: 全名
            is_active: 是否激活
            is_superuser: 是否超级管理员

        Returns:
            创建的用户对象
        """
        # 检查用户名是否已存在
        existing_user = self.get_user_by_username(username)
        if existing_user:
            raise ValueError(f"用户名已存在: {username}")

        # 检查邮箱是否已存在
        existing_email = self.get_user_by_email(email)
        if existing_email:
            raise ValueError(f"邮箱已被使用: {email}")

        # 创建用户
        hashed_password = self.get_password_hash(password)
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            is_active=is_active,
            is_superuser=is_superuser,
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def update_password(self, user: User, new_password: str) -> bool:
        """
        更新用户密码

        Args:
            user: 用户对象
            new_password: 新密码

        Returns:
            是否更新成功
        """
        try:
            user.hashed_password = self.get_password_hash(new_password)
            user.updated_at = datetime.now()
            self.db.commit()
            return True
        except Exception:
            return False

    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        验证Token

        Args:
            token: JWT Token

        Returns:
            Token payload（验证成功）或None（验证失败）
        """
        try:
            payload = jwt.decode(
                token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
            )
            return payload
        except JWTError:
            return None
