output "postgres_service_name" {
  value = kubernetes_service_v1.postgres.metadata[0].name
}

output "postgres_pvc_name" {
  value = kubernetes_persistent_volume_claim_v1.postgres.metadata[0].name
}