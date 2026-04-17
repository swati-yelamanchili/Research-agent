# 🔬 Research Agent

An AI-powered research pipeline that autonomously searches academic databases, extracts emerging trends, and evaluates output quality — all running locally with [Ollama](https://ollama.com).

## Architecture

```
┌──────────┐     ┌──────────┐     ┌──────────────┐     ┌────────────┐
│  main.py │────▶│ planner  │────▶│   executor   │────▶│   tools    │
│  (CLI)   │     │ (3-step) │     │ (orchestrator)│     │  (search)  │
└──────────┘     └──────────┘     └──────┬───────┘     └────────────┘
                                         │
                                   ┌─────▼─────┐
                                   │  Ollama    │
                                   │  (phi3)    │
                                   └───────────┘
```

| Module | Purpose |
|--------|---------|
| `main.py` | CLI entry point, output formatting, step extraction |
| `planner.py` | Generates a concise 3-step research plan via LLM |
| `executor.py` | Orchestrates search → trend extraction → evaluation pipeline |
| `tools.py` | Web search with strict academic source filtering & deduplication |
| `memory.json` | Persistent memory across runs to avoid trend repetition |

## Key Features

- **Academic-only search** — filters to arXiv and IEEE Xplore, rejects index/archive/homepage links
- **Deduplication** — detects duplicate arxiv papers across abs/html/pdf URLs
- **Concise trend extraction** — programmatically enforces max 12 words per trend, strips fluff phrases
- **Strict evaluation** — two-step LLM scoring (number-only + reason-only) with regex validation and programmatic formatting
- **Memory system** — avoids repeating trends across runs by injecting past outputs as negative constraints
- **Retry logic** — automatically re-queries if evaluation score ≤ 6/10
- **Error handling** — graceful fallbacks for LLM and search failures

## Prerequisites

- **Python 3.8+**
- **[Ollama](https://ollama.com)** installed and running locally
- **phi3** model pulled:
  ```bash
  ollama pull phi3
  ```

## Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/research-agent.git
cd research-agent

# Create virtual environment
python -m venv agent
source agent/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Interactive mode
python main.py

# Or pass goal directly
python main.py "AI safety in autonomous systems"
```

### Example Output

```
═══════════════════════════════════════════════════════
  RESEARCH AGENT — Goal: Proof of concept validation in bug reports using AI
═══════════════════════════════════════════════════════

📋 GENERATING PLAN...

───────────────────────────────────────────────────────
  PLAN
───────────────────────────────────────────────────────
  1. Search for open-source projects with known bugs requiring proof of concept solutions.
  2. Analyze existing patches to understand current resolution attempts.
  3. Summarize a novel AI-integrated approach for validation improvement.

📎 SOURCES (2 papers)
───────────────────────────────────────────────────────
  [1] Evaluating Diverse Large Language Models for Automatic Bug ... - https://ieeexplore.ieee.org/...
  [2] Demystifying the Silence of Correctness Bugs in PyTorch - https://arxiv.org/...

🔬 TRENDS
───────────────────────────────────────────────────────
  - AI assessing model performance and accuracy gaps for bug detection
  - Evaluating language models effectiveness in automated codebase testing
  - Uncovering correctness bugs through PyTorch compiler output analysis

📊 EVALUATION
───────────────────────────────────────────────────────
  Score: 8/10
  Verdict: GOOD
  Reason: AI effectively validates model performance and uncovers deep bug issues.

⏱️  Completed in 86.9s
═══════════════════════════════════════════════════════
```

## Project Structure

```
research-agent/
├── main.py              # CLI + output formatting
├── planner.py           # LLM-based plan generation
├── executor.py          # Search → Extract → Evaluate pipeline
├── tools.py             # Academic paper search with filtering
├── memory.json          # Runtime memory (auto-generated, gitignored)
├── requirements.txt     # Python dependencies
├── .gitignore
└── README.md
```

## How It Works

1. **Plan** — The LLM generates a concise 3-step research plan based on your goal
2. **Search** — DuckDuckGo searches arXiv and IEEE Xplore for relevant papers, with strict filtering to reject non-paper pages
3. **Extract** — The LLM identifies 3 high-level trends from the paper titles, post-processed to max 12 words each
4. **Evaluate** — A two-step LLM call scores the trends (number-only prompt) and generates a one-sentence reason, formatted programmatically
5. **Remember** — Results are saved to `memory.json` so future runs avoid repeating the same trends

## License

MIT
