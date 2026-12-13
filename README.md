# 这个目录是什么

这是从你的 `langchain/RAG项目/` 拆出来的**工程骨架**。

不是让你抄。是让你看**同样 7 个文件，换个摆法，为什么就从"练习"变成了"工程"**。

---

## 一、你现在的问题，用一句话说

> 你写的每个文件都是对的，但它们之间没有**方向**。

看你原来的 `RAG项目/`：

```
RAG项目/
├── app_file_loader.py
├── app_qa.py
├── config_data.py
├── file_history_store.py
├── knowledge_base.py
├── rag.py
└── vector_stores.py
```

7 个文件平铺在一个文件夹里。这**不算错**——它比 90% 跟着视频敲的人做得好。

但它有一个隐藏问题：**看不出谁调用谁，也看不出谁依赖谁。**

`rag.py` 里 `import config_data`，`knowledge_base.py` 里也 `import config_data`，`vector_stores.py` 被两边都 import。你打开任何一个文件，都不知道它在整个系统里的位置。

这就是"想象不出来工程怎么建造"的物理原因：**你看到的是一堆零件，不是一张装配图。**

---

## 二、工程的分层，只有一个判断标准

不是"按功能分"，不是"按文件类型分"。

**是按「谁会因为什么原因修改它」分。**

问自己一个问题：*这个东西，未来最可能因为什么被改？*

| 东西 | 最可能因为什么被改 | 所以它该在哪 |
|---|---|---|
| API Key、模型名、切分大小 | 换模型、调参 | `config.py` |
| 用哪个模型、哪个向量库 | 换供应商 | `core/` |
| 文档怎么读、怎么切 | 来了新的文件格式 | `ingestion/` |
| 怎么存、怎么检索 | 数据量变大要换库 | `retrieval/` |
| 提示词怎么写、链怎么串 | 效果不好要调 | `chains/` |
| 对外暴露什么接口 | 前端要改需求 | `api/` |

**一条铁律：改 A 的时候，不应该被迫打开 B。**

你现在的 `rag.py` 里既有提示词模板，又有模型初始化，又有链组装，又有 `if __name__ == "__main__"` 的测试代码。改提示词要打开它，换模型也要打开它，加个接口还要打开它——三件不相干的事挤在一个文件里，这就是"耦合"。

---

## 三、装配图

```
                        main.py
                           │
              ┌────────────┴────────────┐
              │                         │
           api/routes.py            scripts/ingest.py
              │                         │
              ▼                         ▼
        chains/rag_chain.py      ingestion/pipeline.py
              │                         │
              ├────────────┬────────────┘
              ▼            ▼
      retrieval/store.py   core/llm.py
              │            core/embeddings.py
              └────────────┴──────────┐
                                      ▼
                                  config.py
                                  （谁都依赖它，它不依赖任何人）
```

读图规则：**箭头只能向下，不能向上，也不能横着指。**

- `config.py` 在最底下，它不 import 任何自己人。所以它永远能单独测试。
- `core/` 只依赖 `config`。它不知道 RAG 存在。
- `chains/` 依赖 `core` 和 `retrieval`，但 `retrieval` 不知道 `chains` 存在。
- `api/` 在最上面，只有它能 import 业务代码，业务代码永远不 import `api`。

这个规则叫**依赖单向**。它带来的直接好处：你可以把 `api/` 整个删掉，剩下所有代码照样能跑（用 `scripts/ingest.py` 跑）。

**如果你删掉 `api/` 之后代码跑不了了，说明分层错了。**

---

## 四、每个文件该写什么

按顺序看，从下往上：

### `config.py` —— 唯一真相源

只做一件事：把环境变量读进来，变成有类型的对象。

```python
# 所有"会变的东西"只在这里出现一次
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-chat")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
```

**禁止**：这里不能 import 任何自己人，不能写业务逻辑。

判断标准：这个文件应该 30 行以内，且你永远不会因为"功能变了"而改它，只会因为"配置变了"而改它。

---

### `core/llm.py` —— 模型工厂

