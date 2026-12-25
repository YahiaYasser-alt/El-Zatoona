# 5-Slide Pitch Outline — El Zatoona Coach (TA Oral-Defense Simulator)

**Slide 1 — The Problem**
- Every engineering student reads huge codebases and reports before lab discussions — then freezes when a TA asks *"why did you pick `0x13`?"* or *"what happens if this wire disconnects?"*
- Generic chatbots are too polite, don't know your actual files, and give vague answers 8/10.

**Slide 2 — Our Solution (El Zatoona Coach)**
- Upload your project code or slides (built-in demo: **CSE411s Home Appliances Control on TM4C123GH6PM**).
- Acts like a real TA (*Chill / Strict / Final Boss*): grills you on your actual code, grades strictly out of 10, tells you what you missed, and gives a ready-to-say answer.
- Remembers weak spots and prints a personalized post-session **"El Zatoona"** cheat sheet.

**Slide 3 — Under the Hood (All Taught Internship Concepts)**
- **Hybrid RAG:** Meaning search (MiniLM) + exact keyword search (BM25) so register names like `RCGCGPIO` and `0x13` are cited accurately with line numbers.
- **4-bit Quantization (`BitsAndBytesConfig`):** Shrinks `Qwen2.5-7B-Instruct` to fit on a free Kaggle T4 GPU.
- **QLoRA Fine-Tuning (Unsloth):** 96 custom TA grading examples teach strictness and exact JSON format.
- **Session Memory + Strict Pydantic Schema:** Tracks `weak_topics` across turns; returns guaranteed structured feedback.
- **FastAPI + `ngrok` on Kaggle → Streamlit UI locally** (same pattern as Lab 4).

**Slide 4 — Normal AI vs. Our Trained TA AI (Real Kaggle T4 Results)**
- Tested on 8 **unseen** held-out questions (`data/ta_eval.jsonl`) from `day2_train_ta_unsloth.ipynb`:
  - Valid JSON %: Base **100.0%** vs. Trained **100.0%**
  - Exact Schema %: Base **100.0%** vs. Trained **100.0%**
  - Average Score Error: Base **3.62 pts** vs. Trained **1.12 pts** (**69.1% lower error — >3× more accurate!**)
- Show one live example using the **"Compare models"** toggle in El Zatoona.

**Slide 5 — Live Demo & What's Next**
- Live demo flow (60 seconds): Load Embedded demo → Ask TA question → Give a weak answer → Toggle side-by-side → Show El Zatoona cheat sheet.
- Future work: Voice input/output for real spoken practice, multi-language (Arabic/Egyptian dialect) TA mode, always-on cloud GPU deployment.
