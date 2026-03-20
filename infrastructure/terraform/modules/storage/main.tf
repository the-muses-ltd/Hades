variable "project_id" { type = string }
variable "region" { type = string }
variable "environment" { type = string }

resource "google_storage_bucket" "mlflow_artifacts" {
  name          = "hades-${var.environment}-mlflow-artifacts"
  location      = var.region
  project       = var.project_id
  force_destroy = var.environment != "prod"

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 90
    }
    action {
      type = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }
}

resource "google_storage_bucket" "dvc_data" {
  name          = "hades-${var.environment}-dvc-data"
  location      = var.region
  project       = var.project_id
  force_destroy = var.environment != "prod"

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }
}

resource "google_storage_bucket" "models" {
  name          = "hades-${var.environment}-models"
  location      = var.region
  project       = var.project_id
  force_destroy = var.environment != "prod"

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }
}

resource "google_sql_database_instance" "postgres" {
  name             = "hades-${var.environment}-db"
  database_version = "POSTGRES_16"
  region           = var.region
  project          = var.project_id

  settings {
    tier = var.environment == "prod" ? "db-custom-4-16384" : "db-f1-micro"

    ip_configuration {
      ipv4_enabled    = false
      private_network = "projects/${var.project_id}/global/networks/hades-${var.environment}-vpc"
    }

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = var.environment == "prod"
    }
  }

  deletion_protection = var.environment == "prod"
}

resource "google_sql_database" "mlflow" {
  name     = "mlflow"
  instance = google_sql_database_instance.postgres.name
  project  = var.project_id
}

resource "google_sql_database" "feast" {
  name     = "feast"
  instance = google_sql_database_instance.postgres.name
  project  = var.project_id
}

resource "google_sql_database" "kubeflow" {
  name     = "kubeflow_pipelines"
  instance = google_sql_database_instance.postgres.name
  project  = var.project_id
}

output "mlflow_bucket" {
  value = google_storage_bucket.mlflow_artifacts.name
}

output "dvc_bucket" {
  value = google_storage_bucket.dvc_data.name
}

output "db_connection_name" {
  value = google_sql_database_instance.postgres.connection_name
}
