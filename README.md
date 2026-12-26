# local-ai-stack-m1

**Battle-tested, local-first AI & self-hosted personal stack for an Apple Silicon MacBook Air M1 (8 GB unified RAM, macOS 26.1) daily driver.**

Zero Docker Desktop. Zero Colima VM. **< 150 MB 24/7 idle RAM**. Every heavy local AI model stays strictly **<= 3.5 GiB**, enforces a single-model RAM lock, and auto-unloads to **0.0–0.1 MB GPU RAM** when idle.

---

## Architecture Diagrams

- Interactive Excalidraw files (open in [excalidraw.com](https://excalidraw.com), VS Code Excalidraw, or Obsidian):
  - [`diagrams/architecture.excalidraw`](diagrams/architecture.excalidraw) — Full end-to-end system architecture
  - [`diagrams/memory-budget.excalidraw`](diagrams/memory-budget.excalidraw) — 8 GB Unified RAM swap-cliff & zero-swap budget

```mermaid
flowchart TD
    subgraph Entry["1. Entrypoints (Phone + Terminal)"]
        WA["WhatsApp Neon\nwacli-sync -> :18791"]
        HERMES["Hermes Agent v1.1.1\nCLI + Web UI :9120 + Telegram"]
        T3["T3 Code (Active Coding Agent)\nAntigravity / Codex / Claude"]
        CLI["Terminal CLIs\n~/local-ai-stack/bin/*"]
    end

    subgraph Routing["2. Hybrid Routing & 8 GB Guardrails"]
        CLOUD["Cloud Tier (0 MB local)\nOpenRouter / Antigravity\n64K+ context & multi-step coding"]
        LOCK["Single-Model RAM Lock\n.local_ai.lock (<=3.5 GiB)\nAuto idle-unload -> 0 MB GPU"]
        SYS["System Care\nbatt 80% SMC • caffeinate\nTailscale VPN • 127.0.0.1 only"]
    end

    subgraph MLX["3. Local Apple Silicon MLX & Metal Engines"]
        R7B["Command R7B Arabic\n:18795/v1 • 15.1 tok/s • 0.44s load\n3.04 GiB active / 0 MB idle"]
        STT["Cohere STT 2.0 Nano\n:18793 • 58-68x RT • 0.09% AR WER\n441 MB active / 0.1 MB idle"]
        VIS["Vision & Embeddings\nApple Vision + Qwen3-VL-2B\nQwen3-Embed-0.6B"]
        UTL["Qwen3-4B MLX (2.3 GB)\nKyutai Pocket-TTS (0.24 GB)"]
    end

    subgraph Tools["4. Arabic OCR, Knowledge & On-Demand Tools"]
        WARAQA["Waraqa + turath-h96\n64 MiB ONNX CPU\nEPUB / Markdown / PDF"]
        RAG["Arabic Book RAG\nbooks_index.db (FTS5)\n0 MB idle"]
        KAV["Kavita v0.9.2\n127.0.0.1:5000\nOn-demand toggle"]
        ARC["ArchiveBox CLI (no Chrome)\nScreenpipe (opt-in, <=2GB)"]
    end

    WA --> CLOUD
    WA --> LOCK
    HERMES --> CLOUD
    HERMES --> LOCK
    CLI --> LOCK
    LOCK --> R7B & STT & VIS & UTL
    WARAQA -->|"auto-index"| RAG
    WARAQA -.->|"EPUB/PDF"| KAV
    HERMES --> WARAQA & RAG & ARC
```

---

## Every Local AI Tool — How to Use It

### 1. Flagship Local Arabic LLM — `Command R7B Arabic` (`r7b-fast`)
Engine repo: [`standard-librarian/command-r7b-arabic-mlx-fast`](https://github.com/standard-librarian/command-r7b-arabic-mlx-fast)  
Specs: **15.13 tok/s**, **0.44 s cold load**, **3.04 GiB active / 0.0 MB idle**, 100% lossless AR+EN+Code active vocab (`162,862` tokens).

```bash
# Quick one-shot chat via local-ai
python3 ~/.t3/projects/me/agent/local_models.py chat --model r7b "اشرحلي الـ KV cache بالمصري في 3 نقط"

# Or run the OpenAI-compatible HTTP server (auto-unloads to 0 MB GPU after 180s idle)
~/local-ai-stack/bin/r7b-ctl start
~/local-ai-stack/bin/r7b-ctl status
~/local-ai-stack/bin/r7b-ctl unload   # immediate GPU release
~/local-ai-stack/bin/r7b-ctl stop

# Query the OpenAI endpoint directly
curl http://127.0.0.1:18795/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"قولي نصيحة سريعة عن النوم بالمصري"}],"max_tokens":128}'
```

### 2. Local Multilingual Utility & Blind A/B Testing — `Qwen3-4B`, `Pocket-TTS`, `Qwen3-Embed`
```bash
# List all managed local models & download status
python3 ~/.t3/projects/me/agent/local_models.py models

# Chat with Qwen3-4B MLX (2.3 GB, 0 MB after exit)
python3 ~/.t3/projects/me/agent/local_models.py chat --model qwen "Summarize TCP vs UDP in 3 bullets"

# Blind A/B test (Command R7B Arabic vs Qwen3-4B) + vote
python3 ~/.t3/projects/me/agent/local_models.py ab "ترجم للجملة دي لمصري طبيعي: Memory bandwidth is the bottleneck."
python3 ~/.t3/projects/me/agent/local_models.py vote a

# Offline neural English TTS (Kyutai Pocket-TTS, 8 voices)
python3 ~/.t3/projects/me/agent/local_models.py tts "Hello Medhat, local stack is healthy." --voice alba --out /tmp/hi.wav

# Cross-lingual semantic search over personal memory/
python3 ~/.t3/projects/me/agent/local_models.py search "weight forecast" --top-k 5
```

### 3. Ultra-Fast Local Arabic/English Voice Transcription — `transcribe-ar`
Engine repo: [`standard-librarian/cohere-transcribe-mlx-fast`](https://github.com/standard-librarian/cohere-transcribe-mlx-fast)  
Live LaunchAgent: `com.medhat.cohere-stt` (`127.0.0.1:18793`, **58x–68x real-time**, **0.09% AR WER**, **441 MB active / 0.1 MB idle**).

```bash
# Clean text output (handles .ogg, .oga, .m4a, .mp3, .wav automatically)
~/local-ai-stack/bin/transcribe-ar /path/to/voice_note.ogg

# Full JSON with timing/RTF metadata
~/local-ai-stack/bin/transcribe-ar /path/to/voice_note.ogg --json
```

### 4. Local Vision (Native Apple Vision + On-Demand `Qwen3-VL-2B`) — `vision-local`
```bash
# Instant native Apple Vision OCR + layout + objects (<50 ms, ~0 MB RAM)
~/local-ai-stack/bin/vision-local /path/to/screenshot.png

# Deep visual reasoning with Qwen3-VL-2B-Instruct-4bit (~1.5 GB on-demand)
~/local-ai-stack/bin/vision-local /path/to/photo.jpg --vlm --prompt "اقرأ البيانات في الصورة"
```

### 5. Offline Classical & Modern Arabic Book OCR + Local Book RAG — `ocr-arabic-book` & `search-books`
Powered by [`ieasybooks/waraqa`](https://github.com/ieasybooks/waraqa) + [`manny8777/waraqa-turath-h96`](https://huggingface.co/manny8777/waraqa-turath-h96) (64 MiB FP16 ONNX, CPU-only, zero PyTorch, preserves *tashkeel* & *turath* glyphs).

```bash
# Convert a scanned Arabic PDF -> EPUB 3 + Markdown + Searchable PDF + auto-index into books_index.db
~/local-ai-stack/bin/ocr-arabic-book /path/to/book.pdf

# OCR a single scanned Arabic page or line image
~/local-ai-stack/bin/ocr-arabic-book /path/to/page.png

# Instant 0-MB-idle Arabic (diacritic-normalized) search across all converted books
~/local-ai-stack/bin/search-books "طلب العلم" --top-k 5
```

### 6. On-Demand Arabic/EPUB Reading Server — `kavita-ctl`
Native macOS ARM64 Kavita v0.9.2 bound strictly to `127.0.0.1:5000` (0 MB RAM when stopped; ~340 MB while reading).

```bash
~/local-ai-stack/bin/kavita-ctl start   # open http://127.0.0.1:5000 -> point library to ~/local-ai-stack/library/converted
~/local-ai-stack/bin/kavita-ctl status
~/local-ai-stack/bin/kavita-ctl stop
```

### 7. Lightweight Web Archiving & Opt-In Screen Memory — `archive-url` & `screenpipe-ctl`
```bash
# Archive any URL locally into ~/local-ai-stack/archivebox/ (CLI-only, no headless Chrome spike)
~/local-ai-stack/bin/archive-url "https://example.com"

# Opt-in Screenpipe capture session (audio disabled, 0.5 fps, 2 GB / 3-day cap — NOT running 24/7)
~/local-ai-stack/bin/screenpipe-ctl start
~/local-ai-stack/bin/screenpipe-ctl status
~/local-ai-stack/bin/screenpipe-ctl prune
~/local-ai-stack/bin/screenpipe-ctl stop
```

### 8. Autonomous Personal Agent — `Hermes Agent v1.1.1`
Configured with **hybrid routing** (OpenRouter cloud for 64K+ multi-step tool calling, plus local skills for `arabic-book-ocr`, `book-rag`, `voice-transcribe`, and `archive-url`, and local `r7b-fast` on `http://127.0.0.1:18795/v1`).

```bash
hermes                    # interactive terminal agent
hermes gateway setup      # one-time Telegram BotFather token + allowed user ID setup
hermes gateway install    # install persistent 24/7 Telegram daemon
hermes gateway status
# Local Web UI (once enabled/started): http://127.0.0.1:9120
```

### 9. Battery Protection & Server Mode — `batt` & `server-mode.sh`
```bash
# One-time root setup to enable 80% SMC charge cap on macOS 26.1 (Tahoe)
sudo brew services start batt
batt limit 80
batt status

# Keep MacBook awake while plugged in
~/local-ai-stack/bin/server-mode.sh on
~/local-ai-stack/bin/server-mode.sh off
```

---

## Local Services & Ports Map

| Service | Address / Port | Mode | Idle RAM | Control |
|---|---|---|---|---|
| `cohere-stt` (`com.medhat.cohere-stt`) | `127.0.0.1:18793` | 24/7 LaunchAgent | **~5 MB RSS / 0.1 MB GPU** | `launchctl` |
| `wa-webhook-relay` + `wacli-sync` | `127.0.0.1:18791` | 24/7 LaunchAgent | **~32 MB RSS** | `launchctl` |
| `tailscaled` (userspace) | local sock | 24/7 LaunchAgent | **~8 MB RSS** | `launchctl` |
| `r7b-fast` (`Command R7B Arabic`) | `127.0.0.1:18795` | On-demand (`180s` unload) | **0.0 MB GPU** | `r7b-ctl start\|stop` |
| `Kavita v0.9.2` | `127.0.0.1:5000` | On-demand | **0 MB (stopped)** | `kavita-ctl start\|stop` |
| `Hermes Web UI` | `127.0.0.1:9120` | On-demand / Gateway | **~150 MB (when running)** | `hermes` |
| `Screenpipe` | `127.0.0.1:3030` | Strictly opt-in | **0 MB (stopped)** | `screenpipe-ctl start\|stop` |

---

## Why 8 GB M1 Needs This Architecture (Empirical Proof)

- **Physical RAM ceiling on 8 GB M1 daily driver:** macOS 26.1 + browser/IDE leave **~3.5–3.8 GiB** of non-swapping RAM.
- Running a `4.5–5.0 GB` model (`gemma4:e4b`, stock `Q4_K_S` `-ngl 99`, or stock `mlx-lm q4_g64`) causes either **`kIOGPUCommandBufferCallbackErrorOutOfMemory`** or **9M+ swapouts (~0.2 tok/s)**.
- By packing `Command R7B Arabic` to **3.04 GiB** (`command-r7b-arabic-mlx-fast`: 2-matmul parallel-block fusion, 4 custom Metal kernels, active AR+EN+Code vocab slicing) and keeping every other service either **< 10 MB idle** or **strictly on-demand**, you get **15.1 tok/s local Arabic LLM + 65x RT local Arabic STT + offline Turath OCR** on a base 8 GB MacBook Air without ever slowing down macOS.
