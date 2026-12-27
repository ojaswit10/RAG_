from agent import diagnose, retrieve
from tools import describe_pod

# (problem, the runbook a human says is right)   None = agent should refuse
CASES = [
    ("my container keeps getting killed for using too much RAM", "oomkilled"),
    ("app dies right after starting, DATABASE_URL is missing", "crashloopbackoff"),
    ("kubernetes can't download my image", "imagepullbackoff"),
    ("pod is stuck and no node will take it", "pending"),
    (describe_pod("payment-api"), "oomkilled"),        # tricky: two runbooks could fit
    ("my pod can't resolve DNS names", None),          # real problem, no runbook
    ("my node ran out of disk space", None),           # real problem, no runbook
    ("how do I make pizza", None),                     # nonsense
]

found = 0          # was the right runbook retrieved?
correct = 0        # was the final answer right?
answerable = 0     # cases that do have a right runbook

for problem, expected in CASES:
    print("\n" + problem.splitlines()[0])

    if expected is not None:
        answerable += 1
        if expected in retrieve(problem):              # test the search alone , retrieve finds closest runbook
            found += 1
    #diagnose needs a runbook as well
    result = diagnose(problem)                        # test the whole agent , gets it from the llm call and we match if
    actual = result.source if result else None

    if actual == expected:
        correct += 1
        print("  PASS", actual)
    else:
        print(f"  FAIL expected {expected}, got {actual}")

print(f"\nRetrieval: {found}/{answerable}")
print(f"Final answer: {correct}/{len(CASES)}")