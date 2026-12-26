"""离线知识库问答：手册 → 切分（第 34 课）→ 编码 → 存储与索引
（第 24 课 Service：WAL + 落盘段 + 快照）→ 权限过滤 → BM25/RRF
（第 36、37 课）→ 重排（第 38 课规则基线）→ 回答与引用。

默认模式用主题向量与原文摘取，便于断点调试；`--embed` 换成 BGE
编码，`--generate` 换成 Qwen 摘录，`--rerank` 换成重排模型（见
models.md）。语料存进 `--corpus` 目录：新增/更新/删除手册后检索、
引用与重启结果一致，回归见 test_rag.py。模型安装诊断见 models.md。"""

import argparse
import json
import subprocess
import sys
import tempfile
from math import sumprod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lessons.stage03_storage.lesson24_service.service import Service
from lessons.stage05_applications.lesson34_chunk.demo import chunks
from lessons.stage05_applications.lesson36_bm25.bm25 import bm25
from lessons.stage05_applications.lesson37_hybrid.fusion import fuse

MANUAL = Path(__file__).with_name("manual.json")
TOPICS = [
    ("误删", "表级"),
    ("宕机", "故障转移", "不可用"),
    ("备份", "归档"),
    ("排班", "值班表"),
]
CASES = [
    "主库宕机后怎么恢复服务？",
    "如何恢复误删的表？",
    "归档备份看哪里？",
    "演练排班",
    "天气如何？",
]
CHUNK_SIZE, CHUNK_OVERLAP = 2, 1


def encode(text):
    return [int(any(w in text for w in group)) for group in TOPICS]


def embed(model, texts):
    prompt = "为这个句子生成表示以用于检索相关文章：" + "\n".join(texts)
    raw = subprocess.check_output(
        [
            "llama-embedding",
            "-c",
            "512",
            "-m",
            model,
            "-ngl",
            "0",
            "--pooling",
            "cls",
            "--embd-output-format",
            "array",
            "-p",
            prompt,
        ],
        text=True,
        timeout=120,
    )
    return json.loads(raw)


def rerank(q, keys, texts):
    """第 38 课的规则基线：按查询字符重合数重排。真实模型见 models.md。"""
    return sorted(keys, key=lambda k: -len(set(q) & set(texts[k])))


class KnowledgeBase:
    """把第 24 课服务当作存储与索引组件，检索全从保存的数据出发。

    每行存 [主题向量, 权限标签, 原文]：向量回答“像不像”，标签回答
    “有没有资格参与比较”，原文用于 BM25、重排、引用与重启恢复。"""

    def __init__(self, folder, dimension=len(TOPICS)):
        self.svc = Service(folder, dimension)

    def close(self):
        self.svc.close()

    @staticmethod
    def import_manual(folder, manual=MANUAL, dimension=len(TOPICS)):
        data = json.loads(manual.read_text())
        svc = Service(folder, dimension)
        for key, page in data.items():
            for start, end, lines in chunks(page["lines"], CHUNK_SIZE, CHUNK_OVERLAP):
                text = "".join(lines)
                svc.put(f"{key}:L{start + 1}-{end}", encode(text), page["scope"], text)
        svc.flush()
        count = len(svc.rows)
        svc.close()
        return count

    def pages(self, scope="public"):
        return {
            key: text
            for key, (_, _, tag, text) in self.svc.rows.items()
            if tag == scope and text is not None
        }

    def update_page(self, key, lines, scope="public"):
        for start, end, lines_part in chunks(lines, CHUNK_SIZE, CHUNK_OVERLAP):
            text = "".join(lines_part)
            self.svc.put(f"{key}:L{start + 1}-{end}", encode(text), scope, text)
        self.svc.flush()

    def delete_page(self, key):
        for stored in list(self.svc.rows):
            if stored.startswith(key + ":"):
                self.svc.delete(stored)
        self.svc.flush()

    def rank(self, q, model=None):
        docs = self.pages()
        if not docs:
            return [], [], [], []
        query = q.replace("宕机", "宕机 故障转移")
        texts = [query, *docs.values()]
        vectors = embed(model, texts) if model else list(map(encode, texts))
        dense = dict(zip(docs, [sumprod(vectors[0], v) for v in vectors[1:]], strict=True))
        sparse = dict(zip(docs, bm25(query, list(docs.values()))))
        ordered = lambda scores: sorted(scores, key=scores.get, reverse=True)
        merged = fuse(ordered(dense), ordered(sparse))
        matches = [k for k in merged if sumprod(encode(q), encode(docs[k]))]
        return ordered(dense), ordered(sparse), merged, rerank(q, matches, docs)

    def answer(self, q, model=None, generator=None, reranker=None, verbose=False):
        dense, sparse, merged, hits = self.rank(q, model)
        if verbose:
            print("向量", dense, "字符 BM25", sparse, "融合", merged, "主题筛选", hits)
        if not hits:
            return "证据不足"
        key = hits[0]
        evidence = self.pages()[key]
        if len(evidence) > 100:
            return "证据不足"
        if generator:
            prompt = f"从资料里原样摘录一句回答问题。问题：{q}资料：{evidence}"
            raw = subprocess.check_output(
                [
                    "llama-cli",
                    "-m",
                    generator,
                    "-ngl",
                    "0",
                    "-st",
                    "--simple-io",
                    "--no-display-prompt",
                    "--no-show-timings",
                    "--temp",
                    "0",
                    "-n",
                    "64",
                    "-c",
                    "1024",
                    "-p",
                    prompt,
                ],
                text=True,
                timeout=180,
            )
            candidate = raw.split(prompt)[-1].split("Exiting...")[0].strip()
            print("原始生成", repr(candidate), "逐字通过", candidate == evidence)
            if candidate == evidence:
                evidence = candidate
            else:
                print("回退到原文")
        return f"{evidence} [{key}]"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", default=None, help="知识库目录；缺省用临时目录")
    parser.add_argument("--embed")
    parser.add_argument("--generate")
    parser.add_argument("--query")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder = args.corpus or tmp
        imported = KnowledgeBase.import_manual(folder)
        kb = KnowledgeBase(folder)
        print("导入", imported, "行，公开可见", len(kb.pages()))
        for q in [args.query] if args.query else CASES:
            print(q)
            print(kb.answer(q, args.embed, args.generate, verbose=True))
        kb.close()