你原来在 `rag.py` 里写 `ChatDeepSeek(...)`，在 `全能私人助理.py` 里也写了一遍。**两处写，就会有两次不一致。**

工厂函数的意义：整个项目只有一个地方 new 模型。

```python
def get_llm(temperature: float = 0.7):
    return ChatDeepSeek(model=config.MODEL_NAME, temperature=temperature)
```

以后想加缓存、加重试、换供应商，只改这一个函数，全项目生效。

---

### `ingestion/pipeline.py` —— 入库流水线

你原来的 `knowledge_base.py` + `app_file_loader.py` 合并到这里。

关键是把流程写成**三个明确的步骤**，而不是一坨：

```
load(路径) -> [Document]      # 读进来
split(docs) -> [Document]     # 切开
index(docs) -> None           # 入库
```

为什么要拆成三步？因为**出问题的时候你要知道是哪一步出的**。

你之前遇到的那个"智谱向量接口报 400"，如果你有这三步，你可以单独跑 `split()` 看切出来的东西对不对，不用整个流程重跑一遍。

---

### `retrieval/store.py` —— 检索封装

你原来的 `vector_stores.py`。做得挺好的，那个 `VectorStores` 类可以几乎原样搬过来。

只需要改一件事：**它不该自己创建 embedding**，应该由外面传进来。

```python
class VectorStore:
    def __init__(self, embeddings, persist_dir: str):
        ...
```

为什么？因为"用哪个向量模型"是配置问题，不是存储问题。让存储层决定向量模型，就是让仓库管理员决定进货渠道。

**你 `rag.py` 里那条 ✅ 注释（入库和检索必须用同一套向量模型配置）——那条注释本身就是分层的理由。** 当一件事需要靠注释提醒"两边要一致"，说明它该被提到一个地方统一管理。

---

### `chains/rag_chain.py` —— 链组装

你原来的 `rag.py`，去掉 `if __name__ == "__main__"` 那段。

**注意：`if __name__ == "__main__"` 不该出现在业务文件里。** 它是测试代码。测试代码要么进 `tests/`，要么进 `scripts/`。

你 306 个文件里，有 758 处……不对，我数的是含 main 的文件。总之大量文件末尾都挂着一段 `if __name__` 手动测试。这不算错，但它是"练习"的标志——真正的工程用 pytest。

---

### `api/routes.py` —— 对外接口

```python
@router.post("/chat")
def chat(req: ChatRequest) -> ChatResponse:
    ...
```

这一层**只做三件事**：收参数、调业务、返回结果。不写提示词，不碰数据库。

---

### `main.py` —— 唯一的入口

它的职责是**把上面所有东西接起来**：

```python
app = FastAPI()
app.include_router(routes.router)
```

就这几行。如果你在 `main.py` 里看到超过 50 行业务逻辑，说明有东西没分层。

---

## 五、怎么从零画出这张图（这是你要学的方法）

不是先想架构。**是先让它跑起来，再切。**

具体四步：

### 第 1 步：写一个 30 行的丑东西

新建一个空文件夹，一个 `main.py`，把所有逻辑从头到尾线性写下来：

```python
loader = TextLoader("faq.txt")
docs = loader.load()
chunks = splitter.split_documents(docs)
store = InMemoryVectorStore(embeddings)
store.add_documents(chunks)
chain = prompt | model | parser
print(chain.invoke("问题"))
```

**先跑通。** 跑不通就别谈架构。

### 第 2 步：找"变化点"

跑通之后，问自己：**这个文件里，哪几行的修改原因是不一样的？**

- 改 `chunk_size` —— 因为检索效果不好
- 改 `ChatDeepSeek` —— 因为想换模型
- 改提示词 —— 因为回答风格不对

三个不同的修改原因 = 三个不同的文件。

### 第 3 步：每切一刀，写清楚输入输出

切 `splitter` 出来的时候，必须能回答：

- 它收什么？（`list[Document]`）
- 它吐什么？（`list[Document]`）
- 它需要什么外部东西？（`chunk_size`, `overlap`）

答不出来，说明这一刀切错了。

