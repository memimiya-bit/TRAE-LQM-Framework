"""用户服务模块"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from data.database import db
from data.models.user import UserCreate, UserUpdate, UserResponse
from config.settings import settings
from utils.logger import logger

# 密码上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """生成密码哈希"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

class UserService:
    """用户服务类"""
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取用户"""
        return db.fetch_one("SELECT * FROM users WHERE id = ?", [user_id])
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """根据用户名获取用户"""
        return db.fetch_one("SELECT * FROM users WHERE username = ?", [username])
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """根据邮箱获取用户"""
        return db.fetch_one("SELECT * FROM users WHERE email = ?", [email])
    
    def get_all_users(self, page: int = 1, page_size: int = 20) -> List[Dict[str, Any]]:
        """获取用户列表（分页）"""
        offset = (page - 1) * page_size
        return db.fetch_all(
            "SELECT * FROM users ORDER BY created_at DESC LIMIT ? OFFSET ?",
            [page_size, offset]
        )
    
    def get_total_users(self) -> int:
        """获取用户总数"""
        result = db.fetch_one("SELECT COUNT(*) as count FROM users")
        return result["count"] if result else 0
    
    def create_user(self, user_data: UserCreate) -> int:
        """创建用户"""
        # 检查用户名是否已存在
        if self.get_user_by_username(user_data.username):
            raise ValueError("用户名已存在")
        
        # 检查邮箱是否已存在
        if self.get_user_by_email(user_data.email):
            raise ValueError("邮箱已被注册")
        
        # 创建用户
        data = {
            "username": user_data.username,
            "email": user_data.email,
            "password_hash": get_password_hash(user_data.password),
            "role": "user"
        }
        user_id = db.insert("users", data)
        logger.info(f"用户创建成功: {user_id}")
        return user_id
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> bool:
        """更新用户"""
        data = {}
        if user_data.username:
            # 检查新用户名是否被占用
            existing = self.get_user_by_username(user_data.username)
            if existing and existing["id"] != user_id:
                raise ValueError("用户名已被使用")
            data["username"] = user_data.username
        
        if user_data.email:
            # 检查新邮箱是否被占用
            existing = self.get_user_by_email(user_data.email)
            if existing and existing["id"] != user_id:
                raise ValueError("邮箱已被注册")
            data["email"] = user_data.email
        
        if user_data.password:
            data["password_hash"] = get_password_hash(user_data.password)
        
        if data:
            data["updated_at"] = datetime.now()
            rowcount = db.update("users", data, "id = ?", [user_id])
            return rowcount > 0
        return False
    
    def delete_user(self, user_id: int) -> bool:
        """删除用户"""
        rowcount = db.delete("users", "id = ?", [user_id])
        if rowcount > 0:
            logger.info(f"用户删除成功: {user_id}")
        return rowcount > 0
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """认证用户"""
        user = self.get_user_by_username(username)
        if not user:
            return None
        if not verify_password(password, user["password_hash"]):
            return None
        return user
    
    def generate_token(self, user: Dict[str, Any]) -> str:
        """生成用户令牌"""
        access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user["username"], "id": user["id"], "role": user["role"]},
            expires_delta=access_token_expires
        )
        return access_token

# 创建全局用户服务实例
user_service = UserService()
