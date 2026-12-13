"""
scripts/ingest.py —— 命令行入库

职责：从命令行触发一次完整入库。
约束：只是一层薄壳，真正的逻辑在 ingestion/pipeline.py。

为什么单独有个 scripts/ 目录：
    因为"入库"和"问答"是两个独立的使用场景。
    入库是运维动作（偶尔跑一次），问答是在线服务（一直在跑）。
    把它们分开，你才能做到「删掉 api/ 目录，入库照样能跑」——
    这是检验分层是否正确的硬标准。
"""

import sys
from pathlib import Path

# 让脚本能 import 到 src/ 下的包（开发期用，装成包之后就不需要了）
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag_app import config
from rag_app.ingestion.pipeline import run


def main() -> None:
    """
    TODO 20：实现命令行入口

    要求：
        - 支持参数：--dir 指定知识库目录（默认 config.KNOWLEDGE_BASE_DIR）
        - 支持 --reset 先清空向量库再入库
        - 结束时打印统计：文件数、chunk 数、耗时

    提示：用 argparse，不要用 sys.argv 硬取。
    """
    raise NotImplementedError("补完 main")


if __name__ == "__main__":
    config.ensure_dirs()
    main()
