variable "network_name" {
  description = "Nombre de la red Docker aislada"
  type        = string
  default     = "tf-lab-net"
}

variable "container_name" {
  description = "Nombre del contenedor Nginx"
  type        = string
  default     = "tf-nginx-lab"
}

variable "external_port" {
  description = "Puerto expuesto en localhost"
  type        = number
  default     = 8081
}