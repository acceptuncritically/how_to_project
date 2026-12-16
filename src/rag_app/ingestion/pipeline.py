"""
ingestion/pipeline.py —— 入库流水线

职责：把一堆文件变成向量库里的条目。
约束：只依赖 config 和 retrieval，不碰提示词、不碰 HTTP。

拆成三步之后，你可以单独跑 split() 把切出来的 chunk 打印出来看
"""
import time
from pathlib import Path
from rag_app.retrieval.store import VectorStore
from rag_app.core.embeddings import get_embeddings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
import logging
from rag_app import config

log=logging.getLogger(__name__)

SUPPORTED_SUFFIXES={".txt", ".md"}

def load(paths: list[Path]) -> list[Document]:
    """
    TODO 6：读文件

    要求：
        - 支持 .txt / .md（.pdf / .docx 留到后面加，先跑通最简单的）
        - 每个 Document 的 metadata 里带上 source 文件名
        - 遇到读不了的文件，记 log 并跳过，不要让整个流程崩
    原本用textloader 就是封装成document对象
    """
    docs: list[Document] = []
    for path in paths:
        try:
            text=path.read_text(encoding="utf-8")
            # 只去掉首尾的空格和换行符
            if not text.strip():
                log.warning(f"跳过{path.name}, 文件为空")
                continue
            docs.append(
                #metadata给每一小块，都标记来源
                Document(page_content=text,metadata={"source": path.name})
            )
        except Exception as e:
           log.warning(f"跳过{path.name},{e}")
    return docs


def split(docs: list[Document]) -> list[Document]:
    """
    TODO 7：切分

    要求：
        - 用 RecursiveCharacterTextSplitter
        - chunk_size / chunk_overlap 从 config 取
        - separators 要针对中文优化：["\\n\\n", "\\n", "。", "！", "？", " ", ""]
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", ":", ""]
    )
    return splitter.split_documents(docs)


def index(docs: list[Document]) -> int:
    """
    TODO 8：入库

    要求：
        - 从 retrieval.store 拿到 VectorStore 实例
        - 写入，返回写入的条数
        - 打印一行摘要：读了多少文件、切了多少块、写了多少条

    注意：这里要处理"重复入库"的问题。
    """
    store=VectorStore(get_embeddings())
    return store.add(docs)
def run(knowledge_dir: Path | None = None) -> None:
    """
    TODO 9：把上面三步串起来

    这是整个模块对外的唯一入口。
    调用方（scripts/ingest.py 或 api/routes.py）只需要调 run()，
    不需要知道里面分了几步。
    """
    started=time.time()
    target=Path(knowledge_dir or config.KNOWLEDGE_BASE_DIR)
    files=[p for p in target.rglob("*") if p.suffix.lower() in SUPPORTED_SUFFIXES]

    if not files:
        log.warning(f"目录{target}下没有可处理的文件类型{SUPPORTED_SUFFIXES}")
        return {"files":0,"chunks":0,"seconds":0.0}
    docs=load(files)
    chunks=split(docs)
    written=index(chunks)
    elapsed=round(time.time() - started,2)
    log.info(f"入库完成：{len(files)}个文件 ——> {len(chunks)}个chunk ——> 写入{written}条,耗时{elapsed}秒")
    return {"files":len(files),"chunks":len(chunks),"seconds":elapsed}
