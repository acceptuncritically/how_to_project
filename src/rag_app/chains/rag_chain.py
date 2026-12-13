"""
chains/rag_chain.py —— 链组装

职责：把 prompt + model + retriever 串成一条可调用的链。
约束：不写 HTTP，不写文件读取，不写测试代码。

注意：这个文件里**不该有** if __name__ == "__main__"。
      你原来 306 个文件里，大量文件末尾挂着一段手动测试代码。
      那不算错，但它是"练习"的标志 —— 工程的测试在 tests/ 里。
"""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import Runnable, RunnablePassthrough
from operator import itemgetter

from rag_app.core.llm import get_llm
from rag_app.retrieval.store import VectorStore


PROMPT = """你是一个严谨的知识库助手。

规则：
1. 只根据【参考资料】回答，不要用你自己的知识补充
2. 如果资料里没有答案，直接说"资料中没有提到"，不要编
3. 回答末尾用 [来源: 文件名] 标注依据

【参考资料】
{context}

【历史对话】
"""


def _format_docs(docs) -> str:
    """把检索到的文档拼成字符串。"""
    if not docs:
        return "（未检索到相关资料）"
    return "\n\n".join(
        f"[{d.metadata.get('source', '未知')}] {d.page_content}" for d in docs
    )


def build_rag_chain(store: VectorStore) -> Runnable:
    """
    TODO 12：组装 RAG 链

    结构应该是：
        输入 dict {"question": str, "history": [...]}
          ├─ context  = question | retriever | _format_docs
          └─ question = question
        | prompt | llm | StrOutputParser()

    关键点（这是你 rag.py 里踩过的坑，重点复习）：
        必须用 RunnablePassthrough.assign 或显式 itemgetter，
        **不能**直接把 RunnablePassthrough() 放进字典里当 value。
        否则 retriever 拿到的是整个 dict 而不是字符串，
        向量接口会报 400（你当时遇到的智谱 1210 错误）。

    写完之后，用一句话解释清楚：为什么直接传 dict 会报错？
    答不出来就回去看你的 rag.py 第 40-58 行。
    """
    raise NotImplementedError("补完 build_rag_chain")


def build_chat_chain() -> Runnable:
    """
    TODO 13：组装纯聊天链（不走检索）

    这个对应你 全能私人助理.py 里的 chat_chain。
    提示词自己设计，要求语气自然、能接住多轮上下文。
    """
    raise NotImplementedError("补完 build_chat_chain")


def build_router_chain() -> Runnable:
    """
    TODO 14（进阶）：意图路由

    对应你 全能私人助理.py 里的 intent_chain ——
    判断用户这句话该走 RAG 还是走闲聊。

    但请改进一点：你原来的做法是让模型返回 "work" 这个字符串，
    然后用 `if "work" in intent` 判断。
    问题是模型可能返回 "这不是 work 类问题"，照样能匹配上。

    改进方向：用结构化输出（Pydantic）强制返回枚举值。
    这是第 3 周的内容，先记着。
    """
    raise NotImplementedError("补完 build_router_chain")
