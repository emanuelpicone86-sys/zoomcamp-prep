terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0.1"
    }
  }
}

provider "docker" {}

resource "docker_network" "lab_net" {
  name = var.network_name
}

resource "docker_image" "nginx" {
  name         = "nginx:alpine"
  keep_locally = false
}

resource "docker_container" "web" {
  image = docker_image.nginx.image_id
  name  = var.container_name
  networks_advanced {
    name = docker_network.lab_net.name
  }
  ports {
    internal = 80
    external = var.external_port
  }
}