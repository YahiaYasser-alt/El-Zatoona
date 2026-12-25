# 🚀 [Tips Hindawi](https://www.tipshindawi.com/) Challenge (Nov–Dec) 2026

> 🏆 This repository is my official submission for the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (Nov–Dec) 2026**.

## 👤 Participant

| Field            | Value                                                              |
| ---------------- | ------------------------------------------------------------------ |
| Full Name        | Yahia Yasser Fathy                                                 |
| Project Name     | El Zatoona — AI Oral-Defense Simulator                             |
| GitHub Username  | [@YahiaYasser-alt](https://github.com/YahiaYasser-alt)             |
| Challenge Batch  | Nov–Dec 2026 *(template originally listed June–July 2026)*         |
| Training Program | Large Language Models (LLMs) Program                               |
| Organization     | [**Edrak for Ai**](https://edrak4ai.com/en)                        |

---

# 📖 Project Overview

**El Zatoona** is an AI-powered oral-defense coach built for university engineering students preparing for lab and project discussions.

Instead of giving vague advice like a generic chatbot, you upload your actual source code, markdown notes, or PDF lecture slides. El Zatoona indexes your files using **Hybrid RAG** (semantic embeddings + BM25 keyword search), grills you like a real Teaching Assistant (*Lenient*, *Strict*, or *Panel* mode), grades your answers strictly out of 10 in validated JSON, flags exact missing concepts, gives you a ready-to-say answer, remembers your weak topics for targeted follow-ups, and generates a printable post-session **El Zatoona cheat sheet**.

It also includes a **custom QLoRA-fine-tuned examiner adapter** trained with **Unsloth** on 144 realistic TA grading examples across 5 Fall 2026 computer engineering courses (Embedded Systems, Software Design Patterns, Digital Image Processing, Software Project Management, and Design & Analysis of Algorithms), with a live **Base Model vs. Fine-Tuned Adapter** side-by-side comparison toggle on the same GPU copy.

---

# ✨ Features

* **Hybrid RAG with exact line citations:** Combines `all-MiniLM-L6-v2` semantic search (60%) with `BM25` exact keyword matching (40%) so hex constants, registers, and symbol names (like `RCGCGPIO` or `0x13`) are retrieved accurately with source file & line ranges.
* **Custom QLoRA Fine-Tuned TA Examiner:** Trained via Unsloth on 144 structured grading examples covering all 5 courses (scores `0–10`, including explicit `0/10` scoring for `"I don't know"` / no-answer responses) across `Chill`, `Strict`, and `Final Boss` strictness modes.
* **Live Base vs. Adapter Comparison:** Toggle or grade side-by-side on a single 4-bit quantized `Qwen2.5-7B-Instruct` GPU instance using `disable_adapter()` — zero extra VRAM required.
* **Adaptive Session Memory:** Tracks weak topics (any score `<= 7/10`), avoids repeating recently asked questions, and steers alternating turns back to your weakest areas.
* **Strict Structured Output (`Pydantic`):** Returns validated `score_out_of_10`, `verdict`, `missing_concept`, `ready_to_say_answer`, `follow_up_question`, and `weak_topic` fields with a `JSONDecoder.raw_decode` safety parser so malformed text never crashes the UI.
* **Full Web Studio + Streamlit Backup:**
  * Standalone zero-build web frontend (`web/` + `serve.py` local proxy with CORS handling, `no-store` caching, path-traversal protection, and `pypdf` PDF text extraction).
  * 4 tabs: **Practice** (radial score rings, sparkline trajectory, copyable answers, clickable follow-ups, shortcuts), **Files** (drag-and-drop + `.pdf` + 5-course preset bank), **Progress** (KPIs, trend chart, filterable transcript), and **Cheat Sheet** (printable A4 handout + `.md` export), plus dark/light mode.
  * Includes a local preview mode (16 authentic sample questions across all 5 courses) and a backup Streamlit frontend (`app/app.py`).

---

# 🛠️ Technologies Used

* **LLM & Optimization:** `Qwen2.5-7B-Instruct` (4-bit NF4 quantized via `BitsAndBytesConfig`), `Unsloth`, `PEFT` (QLoRA `r=16, alpha=16`), `TRL` (`SFTTrainer`), `transformers`, `accelerate`
* **Hybrid RAG & Data:** `sentence-transformers` (`all-MiniLM-L6-v2`), `rank-bm25`, `numpy`, `pypdf`, custom JSONL dataset (`data/build_dataset.py`)
* **Backend API & Tunnel:** `FastAPI`, `Uvicorn`, `Pydantic`, `pyngrok`, `nest_asyncio` (hosted on free Kaggle T4 GPU)
* **Frontend:**
  * Primary: Vanilla HTML / CSS / JavaScript (`web/`) served via Python standard-library proxy (`serve.py`)
  * Backup: `Streamlit` (`app/app.py`)
* **Dev & Evaluation Environment:** Kaggle Notebooks (GPU T4), Python 3.10+

---

# ⚙️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/YahiaYasser-alt/El-Zatoona.git
cd El-Zatoona
```

### 2. Local Web App (Primary UI — zero build step)
Only `pypdf` is needed if you want to upload PDF files (everything else uses Python's standard library):
```bash
pip install pypdf
python serve.py
```
Open `http://localhost:3000` in your browser.

*(Optional)* **Streamlit Backup UI:**
```bash
pip install -r app/requirements.txt
streamlit run app/app.py
```

### 3. Train the Custom TA Adapter on Kaggle (Day 2)
1. Upload `data/ta_train.jsonl` (144 examples) and `data/ta_eval.jsonl` (8 held-out examples) as a Kaggle Dataset.
2. Import `notebooks/day2_train_ta_unsloth.ipynb` on Kaggle with **Accelerator: GPU T4 x2** (or T4) and **Internet: ON**.
3. Attach the dataset via **+ Add Input** and run all cells (~15–20 minutes).
4. Save the notebook output (`ta_lora_adapter/` + `comparison_report.json`).

### 4. Launch the Kaggle Backend Server (Day 3)
1. Import `kaggle_server/kaggle_backend_server.ipynb` on Kaggle (**GPU T4**, **Internet: ON**).
2. Attach your Day 2 output via **+ Add Input** so `ta_lora_adapter/` is auto-detected.
3. Paste your free ngrok authtoken in Cell 2 (`https://dashboard.ngrok.com/get-started/your-authtoken`).
4. Run all cells and copy the printed `PUBLIC BASE URL` and `API KEY`.

---

# 🚀 Usage

1. Start `python serve.py` and open `http://localhost:3000`.
2. **Preview Mode (no GPU needed):** Click **Files** to pick any of the 5 courses (or **All 5 courses**), return to **Practice**, type your answer (or click **Try weak sample answer**), and hit **Submit answer** (`Ctrl+Enter`).
3. **Live Kaggle GPU Mode:**
   * Click the top-right **Preview** chip to open the Connection modal.
   * Select **Live Kaggle GPU**, paste your `ngrok` URL + Bearer API key (`el-zatoona-secret-key`), and click **Test connection**.
   * Upload your project's code, markdown, or PDF files in the **Files** tab (auto-syncs to Kaggle).
   * Toggle **Compare models** to grade any answer with both the Base model and your Fine-Tuned QLoRA TA side-by-side.
4. Review your score trajectory and weak spots in **Progress**, then export or print your session handout in **Cheat Sheet**.

---

# 📸 Demo

![El Zatoona — Practice Studio](docs/practice.png)

![Kaggle T4 Base vs. Trained TA Results](docs/kaggle_comparison.png)

* **Architecture & TA Study Sheet:** [El_Zatoona_Coach_Zatoona.pdf](El_Zatoona_Coach_Zatoona.pdf) (3-page plain-English overview & rapid-fire Q&A)
* **Pitch Outline:** [PITCH_OUTLINE.md](PITCH_OUTLINE.md)
* *Live comparison demo screenshot & short backup video will be added after running Day 2 on Kaggle GPU.*

---

# 📈 Results

### Held-Out Evaluation (8 unseen TA questions — `data/ta_eval.jsonl`)

Measured directly on Kaggle GPU T4 using `notebooks/day2_train_ta_unsloth.ipynb`:

| Metric                         | Base Model (`Qwen2.5-7B` 4-bit) | Fine-Tuned TA (`+ QLoRA`) | Improvement                |
| ------------------------------ | ------------------------------- | ------------------------- | -------------------------- |
| Valid JSON %                   | **100.0%**                      | **100.0%**                | Maintained                 |
| Exact Schema Compliance %      | **100.0%**                      | **100.0%**                | Maintained                 |
| Avg Score Error (lower=better) | **3.62 pts**                    | **1.12 pts**              | **-2.50 pts (69.1% lower)**|

Fine-tuning on just 144 course-specific examples cut grading error on unseen oral-defense questions by **more than 3×** (`3.62 → 1.12` points out of 10) while keeping **100%** strict JSON schema compliance.

### Project Verification (Local)
* `144` balanced training examples + `8` held-out unseen test examples across all 5 courses (scores `0–10`, including `11` pure `0/10` no-answer examples).
* `10/10` automated checks passing (Python syntax, notebook AST & Day 3 sync, `raw_decode` JSON parser edge cases, PDF extraction, path-traversal protection `403`, cache headers, and proxy `400`/`504` handling).
* Live browser verification passing across all 4 tabs, dark/light mode, connection modal, and `0/10` / `10/10` / partial-contrast grading with `0` console errors.

---

# 🔮 Future Improvements

* Add voice input (Whisper) and spoken TA replies (TTS) for realistic spoken oral-defense rehearsals.
* Support Arabic / Egyptian-Arabic TA coaching mode alongside English technical explanations.
* Deploy the FastAPI inference backend to an always-on cloud GPU server instead of an ephemeral Kaggle + `ngrok` session.

---

# 📚 About the Challenge

This project was developed as part of the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (Nov–Dec) 2026**.

[Tips Hindawi](https://www.tipshindawi.com/) is the internships department of [**Edrak for Ai**](https://edrak4ai.com/en), and the challenge encourages participants to build real-world projects, apply practical skills, and showcase their work through GitHub.

For more information about the challenge, training programs, and upcoming batches, visit the official [Tips Hindawi](https://www.tipshindawi.com/) website.

---

# 📄 License

This project is shared for educational and portfolio purposes.
