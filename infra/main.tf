terraform {
  required_version = ">= 1.5.0"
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
}

# 1. Medallion Data Lake Bucket (Bronze / Silver / Gold)
resource "google_storage_bucket" "datalake" {
  name                        = var.bucket_name
  location                    = var.region
  uniform_bucket_level_access = true
  force_destroy               = true # Convenient for portfolio dev; false in prod!

  lifecycle_rule {
    condition {
      age            = 30
      matches_prefix = ["bronze/"]
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }
}

# 2. BigQuery Silver Dataset (Cleaned, typed tables)
resource "google_bigquery_dataset" "silver" {
  dataset_id = "wealdmere_silver"
  location   = var.region
}

# 3. BigQuery Gold Dataset (dbt Analytical Marts)
resource "google_bigquery_dataset" "gold" {
  dataset_id = "wealdmere_gold"
  location   = var.region
}