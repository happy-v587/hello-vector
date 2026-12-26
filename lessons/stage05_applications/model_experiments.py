"""第 35、38 课可选实验：同一语料、切分、问题与标签下比较
两个真实编码器与三种重排方式。模型路径由命令行显式提供，不随
教材分发。规则方法只作解释性基线，不叫“模型学习”。

- 编码器：BGE small-zh（cls 池化）、Qwen2.5-0.5B（last 池化）、
  字符重合基线。固定语料与问题，分别记录命中、编码延迟与维度。
- 重排：规则基线、Qwen 逐对“相关/不相关”判断（真实模型）、
  以及 `--rerank` 指向专用重排模型时的 llama-retrieval 通道。
运行时间与环境随机器变化，输出只用于流程演示。"""

import argparse
import json
import subprocess
import time
from math import sumprod
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANUAL = HERE / "lesson39_rag" / "manual.json"
QUESTIONS = [
    ("主库宕机后怎么恢复服务？", "B"),
    ("如何恢复误删的表？", "A"),
    ("归档备份看哪里？", "C"),
]


def pages():
    data = json.loads(MANUAL.read_text())
    return {k: p for k, p in data.items() if p["scope"] == "public"}


def llama_embed(model, texts, pooling, timeout=600):
    prompt = "\n".join(texts)
    args = [
        "llama-embedding", "-c", "512", "-m", model, "-ngl", "0",
        "--pooling", pooling, "--embd-normalize", "2",
        "--embd-output-format", "array", "-p", prompt,
    ]
    start = time.perf_counter()
    raw = subprocess.check_output(args, text=True, timeout=timeout)
    elapsed = time.perf_counter() - start
    return json.loads(raw), elapsed


def hits1(queries, score, keys):
    """score(q, k) 越大越相关；返回第一名命中的题数。"""
    hit = 0
    for q, label in queries:
        order = sorted(keys, key=lambda k: -score(q, k))
        hit += order[0] == label
    return hit


def rerank_rule(q, candidates, texts):
    return sorted(candidates, key=lambda k: -len(set(q) & set(texts[k])))


def parse_verdict(raw, prompt):
    """从 llama-cli 输出里提取“相关/不相关”判断。解析失败按不相关。"""
    body = raw.split(prompt)[-1].split("Exiting...")[0].strip()
    return 1 if "相关" in body and "不相关" not in body else 0


def rerank_llm(q, candidates, texts, model, timeout=600):
    """Qwen 逐对判断：只回答“相关/不相关”，解析失败按不相关。"""
    scores = {}
    for k in candidates:
        prompt = f'判断资料能否回答问题，只回答"相关"或"不相关"。问题：{q} 资料：{texts[k]}'
        raw = subprocess.check_output(
            ["llama-cli", "-m", model, "-ngl", "0", "-st", "--simple-io",
             "--no-display-prompt", "--no-show-timings", "--temp", "0",
             "-n", "16", "-c", "1024", "-p", prompt],
            text=True, timeout=timeout,
        )
        scores[k] = parse_verdict(raw, prompt)
    return sorted(candidates, key=lambda k: (-scores[k], k)), scores


def rerank_retrieval(q, candidates, texts, model):
    """专用重排模型的 llama-retrieval 通道，模型文件由读者准备。"""
    import tempfile

    payload = json.dumps(
        {"query": q, "documents": [{"id": k, "text": texts[k]} for k in candidates]}
    )
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
        f.write(payload + "\n")
        name = f.name
    try:
        raw = subprocess.check_output(
            ["llama-retrieval", "-m", model, "-c", "1024", "--jsonl-in",
             "--jsonl-out", "--batch-size", "8", "-f", name],
            text=True, timeout=600,
        )
    finally:
        Path(name).unlink()
    scored = {}
    for line in raw.splitlines():
        row = json.loads(line)
        for doc in row.get("documents", []):
            scored[doc["id"]] = doc.get("score", 0.0)
    return sorted(candidates, key=lambda k: -scored.get(k, 0.0)), scored


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bge", default=".models/b.gguf")
    parser.add_argument("--qwen", default=".models/q.gguf")
    parser.add_argument("--rerank", help="专用重排模型 GGUF，缺省跳过")
    args = parser.parse_args()
    docs = pages()
    keys = list(docs)
    texts = {k: "".join(docs[k]["lines"]) for k in keys}
    queries = [(q.replace("宕机", "宕机 故障转移"), g) for q, g in QUESTIONS]
    print("语料", len(docs), "篇，问题", len(queries), "条")
    # 编码器对比：固定语料与问题，逐一记录命中、编码延迟与维度
    bge_vecs, bge_ms = llama_embed(
        args.bge, [*[q for q, _ in queries], *texts.values()], "cls"
    )
    assert len(bge_vecs) == len(queries) + len(keys), "BGE 输出条数不符"
    print("BGE 维度", len(bge_vecs[0]), "编码延迟 ms", round(bge_ms * 1000, 1))
    qwen_vecs, qwen_ms = llama_embed(
        args.qwen, [*[q for q, _ in queries], *texts.values()], "last"
    )
    assert len(qwen_vecs) == len(queries) + len(keys), "Qwen 输出条数不符"
    print("Qwen-last 维度", len(qwen_vecs[0]), "编码延迟 ms", round(qwen_ms * 1000, 1))
    qs = [q for q, _ in queries]
    bge_q = dict(zip(qs, bge_vecs[: len(qs)]))
    bge_d = dict(zip(keys, bge_vecs[len(qs):]))
    qwen_q = dict(zip(qs, qwen_vecs[: len(qs)]))
    qwen_d = dict(zip(keys, qwen_vecs[len(qs):]))
    char = lambda q, k: len(set(q) & set(texts[k]))
    print("字符重合命中", hits1(queries, char, keys), "/", len(queries))
    print("BGE 命中", hits1(queries, lambda q, k: sumprod(bge_q[q], bge_d[k]), keys), "/", len(queries))
    print("Qwen-last 命中", hits1(queries, lambda q, k: sumprod(qwen_q[q], qwen_d[k]), keys), "/", len(queries))
    # 重排对比：同一候选集，规则与真实模型分开报告
    q = qs[0]
    candidates = [k for k in keys if k != "C"]
    print("重排规则基线", rerank_rule(q, candidates, texts))
    llm_order, llm_scores = rerank_llm(q, candidates, texts, args.qwen)
    print("Qwen 逐对判断", llm_order, llm_scores)
    if args.rerank:
        order, scores = rerank_retrieval(q, candidates, texts, args.rerank)
        print("专用重排模型", order, scores)
    else:
        print("未提供 --rerank，专用重排模型通道跳过（见 models.md）")
