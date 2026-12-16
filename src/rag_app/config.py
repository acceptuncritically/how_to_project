"""
config.py —— 唯一真相源

职责：把环境变量读进来，变成有类型的对象。
约束：不 import 任何本项目其他模块。这一层永远在依赖图的最底部。

为什么要有这个文件：
    你原来的 RAG项目 里，模型名、API key、chunk_size 散落在
    rag.py / knowledge_base.py / 全能私人助理.py 三处。
    改一次参数要打开三个文件 —— 这就是"耦合"最朴素的样子。
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


# ----------------------------------------------------------------------
# TODO 1：把下面这些补完
#
# 要求：
#   1. 用 os.getenv 读，给出合理默认值
#   2. 数字类型的要 int()
#   3. 路径类型的用 Path，并在模块加载时确保目录存在
# ----------------------------------------------------------------------

DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY","")

MODEL_NAME: str = os.getenv("MODEL_NAME", "deepseek-chat")

ZHIPU_API_KEY: str = os.getenv("ZHIPU_API_KEY", "")
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "embedding-3")

CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))
RETRIEVE_TOP_K: int = int(os.getenv("RETRIEVE_TOP_K", "5"))

CHROMA_PERSIST_DIR: Path = Path(os.getenv("CHROMA_PERSIST_DIR", "./data/chroma"))
KNOWLEDGE_BASE_DIR: Path = Path(os.getenv("KNOWLEDGE_BASE_DIR", "./data/knowledge"))


def validate() -> None:
    """
    TODO 2：启动时检查必要配置是否齐全

    要求：
        - 缺 key 就直接抛 ValueError，带上清楚的错误信息
        - 错误信息要告诉用户「去 .env 里补哪一项」

    为什么要有这个函数：
        你现在是把报错留到调用 API 的那一刻才爆。
        启动时就检查，能省掉 80% 的"为什么跑不起来"。
    """
    required={
        "DEEPSEEK_API_KEY": "DEEPSEEK_API_KEY",
        "ZHIPU_API_KEY": "ZHIPU_API_KEY",
    }
    missing=[name for name,value in required.items() if not value]
    if missing:
        raise ValueError(f"缺少配置项：{', '.join(missing)}\n"
        f"请填写完整的配置项"
        )

def ensure_dirs() -> None:
    """
    TODO 3：确保 CHROMA_PERSIST_DIR 和 KNOWLEDGE_BASE_DIR 存在
    提示：Path.mkdir(parents=True, exist_ok=True)
    """
    for path in (CHROMA_PERSIST_DIR, KNOWLEDGE_BASE_DIR):
        # 创建目录
        path.mkdir(parents=True, exist_ok=True)
