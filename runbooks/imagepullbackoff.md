# ImagePullBackOff: container image cannot be downloaded
Symptoms: pod never starts, zero restarts, no logs. Events say "Failed to pull image".
Cause: wrong image name or tag, or missing credentials for a private registry.
Check: kubectl describe pod and read Events. "not found" means a wrong name or tag. "unauthorized" means credentials.
Fix: correct the image name or tag, push the missing image, or add an imagePullSecret.