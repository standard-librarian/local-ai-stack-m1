#!/usr/bin/env python3
"""Generate clean, non-overlapping Excalidraw v2 diagrams for local-ai-stack-m1."""
from __future__ import annotations

import json
import random
from pathlib import Path

random.seed(42)


class ExcalidrawBuilder:
    def __init__(self) -> None:
        self.elements: list[dict] = []
        self._id = 1

    def _nid(self, prefix: str = "el") -> str:
        val = f"{prefix}_{self._id}"
        self._id += 1
        return val

    def _base(self, kind: str, x: float, y: float, w: float, h: float, **extra) -> dict:
        el = {
            "id": extra.pop("id", self._nid(kind)),
            "type": kind,
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "angle": 0,
            "strokeColor": extra.pop("strokeColor", "#1e1e1e"),
            "backgroundColor": extra.pop("backgroundColor", "transparent"),
            "fillStyle": extra.pop("fillStyle", "solid"),
            "strokeWidth": extra.pop("strokeWidth", 2),
            "strokeStyle": extra.pop("strokeStyle", "solid"),
            "roughness": extra.pop("roughness", 1),
            "opacity": extra.pop("opacity", 100),
            "groupIds": extra.pop("groupIds", []),
            "frameId": None,
            "roundness": extra.pop("roundness", {"type": 3}),
            "seed": random.randint(1, 2_000_000_000),
            "version": 1,
            "versionNonce": random.randint(1, 2_000_000_000),
            "isDeleted": False,
            "boundElements": extra.pop("boundElements", []),
            "updated": 1798276800000,
            "link": None,
            "locked": False,
        }
        el.update(extra)
        return el

    def text(self, x: float, y: float, txt: str, *, size: int = 16, color: str = "#1e1e1e", align: str = "left", bold: bool = False) -> str:
        lines = txt.split("\n")
        w = max(len(ln) for ln in lines) * size * 0.62 + 12
        h = len(lines) * size * 1.32
        el = self._base(
            "text",
            x,
            y,
            w,
            h,
            strokeColor=color,
            roundness=None,
            text=txt,
            fontSize=size,
            fontFamily=1 if not bold else 2,
            textAlign=align,
            verticalAlign="top",
            containerId=None,
            originalText=txt,
            lineHeight=1.25,
        )
        self.elements.append(el)
        return el["id"]

    def box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        subtitle: str = "",
        *,
        bg: str = "#e7f5ff",
        stroke: str = "#1971c2",
        dashed: bool = False,
        title_size: int = 17,
    ) -> dict:
        rid = self._nid("rect")
        rect = self._base(
            "rectangle",
            x,
            y,
            w,
            h,
            id=rid,
            backgroundColor=bg,
            strokeColor=stroke,
            strokeStyle="dashed" if dashed else "solid",
            strokeWidth=2,
        )
        self.elements.append(rect)
        self.text(x + 14, y + 12, title, size=title_size, color="#1e1e1e", bold=True)
        if subtitle:
            self.text(x + 14, y + 38, subtitle, size=13, color="#495057")
        return {"id": rid, "x": x, "y": y, "w": w, "h": h}

    def group_frame(self, x: float, y: float, w: float, h: float, label: str, *, stroke: str = "#868e96", bg: str = "#f8f9fa") -> None:
        rect = self._base(
            "rectangle",
            x,
            y,
            w,
            h,
            backgroundColor=bg,
            strokeColor=stroke,
            strokeStyle="dashed",
            strokeWidth=1.5,
            opacity=80,
        )
        self.elements.append(rect)
        self.text(x + 14, y + 8, label, size=14, color=stroke, bold=True)

    def arrow(self, x1: float, y1: float, x2: float, y2: float, *, color: str = "#343a40", label: str = "", dashed: bool = False) -> None:
        dx, dy = x2 - x1, y2 - y1
        el = self._base(
            "arrow",
            x1,
            y1,
            abs(dx) or 1,
            abs(dy) or 1,
            strokeColor=color,
            strokeStyle="dashed" if dashed else "solid",
            strokeWidth=2,
            points=[[0, 0], [dx, dy]],
            lastCommittedPoint=None,
            startBinding=None,
            endBinding=None,
            startArrowhead=None,
            endArrowhead="arrow",
        )
        self.elements.append(el)
        if label:
            mx = (x1 + x2) / 2 - len(label) * 3.2
            my = (y1 + y2) / 2 - 18
            self.text(mx, my, label, size=12, color=color)

    def save(self, path: Path) -> None:
        doc = {
            "type": "excalidraw",
            "version": 2,
            "source": "https://github.com/standard-librarian/local-ai-stack-m1",
            "elements": self.elements,
            "appState": {
                "gridSize": 20,
                "viewBackgroundColor": "#ffffff",
            },
            "files": {},
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")


def build_architecture(out_path: Path) -> None:
    b = ExcalidrawBuilder()
    b.text(40, 20, "Local-First AI & Personal Stack — Apple Silicon M1 (8 GB Unified RAM)", size=24, color="#1864ab", bold=True)
    b.text(40, 54, "Zero Docker / Zero Colima • Native ARM64 + MLX Metal • <400 MB 24/7 Idle • Mutual-Exclusion RAM Lock", size=14, color="#495057")

    # Layer 1: Clients / Entrypoints
    b.group_frame(40, 95, 1180, 130, "1. ENTRYPOINTS & PHONE-FIRST INTERFACES (Tailscale + Localhost 127.0.0.1)", stroke="#1971c2", bg="#f1f8ff")
    b.box(65, 130, 260, 78, "WhatsApp Neon Group", "wacli-sync -> :18791 relay\nFast-paths + /r7b /qwen /or", bg="#d3f9d8", stroke="#2b8a3e")
    b.box(355, 130, 260, 78, "Hermes Agent v1.1.1", "CLI + Web UI :9120 + Telegram\nHybrid Cloud + Local Skills", bg="#e5dbff", stroke="#6741d9")
    b.box(645, 130, 260, 78, "T3 Code (IDE / CLI)", "Antigravity / Codex / Claude\nActive coding orchestrator", bg="#fff3bf", stroke="#e67700")
    b.box(935, 130, 260, 78, "Terminal CLIs", "local-ai | r7b-fast | transcribe-ar\nocr-arabic-book | search-books", bg="#e7f5ff", stroke="#1971c2")

    # Layer 2: Hybrid Routing & Guardrails
    b.group_frame(40, 260, 1180, 135, "2. ROUTING, MEMORY LOCK & SYSTEM GUARDRAILS", stroke="#e67700", bg="#fff9db")
    b.box(65, 295, 355, 82, "Cloud Tier (Heavy Reasoning / 64K+ Tools)", "OpenRouter (0600 key) + Antigravity / Codex\n0 MB local RAM • Multi-step coding & agents", bg="#ffe8cc", stroke="#d9480f")
    b.box(450, 295, 360, 82, "Single-Model RAM Lock (.local_ai.lock)", "Strict <=3.5 GiB active cap (avoids 8GB swap cliff)\nAuto idle-unload to 0.0-0.1 MB Metal GPU RAM", bg="#fff0f6", stroke="#c2255c")
    b.box(840, 295, 355, 82, "macOS 26.1 System Care", "batt (80% SMC cap) • server-mode.sh (caffeinate)\nTailscale userspace VPN • 127.0.0.1 bind only", bg="#e3fafc", stroke="#0c8599")

    # Arrows Layer 1 -> Layer 2
    b.arrow(195, 208, 240, 295, label="heavy")
    b.arrow(485, 208, 320, 295, label="64K+ tools")
    b.arrow(485, 208, 610, 295, label="local skills")
    b.arrow(1065, 208, 670, 295, label="on-demand")

    # Layer 3: Local MLX & Metal AI Engines
    b.group_frame(40, 430, 1180, 165, "3. LOCAL APPLE SILICON MLX & METAL ENGINES (ON-DEMAND / 0 MB IDLE)", stroke="#2b8a3e", bg="#ebfbee")
    b.box(65, 468, 270, 108, "Command R7B Arabic", "command-r7b-arabic-mlx-fast\n:18795/v1 • 15.1 tok/s • 0.44s load\n3.04 GiB active / 0.0 MB idle", bg="#d3f9d8", stroke="#2b8a3e")
    b.box(355, 468, 270, 108, "Cohere STT 2.0 Nano", "cohere-transcribe-mlx-fast\n:18793 • 58-68x RT • 0.09% AR WER\n441 MB active / 0.1 MB idle", bg="#d3f9d8", stroke="#2b8a3e")
    b.box(645, 468, 265, 108, "Vision + Embeddings", "Apple Vision Swift (<50ms)\nQwen3-VL-2B (1.5 GB on-demand)\nQwen3-Embed-0.6B (0.35 GB)", bg="#d3f9d8", stroke="#2b8a3e")
    b.box(930, 468, 265, 108, "Qwen3-4B + Pocket-TTS", "Qwen3-4B-Instruct 4-bit (2.3 GB)\nKyutai Pocket-TTS MLX (0.24 GB)\nLocal A/B + offline voice", bg="#d3f9d8", stroke="#2b8a3e")

    b.arrow(630, 377, 200, 468)
    b.arrow(630, 377, 490, 468)
    b.arrow(630, 377, 775, 468)
    b.arrow(630, 377, 1060, 468)

    # Layer 4: Knowledge, OCR, Reading & Capture Tools
    b.group_frame(40, 630, 1180, 160, "4. PERSONAL KNOWLEDGE, ARABIC OCR & ON-DEMAND TOOLS (~/local-ai-stack/)", stroke="#5f3dc4", bg="#f3f0ff")
    b.box(65, 668, 270, 102, "Waraqa + turath-h96", "64 MiB FP16 ONNX (CPU, 0 PyTorch)\nClassical & modern Arabic OCR\n-> EPUB / Markdown / PDF", bg="#e5dbff", stroke="#5f3dc4")
    b.box(355, 668, 270, 102, "Arabic Book RAG DB", "books_index.db (SQLite FTS5)\nDiacritic-normalized Arabic search\n0 MB idle • cited by Hermes", bg="#e5dbff", stroke="#5f3dc4")
    b.box(645, 668, 265, 102, "Kavita v0.9.2 (On-Demand)", "Native ARM64 • 127.0.0.1:5000\nkavita-ctl start|stop\n0 MB RAM when stopped", bg="#e5dbff", stroke="#5f3dc4", dashed=True)
    b.box(930, 668, 265, 102, "ArchiveBox + Screenpipe", "archive-url (CLI, no Chrome)\nscreenpipe-ctl start|stop (opt-in)\n--disable-audio --fps 0.5, 2GB cap", bg="#e5dbff", stroke="#5f3dc4", dashed=True)

    b.arrow(335, 719, 355, 719, label="auto-index")
    b.arrow(200, 770, 775, 770, label="EPUB / PDF", dashed=True)

    b.save(out_path)


def build_memory_budget(out_path: Path) -> None:
    b = ExcalidrawBuilder()
    b.text(40, 20, "8 GB Apple M1 Unified RAM — Measured Swap-Cliff & Zero-Swap Strategy", size=24, color="#c2255c", bold=True)
    b.text(40, 54, "Empirical findings on macOS 26.1 (Apple M1, 5.33 GiB Metal recommendedMaxWorkingSetSize)", size=14, color="#495057")

    # Column 1: Naive / Broken 8GB Stack
    b.group_frame(40, 100, 520, 470, "BROKEN ON 8 GB M1 (OOM / SWAP THRASHING)", stroke="#c92a2a", bg="#fff5f5")
    b.box(65, 140, 470, 75, "macOS 26.1 + Daily Driver Apps (~3.8 - 4.3 GB)", "WindowServer + Browser + T3 Code / Editor", bg="#ffe3e3", stroke="#c92a2a")
    b.box(65, 230, 470, 82, "24/7 Bloat (~2.5 - 4.0 GB wasted!)", "Colima VM (2.0 GB) + Screenpipe 24/7 (1-3 GB)\n+ Kavita 24/7 (340 MB)", bg="#ffc9c9", stroke="#c92a2a")
    b.box(65, 328, 470, 90, "4.5 - 5.0 GB Local LLM (gemma4:e4b / Q4_K_S)", "Stock llama.cpp -ngl 99 -> Metal OOM CRASH\nStock mlx-lm q4_g64 -> 9,025,645 swapouts (~0.2 tok/s)", bg="#ffa8a8", stroke="#a61e4d")
    b.box(65, 440, 470, 105, "TOTAL: 10.8 - 13.3 GB > 8.0 GB RAM", "Result: Unusable laptop, SSD wear, 0.2 - 3.0 tok/s,\nfrozen UI whenever an AI task triggers.", bg="#c92a2a", stroke="#862e9c")
    # Fix text contrast by overlaying light note below or keeping light bg
    b.elements[-3]["backgroundColor"] = "#ffe3e3"

    # Column 2: Our Optimized 8GB Stack
    b.group_frame(600, 100, 560, 470, "OUR OPTIMIZED 8 GB M1 STACK (ZERO SWAP, 15.1 tok/s)", stroke="#2b8a3e", bg="#ebfbee")
    b.box(625, 140, 510, 75, "macOS 26.1 + Daily Driver Apps (~3.8 - 4.3 GB)", "Full responsive laptop all day", bg="#e7f5ff", stroke="#1971c2")
    b.box(625, 230, 510, 82, "24/7 Idle Daemons (< 150 MB TOTAL!)", "tailscaled (8 MB) + wacli-sync (7 MB) + wa-relay (25 MB)\ncohere-stt (0.1 MB GPU) + r7b-fast (0.0 MB GPU)", bg="#d3f9d8", stroke="#2b8a3e")
    b.box(625, 328, 510, 98, "ONE Active MLX Model via .local_ai.lock (<= 3.2 GiB)", "command-r7b-arabic-mlx-fast: 3.04 GiB (15.1 tok/s, 0.44s load)\nOR cohere-stt: 0.44 GiB (65x RT) OR Qwen3-VL-2B: 1.5 GiB\nAuto-unloads to 0.0 MB after 180s idle!", bg="#b2f2bb", stroke="#2b8a3e")
    b.box(625, 445, 510, 100, "TOTAL PEAK: ~7.1 - 7.5 GB < 8.0 GB PHYSICAL RAM", "Result: ZERO OOM • ZERO swap thrashing • 5x faster decode\n25.6x faster load • On-demand Kavita / ArchiveBox / Screenpipe", bg="#d3f9d8", stroke="#2b8a3e")

    b.arrow(560, 340, 600, 340, color="#2b8a3e", label="FIX")

    b.save(out_path)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    build_architecture(root / "architecture.excalidraw")
    build_memory_budget(root / "memory-budget.excalidraw")
    print("Generated architecture.excalidraw and memory-budget.excalidraw")
