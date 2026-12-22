"""main.py —— 唯一入口"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from rag_app import config
from rag_app.api.routes import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)

log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    config.validate()
    config.ensure_dirs()

    log.info("启动完成 | 模型=%s | 向量库=%s", config.MODEL_NAME, config.CHROMA_PERSIST_DIR)

    yield

    log.info("服务关闭")


app = FastAPI(title="RAG 知识库助手", version="0.1.0", lifespan=lifespan)
app.include_router(router, prefix="/api")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("rag_app.main:app", host="127.0.0.1", port=8000, reload=True)
