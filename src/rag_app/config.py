"""
config.py —— 唯一真相源

把环境变量读进来，变成有类型的对象；不 import 本项目其他模块。
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
MODEL_NAME: str = os.getenv("MODEL_NAME", "deepseek-chat")

ZHIPU_API_KEY: str = os.getenv("ZHIPU_API_KEY", "")
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "embedding-3")
EMBEDDING_BASE_URL: str = os.getenv(
    "EMBEDDING_BASE_URL", "https://open.bigmodel.cn/api/paas/v4"
)

CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))
RETRIEVE_TOP_K: int = int(os.getenv("RETRIEVE_TOP_K", "5"))

CHROMA_PERSIST_DIR: Path = Path(os.getenv("CHROMA_PERSIST_DIR", "./data/chroma"))
KNOWLEDGE_BASE_DIR: Path = Path(os.getenv("KNOWLEDGE_BASE_DIR", "./data/knowledge"))


def validate() -> None:
    """启动时检查必要配置是否齐全。"""
    required = {
        "DEEPSEEK_API_KEY": DEEPSEEK_API_KEY,
        "ZHIPU_API_KEY": ZHIPU_API_KEY,
    }
    missing = [name for name, value in required.items() if not value]

    if missing:
        raise ValueError(
            f"缺少配置项：{', '.join(missing)}\n"
            f"请复制 .env.example 为 .env，填入对应的值。"
        )


def ensure_dirs() -> None:
    """确保数据目录存在。"""
    for path in (CHROMA_PERSIST_DIR, KNOWLEDGE_BASE_DIR):
        path.mkdir(parents=True, exist_ok=True)
