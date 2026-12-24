terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.0"
    }
  }
}

provider "docker" {}

variable "image" {
  type        = string
  description = "Image name without the tag, e.g. ghcr.io/you/statuspage"
}

variable "image_tag" {
  type        = string
  description = "Git commit SHA to deploy"
}

variable "targets" {
  type        = list(string)
  description = "URLs to check"
}

resource "docker_network" "monitoring" {
  name = "monitoring"
}

resource "docker_image" "app" {
  name         = "${var.image}:${var.image_tag}"
  keep_locally = true
}

resource "docker_container" "app" {
  name    = "statuspage"
  image   = docker_image.app.image_id
  restart = "unless-stopped"
  env     = ["TARGETS=${join(",", var.targets)}"]

  ports {
    internal = 8080
    external = 8080
  }

  networks_advanced {
    name = docker_network.monitoring.name
  }
}

output "url" {
  value = "http://localhost:8080"
}
