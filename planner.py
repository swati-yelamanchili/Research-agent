import requests


def plan(goal):
    """Generate a concise 3-step research plan for a given goal."""
    prompt = f"""You are an AI research agent. Generate a plan for this goal.

RULES:
- Return EXACTLY 3 numbered steps
- Each step must be ONE short sentence (max 15 words)
- Steps should be: search, analyze, summarize
- DO NOT mention websites, URLs, or browsing instructions
- DO NOT add explanations or extra text

EXAMPLE:
Goal: Find AI trends
1. Search for recent AI research papers on emerging topics.
2. Identify common themes and directions across papers.
3. Summarize the top 3 non-obvious trends found.

Goal: {goal}
"""

    try:
        res = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "phi3",
                "prompt": prompt,
                "stream": False
            }
        )

        data = res.json()
        return data.get("response", "")

    except Exception as e:
        return f"1. Search for papers related to {goal}.\n2. Analyze results for key themes.\n3. Summarize top 3 findings."