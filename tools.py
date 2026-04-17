from ddgs import DDGS
import re

# Links containing these substrings are NOT actual papers
REJECT_PATTERNS = [
    "/list/", "/recent", "/archive", "/all-proceedings",
    "/publications", "/index", "/homepage", "/about",
    "/xpl/conhome", "/search",
]

REJECT_EXACT = [
    "https://arxiv.org",
    "https://arxiv.org/",
    "https://ieeexplore.ieee.org",
    "https://ieeexplore.ieee.org/",
    "https://www.ieee.org",
    "https://www.ieee.org/",
    "https://www.ieee.org/publications-research",
]


def search_web(query):
    """Search for academic papers. Returns only actual paper links."""
    results = []
    seen_ids = set()

    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query + " site:arxiv.org OR site:ieee.org", max_results=10):
                link = r["href"].rstrip("/")

                # Only academic domains
                if not ("arxiv.org" in link or "ieee.org" in link):
                    continue

                # Reject navigational / index pages
                if link in REJECT_EXACT:
                    continue
                if any(p in link for p in REJECT_PATTERNS):
                    continue

                # Deduplicate arxiv (abs vs html vs pdf)
                arxiv_match = re.search(r'arxiv\.org/(?:abs|html|pdf)/(\d+\.\d+)', link)
                if arxiv_match:
                    paper_id = arxiv_match.group(1)
                    if paper_id in seen_ids:
                        continue
                    seen_ids.add(paper_id)

                results.append(r["title"] + " - " + link)

    except Exception as e:
        print(f"[ERROR] Search failed: {e}")

    return results