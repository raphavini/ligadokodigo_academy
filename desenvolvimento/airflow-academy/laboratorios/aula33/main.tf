terraform {
  required_version = ">= 1.6.0, < 2.0.0"
  required_providers {
    google = { source = "hashicorp/google", version = ">= 6.0, < 8.0" }
  }
}
variable "project" { type = string }
variable "region" { type = string }
variable "bucket_name" { type = string }
variable "runtime_email" { type = string }
provider "google" { project = var.project }
resource "google_storage_bucket" "lab" {
  name = var.bucket_name
  location = var.region
  uniform_bucket_level_access = true
  public_access_prevention = "enforced"
  force_destroy = false
  labels = { curso = "academy", ambiente = "lab" }
}
resource "google_storage_bucket_iam_member" "runtime" {
  bucket = google_storage_bucket.lab.name
  role = "roles/storage.objectUser"
  member = "serviceAccount:${var.runtime_email}"
}
