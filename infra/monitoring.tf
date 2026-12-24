resource "docker_image" "prometheus" {
  name         = "prom/prometheus:v3.17.0"
  keep_locally = true
}

resource "docker_container" "prometheus" {
  name    = "prometheus"
  image   = docker_image.prometheus.image_id
  restart = "unless-stopped"

  ports {
    internal = 9090
    external = 9090
  }

  networks_advanced {
    name = docker_network.monitoring.name
  }

  upload {
    file    = "/etc/prometheus/prometheus.yml"
    content = file("${path.module}/prometheus.yml")
  }

  upload {
    file    = "/etc/prometheus/alerts.yml"
    content = file("${path.module}/alerts.yml")
  }
}
