"""
core/llm.py —— 模型工厂

职责：创建模型客户端。整个项目里 new 模型的地方只有这里。
约束：只依赖 config，不知道 RAG / API / 提示词的存在。

为什么要有这个文件：
    你原来在 rag.py 里写 ChatDeepSeek(...)，在 全能私人助理.py 里又写了一遍。
    两处写 = 两次不一致的机会。以后想加缓存、加重试、换供应商，
    改这里一个函数，全项目生效。
"""

from langchain_deepseek import ChatDeepSeek

from rag_app import config


def get_llm(temperature: float = 0.7, streaming: bool = True) -> ChatDeepSeek:
    """
    TODO 4：返回一个配置好的模型客户端

    要求：
        - model 从 config.MODEL_NAME 取
        - api_key 从 config.DEEPSEEK_API_KEY 取
        - 加上 max_retries=3（网络抖动时自动重试）

    注意：这里的 api_key 显式传入，不要依赖系统环境变量。
          依赖环境变量的问题是——换台电脑就跑不了，而且报错很难懂。
    """
    raise NotImplementedError("补完这个函数")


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
