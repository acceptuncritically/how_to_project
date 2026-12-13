"""
main.py —— 唯一入口

职责：把上面所有东西接起来，然后启动。
约束：业务逻辑不超过 10 行。超过就说明有东西没分层。

如果你在 main.py 里看到大段业务代码 —— 那说明分层失败了。
"""

from fastapi import FastAPI

from rag_app import config
from rag_app.api.routes import router

app = FastAPI(
    title="RAG 知识库助手",
    version="0.1.0",
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
def on_startup() -> None:
    """
    TODO 19：启动时做三件事

    1. config.validate()      —— 配置不全就立刻报错，别等到第一个请求
    2. config.ensure_dirs()   —— 确保数据目录存在
    3. 打印一行启动日志：模型名、向量库路径、已有条数

    为什么要在这里做：
        你现在的问题是"跑起来才知道哪里缺东西"。
        把检查提前到启动时，能省掉大量试错时间。
    """
    raise NotImplementedError("补完 on_startup")


if __name__ == "__main__":
    # 开发时：uv run uvicorn rag_app.main:app --reload
    # 生产时：uvicorn rag_app.main:app --host 0.0.0.0 --port 8000 --workers 2
    import uvicorn

    uvicorn.run("rag_app.main:app", host="127.0.0.1", port=8000, reload=True)
