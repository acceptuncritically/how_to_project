"""
core/llm.py —— 模型工厂

职责：创建模型客户端。整个项目里 new 模型的地方只有这里。
约束：只依赖 config，不知道 RAG / API / 提示词的存在。

为什么要有这个文件：
    你原来在 rag.py 里写 ChatDeepSeek(...)，在 全能私人助理.py 里又写了一遍。
    两处写 = 两次不一致的机会。以后想加缓存、加重试、换供应商，
    改这里一个函数，全项目生效。
"""
from datetime import time
import logging
from langchain_deepseek import ChatDeepSeek

from rag_app import config
log=logging.getLogger(__name__)

def get_llm(temperature: float = 0.7, streaming: bool = True) -> ChatDeepSeek:
    """
    TODO 4：返回一个配置好的模型客户端

    要求：
        - model 从 config.MODEL_NAME 取
        - api_key 从 config.DEEPSEEK_API_KEY 取
        - 加上 max_retries=3（网络抖动时自动重试）

    """
    return ChatDeepSeek(
        model=config.MODEL_NAME,
        api_key=config.DEEPSEEK_API_KEY,
        temperature=temperature,
        streaming=streaming,
        max_retries=3,
    )


# ----------------------------------------------------------------------
# 进阶（先跳过，第 3 周再回来做）
#
# TODO 5：加一个带重试和日志的包装
#
# 要求：
#   - 调用失败时记 log（用 logging，不是 print）
#   - 连续失败 3 次抛出明确异常
#
# 为什么：
#   你现在 306 个文件里只有 5 个用了 logging。
#   一旦部署到服务器，print 的输出你根本看不到 —— 这是"上线就瞎"的根源。
# ----------------------------------------------------------------------
def invoke_with_retry(chain, payload: dict, retries: int = 3, backoff: float = 1.0):
    """
    调用链，失败自动重试，全程记日志。

    参数：
        chain   : 任何有 .invoke() 的对象
        payload : 传给 invoke 的输入
        retries : 重试次数
        backoff : 每次重试的等待秒数，会翻倍（1s → 2s → 4s）
    """
    last_error: Exception | None = None

    for attempt in range(1, retries + 1):
        started = time.time()
        try:
            result = chain.invoke(payload)
            elapsed = time.time() - started

            # 空结果也要当成失败——这通常意味着内容被拦截了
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
