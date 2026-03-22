variable "resource_group_name" { type = string }
variable "location" { type = string }
variable "project_name" { type = string }
variable "environment" { type = string }
variable "container_image" { type = string }
variable "min_replicas" { type = number }
variable "max_replicas" { type = number }
variable "subnet_id" { type = string }
variable "openai_endpoint" { type = string }
variable "openai_key" {
  type      = string
  sensitive = true
}
variable "openai_deployment" { type = string }

resource "azurerm_log_analytics_workspace" "main" {
  name                = "log-${var.project_name}-${var.environment}"
  resource_group_name = var.resource_group_name
  location            = var.location
  sku                 = "PerGB2018"
  retention_in_days   = 30
}

resource "azurerm_container_app_environment" "main" {
  name                       = "cae-${var.project_name}-${var.environment}"
  resource_group_name        = var.resource_group_name
  location                   = var.location
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id
  infrastructure_subnet_id   = var.subnet_id
}

resource "azurerm_container_app" "agent" {
  name                         = "ca-${var.project_name}-${var.environment}"
  resource_group_name          = var.resource_group_name
  container_app_environment_id = azurerm_container_app_environment.main.id
  revision_mode                = "Single"

  template {
    min_replicas = var.min_replicas
    max_replicas = var.max_replicas

    container {
      name   = "reconciliation-agent"
      image  = var.container_image
      cpu    = 1.0
      memory = "2Gi"

      env {
        name  = "AZURE_OPENAI_ENDPOINT"
        value = var.openai_endpoint
      }
      env {
        name        = "AZURE_OPENAI_API_KEY"
        secret_name = "openai-key"
      }
      env {
        name  = "AZURE_OPENAI_DEPLOYMENT"
        value = var.openai_deployment
      }
      env {
        name  = "APP_ENV"
        value = var.environment
      }
      env {
        name  = "LOG_LEVEL"
        value = var.environment == "production" ? "WARNING" : "INFO"
      }

      liveness_probe {
        transport = "HTTP"
        path      = "/api/v1/health"
        port      = 8000
      }

      readiness_probe {
        transport = "HTTP"
        path      = "/api/v1/health"
        port      = 8000
      }
    }
  }

  secret {
    name  = "openai-key"
    value = var.openai_key
  }

  ingress {
    external_enabled = true
    target_port      = 8000
    transport        = "http"

    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }
}

output "fqdn" {
  value = azurerm_container_app.agent.ingress[0].fqdn
}
