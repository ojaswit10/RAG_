# CrashLoopBackOff: container starts, then keeps crashing
Symptoms: pod restarts repeatedly with growing waits, often exit code 1.
Cause: the app fails after starting. Common reasons are a missing environment variable, bad config, or a database it cannot reach.
Check: kubectl logs <pod> --previous for the error, kubectl describe pod for the exit code, and whether there was a recent deploy.
Fix: add the missing config or secret, or fix the app error. If it began after a deploy, roll back first.