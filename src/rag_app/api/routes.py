"""
api/routes.py —— HTTP 接口

职责：收参数 → 调业务 → 返回结果。三件事，不多不少。
约束：不写提示词，不碰数据库，不 import 到别人不知道的东西。
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from rag_app.chains.rag_chain import build_rag_chain
from rag_app.retrieval.store import VectorStore
from rag_app.core.embeddings import get_embeddings

router = APIRouter()


# ----------------------------------------------------------------------
# TODO 15：定义请求 / 响应模型
#
# 这是 FastAPI 最值钱的地方：你定义一次，它自动生成文档、自动校验、
# 自动在 /docs 页面里给出可以点着试的界面。
#
# 你 FastAPI/03 请求体参数.py 里学过这些，这里复习一遍。
# ----------------------------------------------------------------------

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(default="default")


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = []


# ----------------------------------------------------------------------
# 依赖：这里演示"依赖注入"
#
# 你 FastAPI/10 依赖注入.py 学过。在真实项目里它的价值是：
#   链的构建很贵（要连向量库），不能每个请求都重建一次。
#   用模块级单例 + Depends，全进程只建一次。
# ----------------------------------------------------------------------

_chain = None


def get_chain():
    """
    TODO 16：懒加载单例

    要求：
        - 第一次调用时构建 chain，之后复用
        - 构建时传入 VectorStore(get_embeddings())
    """
    raise NotImplementedError("补完 get_chain")


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    """
    TODO 17：实现问答接口

    要求：
        - 调用 chain
        - 捕获异常，转成 HTTPException(500)，别让原始报错直接暴露给用户
        - 从检索结果里提取 sources（去重）

    注意：这里用同步 def 就行。
          你学过 async，但 LangChain 的同步调用放进 async def 里会阻塞事件循环 ——
          这是新手最常见的性能坑。要么用同步 def（FastAPI 会丢线程池），
          要么用 ainvoke。二选一，别混。
    """
    raise NotImplementedError("补完 chat")


@router.get("/health")
def health() -> dict:
    """
    TODO 18：健康检查

    返回：状态、向量库条数、当前模型名
    为什么要有：部署到服务器后，这是你确认服务活着的唯一方式。
    """
    raise NotImplementedError("补完 health")
