# Video Sharing Platform

## CI/CD

GitHub Actions runs backend tests, frontend linting and build, and builds both
Docker images for pull requests and pushes to `main`. On pushes to `main`, it
publishes the images and rolls out the Kubernetes deployments when the required
GitHub repository secrets are configured.

Configure these repository secrets to enable image publishing:

- `ACR_USERNAME` and `ACR_PASSWORD`: Azure Container Registry credentials.

To also enable Kubernetes deployment, add `KUBE_CONFIG` as a base64-encoded
kubeconfig for the target cluster.

The workflow uses the existing registry address
`videoplatformacr123.azurecr.io` by default. Set the repository variable
`ACR_LOGIN_SERVER` to override it. The Kubernetes cluster must already have
the `acr-secret` image pull secret referenced by the deployment manifests.

On Windows PowerShell, create the kubeconfig secret value with:

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$HOME\.kube\config"))
```
