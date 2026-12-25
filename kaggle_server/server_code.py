"""
Day 3 — Kaggle Backend Server for TA Oral-Defense Simulator ("El Zatoona Coach")

Features (all within TIPS Hindawi internship scope):
  1. 4-bit Quantized LLM (BitsAndBytesConfig) on free Kaggle T4 GPU
  2. Live Toggle: Normal AI (base) vs. Trained TA AI (QLoRA adapter from Day 2)
  3. Hybrid RAG: Semantic Embeddings (MiniLM) + BM25 Keyword Search with citations
  4. Session Memory: Tracks scores, history, and weak_topics across turns
  5. Strict Pydantic Schema Validation for grading output
  6. FastAPI + Bearer Auth + ngrok public tunnel (same pattern as Lab 4)
"""

import glob
import json
import os
import re
import threading
from contextlib import nullcontext
from typing import Dict, List, Literal, Optional

import nest_asyncio
import numpy as np
import torch
import uvicorn
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pyngrok import ngrok
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

# ==============================================================================
# 1. CONFIGURATION (Set these in Kaggle before running!)
# ==============================================================================
API_KEY = os.environ.get("TA_COACH_API_KEY", "el-zatoona-secret-key")
NGROK_TOKEN = os.environ.get("NGROK_AUTHTOKEN", "YOUR_NGROK_AUTHTOKEN")
BASE_MODEL_NAME = os.environ.get("BASE_MODEL_NAME", "unsloth/Qwen2.5-7B-Instruct-bnb-4bit")
EMBED_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Auto-detect Day 2's saved LoRA adapter if attached to the Kaggle notebook
def find_adapter_dir() -> Optional[str]:
    candidates = [
        "/kaggle/working/ta_lora_adapter",
        "./ta_lora_adapter",
    ]
    candidates.extend(glob.glob("/kaggle/input/**/ta_lora_adapter", recursive=True))
    # Fallback: Kaggle sometimes renames/flattens output directories
    for cfg in glob.glob("/kaggle/input/**/adapter_config.json", recursive=True):
        candidates.append(os.path.dirname(cfg))
    for path in candidates:
        if os.path.isdir(path) and os.path.exists(os.path.join(path, "adapter_config.json")):
            return path
    return None


# ==============================================================================
# 2. SCHEMAS (PydanticOutputParser contract)
# ==============================================================================
class FileDoc(BaseModel):
    filename: str
    content: str


class IngestRequest(BaseModel):
    session_id: str = "default"
    files: List[FileDoc]
    clear_existing: bool = True


class AskRequest(BaseModel):
    session_id: str = "default"
    difficulty: Literal["Chill", "Strict", "Final Boss"] = "Strict"
    topic_hint: Optional[str] = None
    use_trained_ta: bool = True


class EvaluateRequest(BaseModel):
    session_id: str = "default"
    difficulty: Literal["Chill", "Strict", "Final Boss"] = "Strict"
    question: str
    student_answer: str
    context: Optional[str] = None
    use_trained_ta: bool = True


class EvaluationResult(BaseModel):
    score_out_of_10: int = Field(..., ge=0, le=10)
    verdict: str
    missing_concept: str
    ready_to_say_answer: str
    follow_up_question: str
    weak_topic: str


class ZatoonaRequest(BaseModel):
    session_id: str = "default"


class ResetRequest(BaseModel):
    session_id: str = "default"


# ==============================================================================
# 3. HYBRID RAG STORE (Semantic Embeddings + BM25 Keyword Search)
# ==============================================================================
def chunk_text(filename: str, text: str, chunk_size: int = 750, overlap: int = 120) -> List[dict]:
    """Splits a file into overlapping chunks preserving approximate line numbers."""
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []
    lines = text.split("\n")
    chunks = []
    cur_lines = []
    cur_len = 0
    start_line = 1

    for idx, line in enumerate(lines, start=1):
        cur_lines.append(line)
        cur_len += len(line) + 1
        if cur_len >= chunk_size:
            chunks.append({
                "source": filename,
                "start_line": start_line,
                "end_line": idx,
                "text": "\n".join(cur_lines).strip(),
            })
            # Overlap: keep last few lines
            overlap_lines = []
            ov_len = 0
            for ln in reversed(cur_lines):
                if ov_len + len(ln) > overlap and overlap_lines:
                    break
                overlap_lines.insert(0, ln)
                ov_len += len(ln) + 1
            cur_lines = overlap_lines
            cur_len = ov_len
            start_line = max(1, idx - len(overlap_lines) + 1)

    if cur_lines:
        chunks.append({
            "source": filename,
            "start_line": start_line,
            "end_line": len(lines),
            "text": "\n".join(cur_lines).strip(),
        })
    return chunks


