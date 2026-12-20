output "namespace" {
  description = "Namespace created for the platform"
  value       = kubernetes_namespace.fintech.metadata[0].name
}
