terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.20"
    }
  }
}

provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "docker-desktop"
}

module "postgres" {
  source = "./modules/postgres"
}

module "backend" {
  source          = "./modules/backend"
  docker_username = var.docker_username

  depends_on = [module.postgres]
}

module "frontend" {
  source      = "./modules/frontend"
  laptop_a_ip = var.laptop_a_ip
}

env {
  name  = "ENABLE_METRICS"
  value = "true"
}