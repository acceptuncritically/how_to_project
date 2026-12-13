"""
core/embeddings.py —— 向量模型工厂

职责：创建 embedding 客户端。全项目只有这里 new 一次。
约束：只依赖 config。

为什么必须有这个文件：
    你 rag.py 里那条注释写得非常对 ——
        「入库和检索必须使用同一套向量模型配置，保证两边向量在同一个空间」

    但它是注释。注释不会阻止你犯错。

    把 embedding 的创建收进这一个函数之后，
    入库和检索拿到的是同一个工厂的产物，
    想不一致都难 —— 约束从"人的记忆"变成了"代码结构"。

    这是本骨架最重要的一个示范：
    **能靠结构保证的事，不要靠注释提醒。**
"""

from langchain_core.embeddings import Embeddings

from rag_app import config


def get_embeddings() -> Embeddings:
    """
    TODO 24：返回向量模型

    你原来的写法（全能私人助理.py 第 14-18 行）：

        embeddings = OpenAIEmbeddings(
            model="embedding-3",
            openai_api_key=os.environ["ZHIPU_API_KEY"],
            openai_api_base="https://open.bigmodel.cn/api/paas/v4",
        )

    把它搬过来，但做两点改进：
        1. model / key / base_url 全部从 config 取，不写死
        2. 模块级缓存 —— 每次调用都新建客户端很浪费，用 functools.lru_cache

    注意 os.environ["ZHIPU_API_KEY"] 这种写法，key 不存在时会抛 KeyError，
    报错信息是 "ZHIPU_API_KEY" —— 完全看不出是配置问题。
    改成 config.validate() 里统一检查，报错会清楚得多。
    """
    raise NotImplementedError("补完 get_embeddings")
