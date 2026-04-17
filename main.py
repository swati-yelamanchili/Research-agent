import sys
import re
import time
from planner import plan
from executor import execute


def main():
    # ─── Input ────────────────────────────────────────────
    goal = sys.argv[1] if len(sys.argv) > 1 else input("🔍 Enter your research goal: ")
    start_time = time.time()

    print("\n═══════════════════════════════════════════════════════")
    print(f"  RESEARCH AGENT — Goal: {goal}")
    print("═══════════════════════════════════════════════════════")

    # ─── Plan ─────────────────────────────────────────────
    print("\n📋 GENERATING PLAN...")
    plan_text = plan(goal)

    # Extract clean steps
    steps = plan_text.split("\n")
    clean_steps = []
    for s in steps:
        s = s.strip()
        if not s:
            continue
        if re.match(r'^(\d+[\.\):]|step\s+\d+)', s, re.IGNORECASE):
            clean_steps.append(s)

    if not clean_steps:
        clean_steps = [s.strip() for s in steps if s.strip()]

    print("\n───────────────────────────────────────────────────────")
    print("  PLAN")
    print("───────────────────────────────────────────────────────")
    for s in clean_steps[:5]:  # Show max 5 steps
        print(f"  {s}")

    # Extract first step
    first_step = clean_steps[0] if clean_steps else goal
    first_step = re.sub(r'^(\d+[\.\):]|step\s+\d+[\.\):]?)\s*', '', first_step, flags=re.IGNORECASE).strip()

    # ─── Execute ──────────────────────────────────────────
    print("\n───────────────────────────────────────────────────────")
    print("  EXECUTING")
    print("───────────────────────────────────────────────────────")
    result = execute(first_step, goal)

    # ─── Output ───────────────────────────────────────────
    elapsed = round(time.time() - start_time, 1)

    print("\n═══════════════════════════════════════════════════════")
    print("  RESULTS")
    print("═══════════════════════════════════════════════════════")

    print(f"\n📎 SOURCES ({len(result['links'])} papers)")
    print("───────────────────────────────────────────────────────")
    for i, link in enumerate(result["links"], 1):
        print(f"  [{i}] {link}")

    print("\n🔬 TRENDS")
    print("───────────────────────────────────────────────────────")
    for line in result["trends"].split("\n"):
        line = line.strip()
        if line:
            print(f"  {line}")

    print("\n📊 EVALUATION")
    print("───────────────────────────────────────────────────────")
    for line in result["evaluation"].split("\n"):
        print(f"  {line}")

    print(f"\n⏱️  Completed in {elapsed}s")
    print("═══════════════════════════════════════════════════════\n")


if __name__ == "__main__":
    main()