output "resource_group_name" {
  value = azurerm_resource_group.main.name
}

output "container_app_url" {
  value     = module.container_app.fqdn
  sensitive = false
}

output "openai_endpoint" {
  value     = module.openai_service.endpoint
  sensitive = true
}
