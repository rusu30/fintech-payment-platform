variable "kubeconfig_path" {
  description = "Path to kubeconfig for the local kind/minikube cluster"
  type        = string
  default     = "~/.kube/config"
}

variable "namespace" {
  description = "Kubernetes namespace for the platform"
  type        = string
  default     = "fintech"
}

variable "environment" {
  description = "Environment label (dev/staging/prod)"
  type        = string
  default     = "dev"
}
