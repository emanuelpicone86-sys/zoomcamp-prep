output "web_url" {
  description = "URL local del servicio levantado por Terraform"
  value       = "http://localhost:${var.external_port}"
}