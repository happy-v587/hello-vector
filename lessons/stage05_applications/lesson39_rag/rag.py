"""离线检索练习。可选 llama.cpp，模型路径由命令行显式提供。"""

import argparse
import json
import subprocess
import sys
from math import sumprod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lessons.stage05_applications.lesson36_bm25.bm25 import bm25
from lessons.stage05_applications.lesson37_hybrid.fusion import fuse

DOCS = json.loads(Path(__file__).with_name("manual.json").read_text())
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
        timeout=90,
    )
    return json.loads(raw)


def rank(q, model=None):
    docs = {k: t for k, (scope, t) in DOCS.items() if scope == "public"}
    query = q.replace("宕机", "宕机 故障转移")
    texts = [query, *docs.values()]
    vectors = embed(model, texts) if model else list(map(encode, texts))
    dense = dict(zip(docs, [sumprod(vectors[0], v) for v in vectors[1:]], strict=True))
    sparse = dict(zip(docs, bm25(query, list(docs.values()))))
    ordered = lambda scores: sorted(scores, key=scores.get, reverse=True)
    merged = fuse(ordered(dense), ordered(sparse))
    matches = [k for k in merged if sumprod(encode(q), encode(docs[k]))]
    return ordered(dense), ordered(sparse), merged, matches


def answer(q, model=None, generator=None, verbose=False):
    dense, sparse, merged, hits = rank(q, model)
    if verbose:
        print("向量", dense, "字符 BM25", sparse, "融合", merged, "主题筛选", hits)
    if not hits:
        return "证据不足"
    key = hits[0]
    evidence = DOCS[key][1]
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
            timeout=90,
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
    parser.add_argument("--embed")
    parser.add_argument("--generate")
    parser.add_argument("--query")
    args = parser.parse_args()
    for q in [args.query] if args.query else CASES:
        print(q)
        print(answer(q, args.embed, args.generate, True))