class HybridRAG:
    def __init__(self, embedder: SentenceTransformer):
        self.embedder = embedder
        self.chunks: List[dict] = []
        self.embeddings: Optional[np.ndarray] = None
        self.bm25: Optional[BM25Okapi] = None

    def clear(self):
        self.chunks = []
        self.embeddings = None
        self.bm25 = None

    def add_documents(self, files: List[FileDoc], clear_existing: bool = True):
        if clear_existing:
            self.clear()
        new_chunks = []
        for doc in files:
            new_chunks.extend(chunk_text(doc.filename, doc.content))
        if not new_chunks:
            return 0
        self.chunks.extend(new_chunks)

        texts = [c["text"] for c in self.chunks]
        self.embeddings = self.embedder.encode(texts, normalize_embeddings=True)
        tokenized = [re.findall(r"[a-zA-Z0-9_]+", t.lower()) for t in texts]
        self.bm25 = BM25Okapi(tokenized)
        return len(self.chunks)

    def retrieve(self, query: str, top_k: int = 3) -> List[dict]:
        if not self.chunks or self.embeddings is None or self.bm25 is None:
            return []
        q_emb = self.embedder.encode([query], normalize_embeddings=True)[0]
        sem_scores = self.embeddings @ q_emb

        q_toks = re.findall(r"[a-zA-Z0-9_]+", query.lower())
        bm_scores = self.bm25.get_scores(q_toks) if q_toks else np.zeros(len(self.chunks))
        bm_norm = bm_scores / (bm_scores.max() + 1e-6) if bm_scores.max() > 0 else bm_scores

        # Hybrid fusion: 60% semantic + 40% exact keyword (great for register names like RCGCGPIO / 0x13!)
        combined = 0.6 * sem_scores + 0.4 * bm_norm
        top_idx = np.argsort(combined)[::-1][:top_k]
        results = []
        for i in top_idx:
            c = dict(self.chunks[int(i)])
            c["score"] = round(float(combined[int(i)]), 3)
            results.append(c)
        return results


# ==============================================================================
# 4. SESSION MEMORY
# ==============================================================================
SESSIONS: Dict[str, dict] = {}


def get_session(session_id: str) -> dict:
    if session_id not in SESSIONS:
        SESSIONS[session_id] = {
            "rag": HybridRAG(embedder),
            "history": [],          # list of {"question", "student_answer", "eval"}
            "weak_topics": {},      # topic -> count
            "asked_questions": [],  # avoid repeats
            "chunk_cursor": 0,      # rotate across chunks when no topic_hint given
        }
    return SESSIONS[session_id]


# ==============================================================================
# 5. LOAD MODELS (4-bit Quantized Base + Optional LoRA Adapter + Embedder)
# ==============================================================================
print("Loading embedding model:", EMBED_MODEL_NAME)
embedder = SentenceTransformer(EMBED_MODEL_NAME)

print("Loading 4-bit quantized base LLM:", BASE_MODEL_NAME)
tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_NAME, use_fast=True)

# Pre-quantized Unsloth bnb-4bit checkpoints already embed quantization_config;
# passing another BitsAndBytesConfig can raise a ValueError in newer transformers.
if "bnb-4bit" in BASE_MODEL_NAME.lower():
    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL_NAME,
        device_map="auto",
    )
else:
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
    )
    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL_NAME,
        quantization_config=bnb_config,
        device_map="auto",
    )

