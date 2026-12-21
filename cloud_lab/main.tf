terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
  zone    = var.zone
}

resource "google_compute_network" "lab_vpc" {
  name                    = "zoomcamp-lab-vpc"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "lab_subnet" {
  name          = "zoomcamp-lab-subnet"
  ip_cidr_range = "10.0.1.0/24"
  region        = var.region
  network       = google_compute_network.lab_vpc.id
}

resource "google_compute_firewall" "allow_ssh" {
  name    = "zoomcamp-allow-ssh"
  network = google_compute_network.lab_vpc.name

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["ssh-lab"]
}

resource "google_compute_instance" "lab_vm" {
  name         = "zoomcamp-lab-vm"
  machine_type = "e2-micro"
  zone         = var.zone
  tags         = ["ssh-lab"]

  boot_disk {
    initialize_params {
      image = "ubuntu-os-cloud/ubuntu-2404-lts-amd64"
      size  = 15
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.lab_subnet.id
    access_config {}
  }

  metadata = {
    ssh-keys = "${var.ssh_user}:${file(var.ssh_pub_key_path)}"
  }
}

output "vm_public_ip" {
  value = google_compute_instance.lab_vm.network_interface[0].access_config[0].nat_ip
}