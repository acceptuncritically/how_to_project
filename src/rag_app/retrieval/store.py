"""
retrieval/store.py —— 向量库封装

职责：只管"存进去"和"查出来"。
约束：不创建 embedding，由外面传进来。

为什么 embedding 要由外面传：
    因为"用哪个向量模型"是配置问题，不是存储问题。
    让存储层自己决定 embedding，等于让仓库管理员决定进货渠道。

    你 rag.py 里那条 ✅ 注释写得很好：
        「入库和检索必须使用同一套向量模型配置，否则向量不在同一空间」
    这条约束现在变成了代码本身 —— store 不创建 embedding，
    就**不可能**两边不一致。注释可以删掉了。

    这就是分层的意义：让错误变得不可能，而不是靠注释提醒别犯错。
"""
import logging
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import VectorStoreRetriever
from langchain_chroma import Chroma
from langchain_core.documents import Document
from rag_app import config
log=logging.getLogger(__name__)

class VectorStore:
    """
    TODO 10：封装 Chroma

    需要实现的方法：
        __init__(self, embeddings, persist_dir)
        add(self, docs) -> int          写入，返回条数
        as_retriever(self, k) -> retriever
        count(self) -> int              当前有多少条（调试用）
        reset(self) -> None             清空（开发时很有用）

    提示：langchain_chroma.Chroma
          persist_directory 参数传 config.CHROMA_PERSIST_DIR
    """

    def __init__(self, embeddings: Embeddings, persist_dir: str | None = None,collection:str="default"):
        self._embeddings = embeddings
        self._store=Chroma(
            collection_name=collection,
            embedding_function=embeddings,
            persist_directory=str(persist_dir or config.CHROMA_PERSIST_DIR)
        )
    def add(self, docs) -> int:
        if not docs:
            log.warning("add() 收到空列表，跳过")
            return 0
        self._store.add_documents(docs)
        return len(docs)
    def as_retriever(self, k: int | None = None) -> VectorStoreRetriever:
        """
        TODO 11：返回检索器

        注意：k 默认从 config.RETRIEVE_TOP_K 取。
              你原来写死了 k=10，这个值应该可配 —— 因为不同文档最优的 k 不一样。
        """
        return self._store.as_retriever(
            search_kwargs={"k": k or config.RETRIEVE_TOP_K}
        )
    def search(self,query:str,k:int|None=None)->list[Document]:
        return self._store.similarity_search(query,k=k or config.RETRIEVE_TOP_K)
    def count(self) -> int:
        try:
            return self._store._collection.count()
        except:
            return -1
    def reset(self)->None:
        """清空。开发时反复调试会用到"""
        try:
            self._store.reset_collection()
        except Exception:
            log.warning("当前 Chroma 版本不支持 reset_collection")