ADAPTER_DIR = find_adapter_dir()
HAS_ADAPTER = False
if ADAPTER_DIR:
    try:
        from peft import PeftModel
        print("Found Day 2 LoRA adapter! Loading:", ADAPTER_DIR)
        model = PeftModel.from_pretrained(base_model, ADAPTER_DIR)
        HAS_ADAPTER = True
    except Exception as e:
        print("Warning: failed to load LoRA adapter, falling back to base model:", e)
        model = base_model
else:
    print("No ta_lora_adapter found yet — running with Base model only.")
    model = base_model

model.eval()
GEN_LOCK = threading.Lock()


def generate_chat(messages: List[dict], use_trained_ta: bool = True, max_new_tokens: int = 320, temperature: float = 0.2) -> str:
    """Thread-safe generation with live Normal AI vs. Trained TA AI toggle."""
    prompt_text = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    inputs = tokenizer(prompt_text, return_tensors="pt").to(model.device)

    with GEN_LOCK:
        ctx = model.disable_adapter() if (HAS_ADAPTER and not use_trained_ta) else nullcontext()
        with ctx, torch.no_grad():
            do_sample = temperature > 0.0
            gen_kwargs = {
                "max_new_tokens": max_new_tokens,
                "do_sample": do_sample,
                "pad_token_id": tokenizer.eos_token_id,
            }
            if do_sample:
                gen_kwargs["temperature"] = temperature
                gen_kwargs["top_p"] = 0.9
            out = model.generate(**inputs, **gen_kwargs)

    reply = tokenizer.decode(
        out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True
    ).strip()
    return reply


# ==============================================================================
# 6. PROMPTS & JSON PARSER
# ==============================================================================
TA_SYSTEM_PROMPT = (
    "You are a sharp, fair, strict university Teaching Assistant running an "
    "oral project defense. You grade the student's answer strictly based on "
    "the provided project context and question. Never hand out free 9s or 10s "
    "to vague answers. If the student says 'I don't know', gives no real answer, "
    "or writes nonsense, ALWAYS score 0/10. Call out missing magic numbers, "
    "hardware trade-offs, "
    "or edge cases clearly, and give a concise ready-to-say answer the student "
    "can repeat out loud. Respond ONLY with a valid JSON object matching the "
    "required schema: score_out_of_10, verdict, missing_concept, "
    "ready_to_say_answer, follow_up_question, weak_topic."
)

ASK_SYSTEM_PROMPT = (
    "You are a university Teaching Assistant running a live oral project defense. "
    "Ask EXACTLY ONE sharp, specific question grounded in the provided project snippet. "
    "Target magic numbers, register settings, design trade-offs, edge cases, or 'what happens if...' "
    "questions. Return ONLY the question text (1-2 sentences, no preamble, no bullet list)."
)


def extract_json_dict(text: str) -> Optional[dict]:
    """Robustly extract the first valid JSON object using JSONDecoder.raw_decode."""
    text = text.strip()
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, _ = decoder.raw_decode(text[i:])
                if isinstance(obj, dict):
                    return obj
            except Exception:
                continue
    return None


def parse_eval_safely(raw_text: str) -> EvaluationResult:
    data = extract_json_dict(raw_text) or {}
    score = data.get("score_out_of_10", 5)
    try:
        score = int(round(float(score)))
    except Exception:
        score = 5
    score = max(0, min(10, score))

    default_verdict = (
        "Strong" if score >= 8 else ("Partially Correct" if score >= 5 else ("Needs Work" if score >= 3 else "Incorrect"))
    )
    return EvaluationResult(
        score_out_of_10=score,
        verdict=str(data.get("verdict") or default_verdict),
        missing_concept=str(data.get("missing_concept") or raw_text[:280]),
        ready_to_say_answer=str(data.get("ready_to_say_answer") or "Review the cited project snippet and state the exact mechanism and trade-off."),
        follow_up_question=str(data.get("follow_up_question") or "Can you explain the exact code line or register responsible for that?"),
        weak_topic=str(data.get("weak_topic") or "Project Fundamentals"),
    )


