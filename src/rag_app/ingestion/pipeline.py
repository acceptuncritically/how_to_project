"""
ingestion/pipeline.py —— 入库流水线

职责：把一堆文件变成向量库里的条目。
约束：只依赖 config 和 retrieval，不碰提示词、不碰 HTTP。

为什么拆成三步（load / split / index）：
    你原来的 knowledge_base.py 是一坨从头到尾的流程。
    出问题时你不知道是"读错了"、"切错了"还是"存错了"，只能整个重跑。

    拆成三步之后，你可以单独跑 split() 把切出来的 chunk 打印出来看 ——
    RAG 效果不好时，80% 的问题在这一步就能看出来。
"""

from pathlib import Path

from langchain_core.documents import Document

from rag_app import config


def load(paths: list[Path]) -> list[Document]:
    """
    TODO 6：读文件

    要求：
        - 支持 .txt / .md（.pdf / .docx 留到后面加，先跑通最简单的）
        - 每个 Document 的 metadata 里带上 source 文件名
        - 遇到读不了的文件，记 log 并跳过，不要让整个流程崩

    提示：langchain_community.document_loaders.TextLoader
         注意 TextLoader 要传 encoding="utf-8"
    """
    raise NotImplementedError("补完这个函数")


def split(docs: list[Document]) -> list[Document]:
    """
    TODO 7：切分

    要求：
        - 用 RecursiveCharacterTextSplitter
        - chunk_size / chunk_overlap 从 config 取
        - separators 要针对中文优化：["\\n\\n", "\\n", "。", "！", "？", " ", ""]

    注意：默认的 separators 是给英文设计的（按句号切）。
          中文文档按英文句号切，会把整段切成一块 —— 这是新手最常见的坑。
    """
    raise NotImplementedError("补完这个函数")


def index(docs: list[Document]) -> int:
    """
    TODO 8：入库

    要求：
        - 从 retrieval.store 拿到 VectorStore 实例
        - 写入，返回写入的条数
        - 打印一行摘要：读了多少文件、切了多少块、写了多少条

    注意：这里要处理"重复入库"的问题。
          你原来的项目里用 md5.text 做了去重 —— 那个思路是对的，
          把它挪到这一层，而不是散在别处。
    """
    raise NotImplementedError("补完这个函数")


def run(knowledge_dir: Path | None = None) -> None:
    """
    TODO 9：把上面三步串起来

    这是整个模块对外的唯一入口。
    调用方（scripts/ingest.py 或 api/routes.py）只需要调 run()，
    不需要知道里面分了几步。
    """
    raise NotImplementedError("补完这个函数")
