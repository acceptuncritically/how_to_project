"""
tests/test_smoke.py —— 第一个测试

你 306 个文件里，0 个测试。

这不是小事。没有测试的直接后果是：**每改一次代码，你都得手动跑一遍整个流程确认没坏。**
这就是"想象不出工程怎么建"的另一个物理原因 —— 你没有可以反复验证的闭环，
所以每次改动都是赌博，改多了就不敢改了。

测试不是为了"证明代码对"，是为了**让你敢改**。
"""

import pytest

from rag_app.ingestion.pipeline import split
from rag_app.chains.rag_chain import _format_docs


def test_split_keeps_content():
    """
    TODO 21：切分不丢内容

    做法：
        1. 造一个长字符串 Document
        2. 切分
        3. 断言：拼回去之后，原文里的每个句子都还在

    这个测试能抓到最常见的 bug：separators 配错导致整段被丢掉。
    """
    raise NotImplementedError("补完这个测试")


def test_split_respects_chunk_size():
    """
    TODO 22：切分不超过 chunk_size

    断言每个 chunk 的长度 <= config.CHUNK_SIZE（允许少量溢出，因为
    RecursiveCharacterTextSplitter 在没有合适分隔符时会硬切）。
    """
    raise NotImplementedError("补完这个测试")


def test_format_docs_empty():
    """
    TODO 23：空结果不崩

    这个是最容易漏的边界情况：向量库里没东西，retriever 返回 []，
    你的 _format_docs 会不会抛异常？
    """
    raise NotImplementedError("补完这个测试")


# ----------------------------------------------------------------------
# 运行方式：
#   pytest -v
#
# 建议：先只写 test_format_docs_empty，跑通，看它变绿。
# 那一刻你就理解了测试的意义 —— 它给你的是"确定感"。
# ----------------------------------------------------------------------
