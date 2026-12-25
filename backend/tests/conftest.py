import os
from pathlib import Path

# 载入 .env 以便测试使用与运行时一致的配置
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
