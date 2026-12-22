"""chains/rag_chain.py —— 链组装"""

from operator import itemgetter
from typing import Literal

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import Runnable, RunnablePassthrough
from pydantic import BaseModel, Field

from rag_app.core.llm import get_llm
from rag_app.retrieval.store import VectorStore

SYSTEM_PROMPT = """你是一个严谨的知识库助手。

规则：
1. 只根据【参考资料】回答，不要用你自己的知识补充
2. 资料里没有就直接说"资料中没有提到"，不要编
3. 回答末尾用 [来源: 文件名] 标注依据

【参考资料】
{context}"""


def _format_docs(docs: list[Document]) -> str:
    """把检索结果拼成字符串，带上来源标注。"""
    if not docs:
        return "（未检索到相关资料）"
    return "\n\n".join(
        f"[{d.metadata.get('source', '未知')}] {d.page_content}" for d in docs
    )


def build_rag_chain(store: VectorStore) -> Runnable:
    retriever = store.as_retriever()

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder("history", optional=True),
            ("human", "{question}"),
        ]
    )

    # 用 assign 保留含 history 的原输入，只把 question 喂给 retriever
    return (
        RunnablePassthrough.assign(
            context=itemgetter("question") | retriever | _format_docs,
        )
        | prompt
        | get_llm()
        | StrOutputParser()
    )


def build_chat_chain() -> Runnable:
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是一个友好的助手，回答简洁准确。"),
            MessagesPlaceholder("history", optional=True),
            ("human", "{question}"),
        ]
    )
    return prompt | get_llm(temperature=0.8) | StrOutputParser()


class RouteDecision(BaseModel):
    """路由决策。"""
    route: Literal["chat", "rag"] = Field(
        description="chat = 日常闲聊，rag = 需要查知识库的业务问题"
    )
    reason: str = Field(description="一句话说明为什么这样判断")


def build_router_chain() -> Runnable:
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "判断用户的问题属于哪一类：\n"
                "- chat：日常问候、闲聊、情绪表达\n"
                "- rag：需要查询公司制度、产品信息、文档内容的问题\n"
                "拿不准就选 rag。",
            ),
            ("human", "{question}"),
        ]
    )
    return prompt | get_llm(temperature=0).with_structured_output(RouteDecision)


def route_and_answer(question: str, store: VectorStore) -> dict:
    """先做意图路由，再选择聊天链或 RAG 链回答。"""
    decision = build_router_chain().invoke({"question": question})

    if decision.route == "rag":
        chain = build_rag_chain(store)
    else:
        chain = build_chat_chain()

    answer = chain.invoke({"question": question, "history": []})
    return {"route": decision.route, "reason": decision.reason, "answer": answer}
