"""CPU-only similarity search. No API key, text generation, or external inference."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
FILES = {
    "model.onnx": ("onnx/model_quint8_avx2.onnx", 118453870,
                   "98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f"),
    "tokenizer.json": ("tokenizer.json", 9081518,
                       "2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8"),
}


def assets(folder):
    for name, (path, size, digest) in FILES.items():
        dest = folder / name
        if not dest.exists():
            subprocess.run([
                "curl", "-q", "--silent", "--fail", "--location", "--proto", "=https",
                "--max-filesize", str(size), "--connect-timeout", "8", "--max-time", "65",
                "--output", str(dest), f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{path}",
            ], check=True, timeout=70)
        if dest.stat().st_size != size or hashlib.sha256(dest.read_bytes()).hexdigest() != digest:
            raise ValueError("model asset integrity check failed")


def similarity(folder, texts):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer

    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=128)
    tokenizer.enable_padding(pad_id=1, pad_token="<pad>")
    rows = tokenizer.encode_batch(texts)
    features = {
        "input_ids": np.array([row.ids for row in rows], dtype=np.int64),
        "attention_mask": np.array([row.attention_mask for row in rows], dtype=np.int64),
        "token_type_ids": np.array([row.type_ids for row in rows], dtype=np.int64),
    }
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    engine = ort.InferenceSession(str(folder / "model.onnx"), options, providers=["CPUExecutionProvider"])
    tokens = engine.run(None, {k.name: features[k.name] for k in engine.get_inputs()})[0]
    mask = features["attention_mask"][:, :, None]
    vectors = (tokens * mask).sum(axis=1) / mask.sum(axis=1)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True).clip(min=1e-9)
    return vectors @ vectors.T


def select(scores):
    # Each task has two reference sentences. A close second warrants human review.
    ranked = sorted(((max(scores[i:i+2]), i // 2) for i in range(0, len(scores), 2)), reverse=True)
    best, index = ranked[0]
    if best >= 0.55 and (len(ranked) == 1 or best - ranked[1][0] >= 0.05):
        return index
    return None


def report(folder, plan):
    tasks, items = plan["tasks"], plan["items"]
    if not (1 <= len(tasks) <= 32 and 1 <= len(items) <= 8):
        raise ValueError("invalid batch")
    references = [task[lang][:512] for task in tasks for lang in ("zh", "en")]
    matrix = similarity(folder, references + [item["text"][:512] for item in items])
    lines = [f"### MiniLM · CPU 实际推理 1 批，{len(items)} 条，{len(tasks)} 个候选任务",
             "仅提示语义相近的任务。相似度不代表证据充分或内容重复。", ""]
    for row, item in enumerate(items, start=len(references)):
        choice = select(matrix[row, :len(references)])
        key = tasks[choice]["id"] if choice is not None else None
        if key and not re.fullmatch(r"[a-z0-9-]{1,80}", key):
            raise ValueError("invalid task")
        if "expect" in item and key != item["expect"]:
            raise ValueError("synthetic result mismatch")
        subject = "合成样本" if "expect" in item else "Issue #"
        result = f"建议核对 `{key}`" if key else "没有明确匹配，请人工分诊"
        lines.append(f"- {subject}{int(item['number'])} · {result}")
    return "\n".join(lines)


if __name__ == "__main__":
    folder = Path(os.environ["RUNNER_TEMP"])
    sys.path.insert(0, str(folder / "engine"))
    stage = "校验模型文件"
    try:
        assets(folder)
        stage = "本地推理或核对结果"
        summary = report(folder, json.loads((folder / "match.json").read_text()))
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            print(summary, file=out)
        print(summary)
    except Exception as exc:
        # Exception messages can contain contributor text. Log only the failure class.
        sys.exit(f"{stage}失败 ({type(exc).__name__})")
