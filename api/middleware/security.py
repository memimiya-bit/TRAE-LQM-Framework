"""安全中间件 - 端点白名单"""
from fastapi import Request, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from config.settings import settings
from services.user_service import user_service

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login", auto_error=False)

class SecurityMiddleware(BaseHTTPMiddleware):
    """安全中间件 - 端点白名单控制"""
    
    def __init__(self, app):
        super().__init__(app)
        self.public_paths = settings.PUBLIC_PATHS
    
    async def dispatch(self, request: Request, call_next):
        """请求分发 - 检查白名单和认证"""
        path = request.url.path
        
        # 检查是否在白名单中
        if self._is_public_path(path):
            return await call_next(request)
        
        # 需要认证的路径
        token = await self._extract_token(request)
        
        if not token:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"error": {"code": 401, "message": "未提供认证令牌"}}
            )
        
        # 验证令牌
        try:
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            username = payload.get("sub")
            user_id = payload.get("id")
            
            if username is None or user_id is None:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"error": {"code": 401, "message": "令牌无效"}}
                )
            
            user = user_service.get_user_by_id(user_id)
            if user is None:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"error": {"code": 401, "message": "用户不存在"}}
                )
            
            # 将用户信息添加到请求状态
            request.state.user = user
            
        except JWTError as e:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"error": {"code": 401, "message": f"令牌验证失败: {str(e)}"}}
            )
        
        return await call_next(request)
    
    def _is_public_path(self, path: str) -> bool:
        """检查路径是否在白名单中"""
        for public_path in self.public_paths:
            if path.startswith(public_path):
                return True
        return False
    
    async def _extract_token(self, request: Request) -> str:
        """从请求中提取令牌"""
        # 从Authorization header提取
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            return auth_header[7:]
        
        # 从查询参数提取
        token_param = request.query_params.get("token")
        if token_param:
            return token_param
        
        # 从Cookie提取
        token_cookie = request.cookies.get("access_token")
        if token_cookie:
            return token_cookie
        
        return None

async def get_current_user(request: Request):
    """获取当前用户（从请求状态）"""
    user = getattr(request.state, "user", None)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未认证",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

async def get_current_admin(request: Request):
    """获取管理员用户"""
    user = await get_current_user(request)
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return user
