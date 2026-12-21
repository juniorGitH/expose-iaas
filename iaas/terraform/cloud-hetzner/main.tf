terraform {
  required_version = ">= 1.5.0"
  required_providers {
    hcloud = {
      source  = "hetznercloud/hcloud"
      version = "~> 1.49"
    }
  }
}

# Provider IaaS cloud réel (low-cost). Nécessite HCLOUD_TOKEN.
# Plafond budgétaire : voir docs/billing.md — ne pas laisser de VM allumée hors démo.

provider "hcloud" {}

resource "hcloud_ssh_key" "lab" {
  name       = "expose-iaas-lab"
  public_key = file(var.ssh_public_key_path)
}

resource "hcloud_firewall" "lab" {
  name = "expose-iaas-fw"
  rule {
    direction  = "in"
    protocol   = "tcp"
    port       = "22"
    source_ips = var.ssh_allow_cidrs
  }
  rule {
    direction  = "in"
    protocol   = "tcp"
    port       = "80"
    source_ips = ["0.0.0.0/0", "::/0"]
  }
  rule {
    direction  = "in"
    protocol   = "tcp"
    port       = "443"
    source_ips = ["0.0.0.0/0", "::/0"]
  }
}

resource "hcloud_server" "iaas" {
  name         = var.server_name
  image        = "ubuntu-24.04"
  server_type  = var.server_type
  location     = var.location
  ssh_keys     = [hcloud_ssh_key.lab.id]
  firewall_ids = [hcloud_firewall.lab.id]
  labels = {
    project = "expose-iaas"
    env     = var.environment
    owner   = "client-iaas"
  }
  public_net {
    ipv4_enabled = true
    ipv6_enabled = true
  }
}

variable "server_name" {
  type    = string
  default = "expose-iaas-lab"
}

variable "server_type" {
  type    = string
  default = "cpx22"
}

variable "location" {
  type    = string
  default = "nbg1"
}

variable "environment" {
  type    = string
  default = "lab"
}

variable "ssh_public_key_path" {
  type    = string
  default = "~/.ssh/id_ed25519.pub"
}

variable "ssh_allow_cidrs" {
  type    = list(string)
  default = ["0.0.0.0/0"]
}

output "ipv4" {
  value = hcloud_server.iaas.ipv4_address
}

output "responsibility" {
  value = "Hetzner gère le hardware et l'hyperviseur. OS, firewall hôte, Docker, TLS, backup et FinOps restent au client."
}
