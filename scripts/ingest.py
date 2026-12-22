"""scripts/ingest.py —— 命令行入库"""

import argparse
import sys
from pathlib import Path

# 开发期让脚本能 import 到 src/ 下的包
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rag_app import config  # noqa: E402
from rag_app.ingestion.pipeline import run  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="把知识库文档写入向量库")
    parser.add_argument(
        "--dir",
        type=Path,
        default=None,
        help=f"知识库目录，默认 {config.KNOWLEDGE_BASE_DIR}",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="入库前先清空向量库",
    )
    args = parser.parse_args()

    config.validate()
    config.ensure_dirs()

    if args.reset:
        from rag_app.core.embeddings import get_embeddings
        from rag_app.retrieval.store import VectorStore

        VectorStore(get_embeddings()).reset()
        print("已清空向量库")

    result = run(args.dir)

    if result["files"] == 0:
        print(f"没有找到文件。把 .txt / .md 放进 {args.dir or config.KNOWLEDGE_BASE_DIR} 再试。")
        return 1

    print(
        f"完成：{result['files']} 个文件 → "
        f"{result['chunks']} 个 chunk，耗时 {result['seconds']}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
