"""core/embeddings.py —— 向量模型工厂"""

import logging
from functools import lru_cache

from langchain_openai import OpenAIEmbeddings

from rag_app import config

log = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_embeddings() -> OpenAIEmbeddings:
    """返回全局唯一的向量模型实例，保证入库与检索使用同一套配置。"""
    log.debug("初始化向量模型：%s", config.EMBEDDING_MODEL)
    return OpenAIEmbeddings(
        model=config.EMBEDDING_MODEL,
        api_key=config.ZHIPU_API_KEY,
        base_url=config.EMBEDDING_BASE_URL,
        # tiktoken 只认 OpenAI 分词器，对智谱 embedding-3 会报错
        check_embedding_ctx_length=False,
    )
