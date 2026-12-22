"""ingestion/pipeline.py —— 入库流水线（load → split → index）"""

import logging
import time
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag_app import config
from rag_app.core.embeddings import get_embeddings
from rag_app.retrieval.store import VectorStore

log = logging.getLogger(__name__)

SUPPORTED_SUFFIXES = {".txt", ".md"}


def load(paths: list[Path]) -> list[Document]:
    """逐个读取文件并包成 Document，metadata 带 source；单个失败不影响整体。"""
    docs: list[Document] = []

    for path in paths:
        try:
            text = path.read_text(encoding="utf-8")
            if not text.strip():
                log.warning("跳过空文件：%s", path.name)
                continue
            docs.append(
                Document(page_content=text, metadata={"source": path.name})
            )
        except Exception as exc:
            log.warning("跳过 %s：%s", path.name, exc)

    return docs


def split(docs: list[Document]) -> list[Document]:
    """按中文标点优先切分，避免默认英文分隔符把中文句子拆断。"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""],
    )
    return splitter.split_documents(docs)


def index(docs: list[Document]) -> int:
    store = VectorStore(get_embeddings())
    return store.add(docs)


def run(knowledge_dir: Path | None = None) -> dict:
    """入库流水线唯一入口，返回统计信息。"""
    started = time.time()
    target = Path(knowledge_dir or config.KNOWLEDGE_BASE_DIR)

    files = [p for p in target.rglob("*") if p.suffix.lower() in SUPPORTED_SUFFIXES]

    if not files:
        log.warning("目录 %s 下没有可处理的文件（支持 %s）", target, SUPPORTED_SUFFIXES)
        return {"files": 0, "chunks": 0, "seconds": 0.0}

    docs = load(files)
    chunks = split(docs)
    written = index(chunks)

    elapsed = round(time.time() - started, 2)
    log.info(
        "入库完成：%d 个文件 → %d 个 chunk → 写入 %d 条，耗时 %.2fs",
        len(files), len(chunks), written, elapsed,
    )
    return {"files": len(files), "chunks": len(chunks), "seconds": elapsed}
