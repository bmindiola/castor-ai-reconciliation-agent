terraform {
  required_version = ">= 1.5.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.80"
    }
  }

  backend "azurerm" {
    resource_group_name  = "castor-tfstate-rg"
    storage_account_name = "castortfstate"
    container_name       = "tfstate"
    key                  = "reconciliation-agent.tfstate"
  }
}

provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "main" {
  name     = "rg-${var.project_name}-${var.environment}"
  location = var.location

  tags = {
    environment = var.environment
    project     = var.project_name
    managed_by  = "terraform"
  }
}

module "networking" {
  source              = "./modules/networking"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  project_name        = var.project_name
  environment         = var.environment
}

module "openai_service" {
  source              = "./modules/openai_service"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  project_name        = var.project_name
  environment         = var.environment
  model_name          = var.openai_model
  subnet_id           = module.networking.private_endpoint_subnet_id
}

module "container_app" {
  source                   = "./modules/container_app"
  resource_group_name      = azurerm_resource_group.main.name
  location                 = azurerm_resource_group.main.location
  project_name             = var.project_name
  environment              = var.environment
  container_image          = var.container_image
  min_replicas             = var.min_replicas
  max_replicas             = var.max_replicas
  subnet_id                = module.networking.container_app_subnet_id
  openai_endpoint          = module.openai_service.endpoint
  openai_key               = module.openai_service.primary_key
  openai_deployment        = var.openai_model
}
