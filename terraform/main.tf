# Terraform for the fintech payment platform.
#
# ZERO-BUDGET DEFAULT: this creates only a local kind-style namespace plan
# using the kubernetes provider pointed at your local kubeconfig. Nothing
# here creates paid cloud resources. The AWS module sketch in aws.tf.example
# shows how the same platform maps to EKS when a client budget exists.
#
# Validate without cloud:  terraform init && terraform validate
terraform {
  required_version = ">= 1.5"
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.0"
    }
  }
}

provider "kubernetes" {
  config_path = var.kubeconfig_path
}

resource "kubernetes_namespace" "fintech" {
  metadata {
    name = var.namespace
    labels = {
      "app.kubernetes.io/part-of" = "fintech-payment-platform"
      environment                 = var.environment
    }
  }
}

resource "kubernetes_resource_quota" "fintech" {
  metadata {
    name      = "fintech-quota"
    namespace = kubernetes_namespace.fintech.metadata[0].name
  }
  spec {
    hard = {
      "requests.cpu"    = "2"
      "requests.memory" = "2Gi"
      "limits.cpu"      = "4"
      "limits.memory"   = "4Gi"
      pods              = "20"
    }
  }
}
