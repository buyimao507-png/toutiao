import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

# TiDB Cloud（MySQL 兼容）连接：优先 DATABASE_URL，其次 TIDB_* 拆分变量
_tidb_url = os.getenv("DATABASE_URL", "").strip()
if not _tidb_url:
    _host = os.getenv("TIDB_HOST", "gateway01.ap-southeast-1.prod.aws.tidbcloud.com")
    _port = os.getenv("TIDB_PORT", "4000")
    _user = os.getenv("TIDB_USER", "3MJGE6u21xbCHxj.root")
    _password = os.getenv("TIDB_PASSWORD", "")
    _db = os.getenv("TIDB_DB_NAME", "news_app")
    _tidb_url = (
        f"mysql+asyncmy://{_user}:{quote_plus(_password)}@{_host}:{_port}/{_db}"
    )

ASYNC_DATABASE_URL = _tidb_url

# 数据库 SSL 模式：true（Windows 联调，ssl=True）/ ca（Linux 生产严格证书校验）/ off（本地 MySQL）
_db_ssl_mode = os.getenv("DB_SSL_MODE", "true" if os.name == "nt" else "ca").lower()
_connect_args = {}
if _db_ssl_mode == "true":
    _connect_args["ssl"] = True
elif _db_ssl_mode == "ca":
    try:
        import ssl
        import certifi
        _ssl_ctx = ssl.create_default_context(cafile=certifi.where())
        _ssl_ctx.check_hostname = True
        _ssl_ctx.verify_mode = ssl.CERT_REQUIRED
        _connect_args["ssl"] = _ssl_ctx
    except Exception:
        _connect_args["ssl"] = True
# off：不传 ssl，本地 MySQL 开发

# Redis
_redis_url = os.getenv("REDIS_URL", "").strip()
if _redis_url:
    REDIS_URL = _redis_url
else:
    _rhost = os.getenv("REDIS_HOST", "127.0.0.1")
    _rport = os.getenv("REDIS_PORT", "6379")
    _rdb = os.getenv("REDIS_DB", "0")
    _rpassword = os.getenv("REDIS_PASSWORD", "")
    _auth = f":{_rpassword}@" if _rpassword else ""
    REDIS_URL = f"redis://{_auth}{_rhost}:{_rport}/{_rdb}"

DEBUG_MODE = os.getenv("DEBUG_MODE", "false").lower() in ("1", "true", "yes")

ALLOW_DB_OFFLINE = os.getenv("ALLOW_DB_OFFLINE", "false").lower() in ("1", "true", "yes")

# 允许访问的前端来源（兼容 ALLOWED_ORIGINS 与 CORS_ORIGINS，逗号分隔）
_raw_origins = os.getenv("ALLOWED_ORIGINS") or os.getenv("CORS_ORIGINS") or ""
if _raw_origins.strip():
    CORS_ORIGINS = [o.strip() for o in _raw_origins.split(",") if o.strip()]
else:
    # 未配置时仅允许本地开发来源，生产环境必须显式配置 CORS_ORIGINS
    CORS_ORIGINS = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

AI_API_ENDPOINT = os.getenv("AI_API_ENDPOINT", "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions")
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "qwen3-max-preview")
