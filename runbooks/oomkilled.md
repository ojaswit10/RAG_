# OOMKilled: container ran out of memory
Symptoms: pod restarts repeatedly, reason OOMKilled, exit code 137.
Cause: the container went over its memory limit. Either a leak, or the limit is too low.
Check: kubectl describe pod, then memory usage over time.
Fix: if memory keeps climbing, fix the leak. If it levels off above the limit, raise the limit.