### 第 4 步：删掉测试，看还能不能跑

每切完一次，删掉 `if __name__ == "__main__"`，改成从新入口调用。

**跑不起来 = 切错了。** 这是唯一的验收标准。

---

## 六、给你的具体练习

这个骨架里每个文件我都写好了**注释和 TODO**，代码是空的。

你的任务：

1. 把 `E:\test1\PythonProject\python_learn\langchain\RAG项目\` 的代码，**填进这个骨架**
2. 填的过程中，**不许打开原来的文件复制粘贴**——看着骨架的 TODO 提示，凭记忆重写
3. 卡住了再回去看原文件，看完立刻关掉，继续重写

**为什么必须凭记忆重写？**

因为你现在的能力是"看懂"，不是"写出来"。这两件事在大脑里用的是不同的回路。看懂只需要识别，写出来需要生成。

**重写不出来 = 那个知识点你其实没掌握。** 这不是打击你，这是唯一诚实的检验方式。

---

## 七、关于你的注释

你的注释率是 **18.2%**，2488 行注释 / 13638 行代码。

正常生产代码是 5–10%。你这个数字说明一件事：**你在用注释思考。**

这不算坏习惯——你 `rag.py` 里那段 `❌ 原代码 / ✅ 修正` 的注释，把"为什么不能直接传 dict 给 retriever"讲得比很多博客都清楚。那是**真实的调试洞察**，非常值钱。

但它暴露了一个问题：**这些知识存在注释里，不存在结构里。**

举个具体的：

> 你写了「入库和检索必须使用同一套向量模型配置」

这句话写成了注释。但如果把 embedding 的创建收进 `core/embeddings.py` 一个函数，**这个约束就变成了代码本身，不可能违反，也就不需要注释了。**

**注释应该解释"为什么"，代码结构应该保证"不会错"。**

当你发现自己在写"注意这里要和那里保持一致"的时候——那不是该写注释，那是该重构。

### 一个可执行的改进

以后注释分三类：

| 类型 | 例子 | 该不该留 |
|---|---|---|
| **为什么** | 「这里用 itemgetter 而不是直接传，是因为 retriever 会拿到整个 dict」 | ✅ 留，这是金矿 |
| **是什么** | 「# 创建向量库」「# 定义提示词」 | ❌ 删，代码自己会说 |
| **调试过程** | 「❌ 原来这样写报 400」「✅ 改成这样」 | ⚠️ 移到 commit message 或笔记 |

你现在大量的注释是第二类和第三类。**把第三类移到 git commit 里**——那才是它该待的地方，而且面试时你可以直接翻 commit 历史讲你的排查过程。

---

## 八、验收

填完之后，你应该能做到：

- [ ] 删掉整个 `api/` 目录，`scripts/ingest.py` 还能跑通入库
- [ ] 换掉 `core/llm.py` 里的模型，其他文件一行不改
- [ ] 把 `CHUNK_SIZE` 从 500 改成 200，只改 `.env`，不改代码
- [ ] 新同事（或者三个月后的你）打开 `main.py`，5 分钟内能说清数据怎么流动

第四条最重要。**架构好不好，唯一的标准是：别人能不能快速看懂。**

---

## 附：目录说明

```
rag-app-skeleton/
├── README.md                  ← 你正在读的
├── requirements.txt           ← 依赖清单
├── .env.example               ← 配置模板（真 .env 不进 git）
├── .gitignore
├── src/rag_app/
│   ├── config.py              ← 唯一真相源，不依赖任何人
│   ├── main.py                ← 唯一入口
│   ├── core/
│   │   └── llm.py             ← 模型工厂
│   ├── ingestion/
│   │   └── pipeline.py        ← load → split → index
│   ├── retrieval/
│   │   └── store.py           ← 向量库封装
│   ├── chains/
│   │   └── rag_chain.py       ← 链组装
│   └── api/
│       └── routes.py          ← HTTP 接口
├── tests/
│   └── test_smoke.py          ← 第一个测试
└── scripts/
    └── ingest.py              ← 命令行入库
```
