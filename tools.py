# Fake cluster: same kind of text kubectl gives, no real Kubernetes needed
PODS = {
    "payment-api": {
        "status": "CrashLoopBackOff", "restarts": 14,
        "details": "Last State: Terminated, Reason: OOMKilled, Exit Code: 137\nLimits: memory 128Mi",
        "logs": "loading transactions into memory...",
    },
    "orders-api": {
        "status": "CrashLoopBackOff", "restarts": 6,
        "details": "Last State: Terminated, Reason: Error, Exit Code: 1",
        "logs": "KeyError: 'DATABASE_URL'",
    },
    "search-api": {
        "status": "ImagePullBackOff", "restarts": 0,
        "details": 'Events: Failed to pull image "search:v2.1": not found',
        "logs": "",
    },
    "report-job": {
        "status": "Pending", "restarts": 0,
        "details": "Requests: memory 64Gi\nEvents: 0/3 nodes are available: 3 Insufficient memory",
        "logs": "",
    },
    "web": {
        "status": "Running", "restarts": 0,
        "details": "Ready: 1/1\nEvents: none",
        "logs": "GET / 200",
    },
}


def describe_pod(name: str) -> str:
    """Like: kubectl describe pod <name>"""
    pod = PODS.get(name)
    if pod is None:
        return f"Error: pod '{name}' not found"
    return f"Status: {pod['status']}\nRestarts: {pod['restarts']}\n{pod['details']}"


def previous_logs(name: str) -> str:
    """Like: kubectl logs <name> --previous"""
    pod = PODS.get(name)
    if pod is None or pod["restarts"] == 0:
        return "Error: no previous container"
    return pod["logs"]