# ==============================================================================
# 7. FASTAPI APP & ENDPOINTS
# ==============================================================================
app = FastAPI(title="El Zatoona — TA Oral-Defense Simulator API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def check_auth(authorization: Optional[str]):
    if authorization != f"Bearer {API_KEY}":
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "base_model": BASE_MODEL_NAME,
        "adapter_loaded": HAS_ADAPTER,
        "adapter_dir": ADAPTER_DIR,
        "active_sessions": len(SESSIONS),
    }


@app.post("/ingest")
def ingest(req: IngestRequest, authorization: str = Header(None)):
    check_auth(authorization)
    sess = get_session(req.session_id)
    count = sess["rag"].add_documents(req.files, clear_existing=req.clear_existing)
    if req.clear_existing:
        sess["chunk_cursor"] = 0
    return {
        "status": "indexed",
        "files": [f.filename for f in req.files],
        "total_chunks": count,
    }


@app.post("/ask")
def ask(req: AskRequest, authorization: str = Header(None)):
    check_auth(authorization)
    sess = get_session(req.session_id)
    rag: HybridRAG = sess["rag"]
    if not rag.chunks:
        raise HTTPException(status_code=400, detail="No project files uploaded yet. Call /ingest first.")

    # Adaptive memory: prefer a weak topic if no explicit hint was given
    weak_sorted = sorted(sess["weak_topics"].items(), key=lambda kv: kv[1], reverse=True)
    target_topic = req.topic_hint or (weak_sorted[0][0] if weak_sorted and len(sess["history"]) % 2 == 1 else None)

    if target_topic:
        hits = rag.retrieve(target_topic, top_k=2)
    else:
        idx = sess["chunk_cursor"] % len(rag.chunks)
        sess["chunk_cursor"] += 1
        hits = [rag.chunks[idx]]

    context_text = "\n\n---\n\n".join(
        f"[{h['source']} lines {h['start_line']}-{h['end_line']}]\n{h['text']}" for h in hits
    )
    already_asked = "\n".join(f"- {q}" for q in sess["asked_questions"][-6:]) or "(none yet)"

    user_prompt = (
        f"Difficulty: {req.difficulty} TA\n"
        f"Focus Topic: {target_topic or 'Pick the juiciest trade-off, register, or edge case in this snippet'}\n\n"
        f"Project Snippet:\n{context_text}\n\n"
        f"Already Asked (do NOT repeat):\n{already_asked}\n\n"
        "Ask one sharp oral-defense question now."
    )
    question = generate_chat(
        [
            {"role": "system", "content": ASK_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        use_trained_ta=req.use_trained_ta,
        max_new_tokens=110,
        temperature=0.5,
    )
    sess["asked_questions"].append(question)
    return {
        "question": question,
        "context": context_text,
        "citations": [
            {"source": h["source"], "start_line": h["start_line"], "end_line": h["end_line"]}
            for h in hits
        ],
        "targeted_weak_topic": target_topic,
    }


@app.post("/evaluate")
def evaluate(req: EvaluateRequest, authorization: str = Header(None)):
    check_auth(authorization)
    sess = get_session(req.session_id)
    rag: HybridRAG = sess["rag"]

    citations = []
    context_text = req.context or ""
    if not context_text and rag.chunks:
        hits = rag.retrieve(req.question + " " + req.student_answer, top_k=2)
        context_text = "\n\n---\n\n".join(
            f"[{h['source']} lines {h['start_line']}-{h['end_line']}]\n{h['text']}" for h in hits
        )
        citations = [
            {"source": h["source"], "start_line": h["start_line"], "end_line": h["end_line"]}
            for h in hits
        ]

    user_prompt = (
        f"Difficulty: {req.difficulty} TA\n"
        f"Project Context:\n{context_text}\n\n"
        f"TA Question: {req.question}\n"
        f"Student Answer: {req.student_answer}\n\n"
        "Grade the student strictly and return JSON only."
    )
    raw_reply = generate_chat(
        [
            {"role": "system", "content": TA_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        use_trained_ta=req.use_trained_ta,
        max_new_tokens=220,
        temperature=0.0,
    )
    parsed = parse_eval_safely(raw_reply)

    # Update session memory only for Trained TA mode (keeps comparison clean!)
    if req.use_trained_ta:
        sess["history"].append({
            "question": req.question,
            "student_answer": req.student_answer,
            "eval": parsed.model_dump(),
        })
        if parsed.score_out_of_10 <= 7:
            t = parsed.weak_topic
            sess["weak_topics"][t] = sess["weak_topics"].get(t, 0) + 1

    return {
        "mode": "trained_ta" if (req.use_trained_ta and HAS_ADAPTER) else "base_model",
        "adapter_available": HAS_ADAPTER,
        "evaluation": parsed.model_dump(),
        "citations": citations,
        "weak_topics": sess["weak_topics"],
        "questions_answered": len(sess["history"]),
        "avg_score": round(
            sum(h["eval"]["score_out_of_10"] for h in sess["history"]) / max(1, len(sess["history"])), 1
        ) if sess["history"] else None,
        "raw_reply": raw_reply,
    }


@app.post("/zatoona")
def zatoona(req: ZatoonaRequest, authorization: str = Header(None)):
    check_auth(authorization)
    sess = get_session(req.session_id)
    if not sess["history"]:
        return {
            "summary_markdown": "No answered questions yet! Answer at least one TA question first to generate your Zatoona cheat sheet.",
            "weak_topics": {},
            "avg_score": None,
        }

    weak_sorted = sorted(sess["weak_topics"].items(), key=lambda kv: kv[1], reverse=True)
    avg_score = round(
        sum(h["eval"]["score_out_of_10"] for h in sess["history"]) / len(sess["history"]), 1
    )

    lines = [
        "# El Zatoona — Post-Session TA Defense Cheat Sheet",
        "",
        f"- **Questions Practiced:** {len(sess['history'])}",
        f"- **Average Score:** {avg_score} / 10",
        f"- **Top Weak Spots:** {', '.join(f'{k} ({v}x)' for k, v in weak_sorted) if weak_sorted else 'None — crushed it!'}",
        "",
        "## Question-by-Question Review & Ready-to-Say Answers",
        "",
    ]
    for i, h in enumerate(sess["history"], start=1):
        ev = h["eval"]
        lines.extend([
            f"### Q{i}: {h['question']}",
            f"- **Score:** {ev['score_out_of_10']}/10 ({ev['verdict']})",
            f"- **Weak Topic:** {ev['weak_topic']}",
            f"- **What You Missed:** {ev['missing_concept']}",
            f"- **Say This Out Loud:** {ev['ready_to_say_answer']}",
            "",
        ])

    return {
        "summary_markdown": "\n".join(lines),
        "weak_topics": sess["weak_topics"],
        "avg_score": avg_score,
        "questions_answered": len(sess["history"]),
    }


@app.post("/reset")
def reset(req: ResetRequest, authorization: str = Header(None)):
    check_auth(authorization)
    if req.session_id in SESSIONS:
        del SESSIONS[req.session_id]
    return {"status": "reset", "session_id": req.session_id}


def start_server(port: int = 8000):
    global _SERVER_STARTED
    if globals().get("_SERVER_STARTED"):
        print("Server is already running on port", port)
        return
    nest_asyncio.apply()
    if NGROK_TOKEN and NGROK_TOKEN != "YOUR_NGROK_AUTHTOKEN":
        try:
            ngrok.kill()
        except Exception:
            pass
        try:
            ngrok.set_auth_token(NGROK_TOKEN)
        except Exception:
            pass
        public_url = ngrok.connect(port).public_url
        print("=" * 65)
        print(f"PUBLIC BASE URL : {public_url}")
        print(f"HEALTH CHECK    : {public_url}/health")
        print(f"API KEY         : {API_KEY}")
        print(f"ADAPTER LOADED  : {HAS_ADAPTER}")
        print("=" * 65)
    else:
        print("WARNING: Set NGROK_AUTHTOKEN to expose a public URL.")

    def _run():
        uvicorn.run(app, host="0.0.0.0", port=port)

    threading.Thread(target=_run, daemon=True).start()
    _SERVER_STARTED = True


# Only auto-start when executed directly as a standalone .py script (NOT inside Jupyter/Kaggle cells)
if __name__ == "__main__" and "get_ipython" not in globals():
    start_server(8000)
