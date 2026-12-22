"""
config.py —— 唯一真相源（参考答案）

对应你空白骨架里的 TODO 1 / 2 / 3
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


# ══════════════════════════════════════════════════════════════════════
# ✅ TODO 1 参考答案：把环境变量读进来
# ══════════════════════════════════════════════════════════════════════
#
# 为什么这么写：
#
#   1. 用 os.getenv("X", "默认值") 而不是 os.environ["X"]
#      os.environ["X"] 在变量不存在时抛 KeyError，报错信息只有一个变量名，
#      你完全看不出是"配置没填"还是"代码写错了"。
#      给默认值之后，程序能跑起来，问题会以更明确的方式暴露。
#
#   2. 数字要显式转 int
#      环境变量永远是字符串。"500" > 100 会报 TypeError。
#
#   3. 路径用 Path 不用 str
#      Path 支持 / 运算符拼路径、支持 .mkdir()、跨平台。
#      str 拼接路径在 Windows 上很容易出 \\ 和 / 混用的坑。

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


# ══════════════════════════════════════════════════════════════════════
# ✅ TODO 2 参考答案：启动时校验
# ══════════════════════════════════════════════════════════════════════
#
# 为什么这么写：
#
#   错误信息里必须包含三样东西：缺什么、去哪补、怎么补。
#   少任何一样，你三个月后回来看都会骂人。
#
#   用列表推导收集所有缺失项，而不是遇到第一个就抛——
#   否则你填完一个 key 跑一次，再填一个再跑一次，来回折腾。
#
#   为什么抛 ValueError 而不是 sys.exit()：
#     抛异常能被上层捕获，能在测试里断言，能打印堆栈。
#     sys.exit() 直接杀进程，什么都留不下。

def validate() -> None:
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


# ══════════════════════════════════════════════════════════════════════
# ✅ TODO 3 参考答案：确保目录存在
# ══════════════════════════════════════════════════════════════════════
#
# 为什么这么写：
#
#   parents=True  父目录不存在时一起创建
#   exist_ok=True 目录已存在时不报错
#
#   这两个参数少任何一个，第二次启动就会崩。
#   这是新手最常见的"第一次能跑，第二次就报错"的原因。

def ensure_dirs() -> None:
    for path in (CHROMA_PERSIST_DIR, KNOWLEDGE_BASE_DIR):
        path.mkdir(parents=True, exist_ok=True)
