"""core/llm.py —— 模型工厂"""

import logging
import time
from functools import lru_cache

from langchain_deepseek import ChatDeepSeek

from rag_app import config

log = logging.getLogger(__name__)


@lru_cache(maxsize=4)
def get_llm(temperature: float = 0.7) -> ChatDeepSeek:
    log.debug("初始化模型：%s (temperature=%s)", config.MODEL_NAME, temperature)
    return ChatDeepSeek(
        model=config.MODEL_NAME,
        api_key=config.DEEPSEEK_API_KEY,
        temperature=temperature,
        max_retries=3,
    )


def invoke_with_retry(chain, payload: dict, retries: int = 3, backoff: float = 1.0):
    """调用链，失败自动重试，全程记日志。"""
    last_error: Exception | None = None

    for attempt in range(1, retries + 1):
        started = time.time()
        try:
            result = chain.invoke(payload)
            elapsed = time.time() - started

            # 空结果通常是内容被拦截，HTTP 层不会重试
            if not result or not str(result).strip():
                raise ValueError("模型返回空内容")

            log.info("调用成功 | 第 %d 次 | 耗时 %.2fs", attempt, elapsed)
            return result

        except Exception as exc:
            last_error = exc
            log.warning(
                "调用失败 | 第 %d/%d 次 | %s: %s",
                attempt, retries, type(exc).__name__, exc,
            )
            if attempt < retries:
                time.sleep(backoff * (2 ** (attempt - 1)))

    log.error("重试 %d 次全部失败", retries)
    raise RuntimeError(f"模型调用失败，已重试 {retries} 次") from last_error
