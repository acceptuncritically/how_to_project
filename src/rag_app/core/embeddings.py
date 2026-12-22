"""
core/embeddings.py —— 向量模型工厂（参考答案）

对应你空白骨架里的 TODO 24
"""

import logging
from functools import lru_cache

from langchain_openai import OpenAIEmbeddings

from rag_app import config

log = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════════════
# ✅ TODO 24 参考答案：创建向量模型
# ══════════════════════════════════════════════════════════════════════
#
# 为什么这么写：
#
#   1. 用 langchain_openai.OpenAIEmbeddings，不用 langchain_community 里的
#      你原来的写法 import 的是 langchain_community.embeddings.OpenAIEmbeddings，
#      那个已经废弃了，新版会在 import 时警告。
#      现在的正确位置是 langchain_openai。
#
#   2. check_embedding_ctx_length=False —— 这个参数是关键
#      默认 True 时，langchain 会用 tiktoken 去数 token 长度。
#      但 tiktoken 只认 OpenAI 的分词器，遇到智谱的 embedding-3 会报错。
#      网上大量"国产 embedding 报错"的帖子，根源都是这个参数。
#
#   3. base_url 结尾不要带 /embeddings
#      SDK 自己会拼。多写一段会变成 /v4/embeddings/embeddings → 404。
#
#   4. @lru_cache(maxsize=1)
#      向量模型必须全局只有一个实例。
#      这正好落实了你 rag.py 里那条注释说的"入库和检索必须用同一套配置"——
#      现在它不靠注释保证，靠代码保证。

@lru_cache(maxsize=1)
def get_embeddings() -> OpenAIEmbeddings:
    log.debug("初始化向量模型：%s", config.EMBEDDING_MODEL)
    return OpenAIEmbeddings(
        model=config.EMBEDDING_MODEL,
        api_key=config.ZHIPU_API_KEY,
        base_url=config.EMBEDDING_BASE_URL,
        check_embedding_ctx_length=False,
    )
