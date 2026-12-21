variable "project_id" {
  description = "ID del proyecto en GCP"
  type        = string
}

variable "region" {
  default = "us-central1"
}

variable "zone" {
  default = "us-central1-a"
}

variable "ssh_user" {
  description = "Usuario SSH en la VM"
  default     = "emanuel"
}

variable "ssh_pub_key_path" {
  description = "Ruta local a tu clave publica SSH"
  default     = "~/.ssh/id_ed25519.pub"
}