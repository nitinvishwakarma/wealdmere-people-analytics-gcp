variable "project_id" {
  description = "GCP Project ID"
  type        = string
  default     = "onyx-data-challenge"
}

variable "region" {
  description = "GCP region (London, UK to match Wealdmere Group)"
  type        = string
  default     = "europe-west2"
}

variable "bucket_name" {
  description = "Globally unique GCS bucket name for the Medallion Data Lake"
  type        = string
  default     = "wealdmere-datalake-onyx-2026"
}