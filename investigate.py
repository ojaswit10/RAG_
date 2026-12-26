from agent import NO_RUNBOOK, diagnose
from tools import PODS, describe_pod, previous_logs


def investigate(pod):
    evidence = describe_pod(pod)
    if PODS[pod]["restarts"] > 0:              # it started and crashed, so old logs exist
        evidence += "\nLogs: " + previous_logs(pod)
    print(evidence)
    return diagnose(evidence)


for pod in PODS:
    print(f"\n===== {pod} =====")
    result = investigate(pod)
    print("->", f"{result.source}: {result.fix}" if result else NO_RUNBOOK)