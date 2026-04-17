import json
import re
import requests
from tools import search_web


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "phi3"


def llm(prompt):
    """Send a prompt to the local LLM and return the response text."""
    try:
        res = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "prompt": prompt, "stream": False}
        )
        data = res.json()
        return data.get("response", "")
    except Exception as e:
        print(f"[ERROR] LLM call failed: {e}")
        return ""


# ─── Post-processing ─────────────────────────────────────

def clean_trend_line(line):
    """Force a single trend line to be max 12 words, no fluff."""
    line = line.strip()
    line = re.sub(r'^[-•*]\s*', '', line)           # strip bullet
    line = line.replace('"', '').replace("'", "")    # strip quotes
    line = re.sub(r'\s+', ' ', line)                 # collapse whitespace

    # Remove preamble phrases
    for phrase in [
        "this study suggests", "inspired by", "the paper shows",
        "research indicates", "according to", "as seen in",
        "the trend is", "there is a", "it appears that",
    ]:
        line = re.sub(rf'^{phrase}\s*', '', line, flags=re.IGNORECASE)

    # Truncate to 12 words
    words = line.split()
    if len(words) > 12:
        line = " ".join(words[:12])

    # Capitalize first letter
    if line:
        line = line[0].upper() + line[1:]

    return f"- {line}" if line else ""


def clean_trends(raw):
    """Parse and clean all trend lines from raw LLM output."""
    lines = raw.strip().split("\n")
    cleaned = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        result = clean_trend_line(line)
        if result and len(result) > 4:  # skip empty bullets
            cleaned.append(result)
    return "\n".join(cleaned[:3]) if cleaned else "No trends extracted."


def clean_evaluation(score, verdict, reason):
    """Build a strictly formatted 3-line evaluation string."""
    # Truncate reason to first sentence, max 15 words
    reason = reason.split(".")[0].strip()
    words = reason.split()
    if len(words) > 15:
        reason = " ".join(words[:15])
    reason = reason.replace('"', '').replace("'", "")
    if not reason.endswith("."):
        reason += "."
    return f"Score: {score}/10\nVerdict: {verdict}\nReason: {reason}"


# ─── Core functions ───────────────────────────────────────

def extract_trends(results, goal, memory_context=""):
    """Extract 3 concise, insight-level trends from search results."""
    text = "\n".join(results)

    raw = llm(f"""From these results, extract 3 research trends for: "{goal}".

Rules:
- Each trend: MAX 12 words
- No paper names, no study descriptions
- No phrases like "this study suggests" or "inspired by"
- Insight-level only: what direction is the field moving
- Must be grounded in the titles below
{memory_context}
Results:
{text}

Return ONLY 3 lines starting with dashes. Nothing else.""")

    return clean_trends(raw)


def evaluate_trends(trends, goal):
    """Score trends 1-10. Returns exactly 3 lines."""

    # Step 1: Get score (just a number)
    score_raw = llm(f"""Rate 1-10 how specific and insightful these trends are for: "{goal}".

{trends}

Reply with ONLY a number. Nothing else.""")

    nums = re.findall(r'\b(\d+)\b', score_raw)
    score = None
    for n in nums:
        val = int(n)
        if 1 <= val <= 10:
            score = val
            break
    if score is None:
        score = 5

    verdict = "GOOD" if score >= 7 else "BAD"

    # Step 2: Get reason (one sentence)
    reason_raw = llm(f"""One blunt sentence (max 12 words): why do these trends score {score}/10 for "{goal}"?

{trends}

Reply with ONLY one sentence. Nothing else.""")

    reason = reason_raw.strip().split("\n")[0].strip() if reason_raw.strip() else "No reason provided."

    return clean_evaluation(score, verdict, reason)


# ─── Executor ─────────────────────────────────────────────

def execute(step, goal):
    """Execute the research pipeline: search → extract → evaluate."""

    if goal:
        print("\n[AGENT] Searching academic databases...")

        strong_query = f"recent {goal} arxiv papers"

        # Memory context for LLM only
        memory = load_memory()
        memory_context = ""
        for m in memory[-2:]:
            memory_context += f"\nAvoid repeating these past trends:\n{m['trends']}\n"

        results = search_web(strong_query)

        if not results:
            print("[AGENT] No results, trying alternate query...")
            results = search_web(f"{goal} research papers 2024")

        print(f"[AGENT] Found {len(results)} papers")
        for r in results:
            print(f"  → {r}")

        # Filter to academic sources (second pass)
        filtered = [r for r in results if "arxiv.org" in r.lower() or "ieee.org" in r.lower()]
        if not filtered:
            filtered = results if results else ["No results found"]

        print("\n[AGENT] Extracting trends...")
        trends = extract_trends(filtered, goal, memory_context)

        print("[AGENT] Evaluating quality...")
        evaluation = evaluate_trends(trends, goal)

        # Parse score for retry logic
        score_match = re.search(r'Score:\s*(\d+)/10', evaluation)
        score_num = int(score_match.group(1)) if score_match else 10

        print(f"[AGENT] Score: {score_num}/10")

        if score_num <= 6:
            print("[AGENT] Low quality — retrying...")
            new_results = search_web(f"latest breakthroughs {goal} arxiv papers")
            new_filtered = [r for r in new_results if "arxiv.org" in r.lower() or "ieee.org" in r.lower()]
            if new_filtered:
                filtered = new_filtered
                trends = extract_trends(filtered, goal, memory_context)
                evaluation = evaluate_trends(trends, goal)

        result = {"links": filtered, "trends": trends, "evaluation": evaluation}
        save_memory(result)
        return result

    # Fallback
    raw = llm(f"Execute this step: {step}")
    return {
        "links": [],
        "trends": raw if raw else "Error",
        "evaluation": "No goal provided, skipped evaluation."
    }


# ─── Memory ──────────────────────────────────────────────

def load_memory():
    try:
        with open("memory.json", "r") as f:
            return json.load(f)
    except Exception:
        return []


def save_memory(entry):
    data = load_memory()
    data.append(entry)
    with open("memory.json", "w") as f:
        json.dump(data, f, indent=2)
