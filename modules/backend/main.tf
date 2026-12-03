
resource "kubernetes_persistent_volume_claim" "sqlite-pvc" {
  metadata {
    name = "sqlite-pvc"
  }

  spec {
    access_modes = ["ReadWriteOnce"]

    resources {
      requests = {
        storage = "1Gi"
      }
    }
  }

  wait_until_bound = false
}

resource "kubernetes_deployment" "backend-deployment" {
  metadata {
    name = "backend-deployment"

    labels = {
      app = "backend"
    }
  }

  spec {
    replicas = 3

    selector {
      match_labels = {
        app = "backend"
      }
    }

    template {
      metadata {
        labels = {
          app = "backend"
        }
      }

      spec {
        security_context {
          run_as_user     = 1000
          run_as_non_root = true
          fs_group        = 1000
        }

        # Wait until PostgreSQL is ready before starting the backend
        init_container {
          name  = "wait-for-postgres"
          image = "postgres:15-alpine"

          command = [
            "sh",
            "-c",
            "until pg_isready -h postgres-service -p 5432 -U \"$POSTGRES_USER\" -d \"$POSTGRES_DB\"; do echo 'Waiting for PostgreSQL'; sleep 2; done"
          ]

          env {
            name = "POSTGRES_USER"

            value_from {
              secret_key_ref {
                name = "postgres-secret"
                key  = "POSTGRES_USER"
              }
            }
          }

          env {
            name = "POSTGRES_DB"

            value_from {
              secret_key_ref {
                name = "postgres-secret"
                key  = "POSTGRES_DB"
              }
            }
          }
        }

        container {
          name  = "backend"
          image = "hanaateboul/eventmanager-backend:postgres-v1"

          image_pull_policy = "Always"

          port {
            container_port = 8000
          }

          # PostgreSQL connection configuration
          env {
            name  = "POSTGRES_HOST"
            value = "postgres-service"
          }

          env {
            name = "POSTGRES_USER"

            value_from {
              secret_key_ref {
                name = "postgres-secret"
                key  = "POSTGRES_USER"
              }
            }
          }

          env {
            name = "POSTGRES_PASSWORD"

            value_from {
              secret_key_ref {
                name = "postgres-secret"
                key  = "POSTGRES_PASSWORD"
              }
            }
          }

          env {
            name = "POSTGRES_DB"

            value_from {
              secret_key_ref {
                name = "postgres-secret"
                key  = "POSTGRES_DB"
              }
            }
          }

          security_context {
            run_as_user                = 1000
            run_as_non_root            = true
            allow_privilege_escalation = false
          }

          resources {
            limits = {
              cpu    = "500m"
              memory = "512Mi"
            }

            requests = {
              cpu    = "100m"
              memory = "128Mi"
            }
          }

          liveness_probe {
            http_get {
              path = "/events/"
              port = 8000
            }

            initial_delay_seconds = 10
            period_seconds        = 10
          }

          readiness_probe {
            http_get {
              path = "/events/"
              port = 8000
            }

            initial_delay_seconds = 5
            period_seconds        = 5
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "backend-service" {
  metadata {
    name = "backend-service"
  }

  spec {
    type = "ClusterIP"

    selector = {
      app = "backend"
    }

    port {
      port        = 8000
      target_port = 8000
    }
  }
}
