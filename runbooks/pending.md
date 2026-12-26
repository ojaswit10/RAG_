# Pending: pod cannot be scheduled on any node
Symptoms: pod stays Pending and never starts. Events say "0/3 nodes are available".
Cause: no node has enough free CPU or memory for the pod's request, or its storage is not available.
Check: kubectl describe pod and read Events, then compare the pod's requests with the capacity of the nodes.
Fix: lower the request if it is too high, free up space, or add a node.