terraform {
  required_version = ">= 1.5.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0.2"
    }
  }
}

provider "docker" {}

# IaC locale : décrit l'instance de calcul du laboratoire IaaS.
# La stack applicative complète reste orchestrée par Compose ; Terraform
# industrialise le provisionnement rejouable de la couche compute/storage/network.

resource "docker_network" "iaas_lab" {
  name = "iaas-tf-lab"
}

resource "docker_volume" "iaas_data" {
  name = "iaas-tf-data"
}

resource "docker_image" "compute" {
  name = "expose-iaas-compute:tf"
  build {
    context    = "${path.module}/../../lab"
    dockerfile = "Dockerfile"
  }
}

resource "docker_container" "compute" {
  name     = "iaas-tf-compute"
  image    = docker_image.compute.image_id
  hostname = "iaas-tf-compute"
  restart  = "unless-stopped"
  env      = ["SSH_PASSWORD=${var.ssh_password}"]
  ports {
    internal = 22
    external = var.ssh_port
  }
  volumes {
    volume_name    = docker_volume.iaas_data.name
    container_path = "/data"
  }
  networks_advanced {
    name = docker_network.iaas_lab.name
  }
  labels {
    label = "iaas.responsibility"
    value = "compute-os-ssh"
  }
}

variable "ssh_password" {
  type      = string
  sensitive = true
  default   = "labssh_change_me"
}

variable "ssh_port" {
  type    = number
  default = 2223
}

output "ssh" {
  value = "ssh iaas@127.0.0.1 -p ${var.ssh_port}"
}

output "responsibility" {
  value = "Après apply : OS, comptes, SSH, volume /data et port exposé sont sous responsabilité client IaaS."
}
