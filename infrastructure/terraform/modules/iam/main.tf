variable "project_id" { type = string }
variable "environment" { type = string }
variable "gke_cluster_name" { type = string }

resource "google_service_account" "mlflow" {
  account_id   = "hades-${var.environment}-mlflow"
  display_name = "Hades MLflow Service Account"
  project      = var.project_id
}

resource "google_service_account" "kserve" {
  account_id   = "hades-${var.environment}-kserve"
  display_name = "Hades KServe Service Account"
  project      = var.project_id
}

resource "google_service_account" "pipelines" {
  account_id   = "hades-${var.environment}-pipelines"
  display_name = "Hades Kubeflow Pipelines Service Account"
  project      = var.project_id
}

# Grant storage access to MLflow SA
resource "google_project_iam_member" "mlflow_storage" {
  project = var.project_id
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.mlflow.email}"
}

# Grant storage access to KServe SA
resource "google_project_iam_member" "kserve_storage" {
  project = var.project_id
  role    = "roles/storage.objectViewer"
  member  = "serviceAccount:${google_service_account.kserve.email}"
}

# Grant storage + SQL access to Pipelines SA
resource "google_project_iam_member" "pipelines_storage" {
  project = var.project_id
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.pipelines.email}"
}

resource "google_project_iam_member" "pipelines_sql" {
  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.pipelines.email}"
}

# Workload Identity bindings
resource "google_service_account_iam_binding" "mlflow_workload_identity" {
  service_account_id = google_service_account.mlflow.name
  role               = "roles/iam.workloadIdentityUser"
  members = [
    "serviceAccount:${var.project_id}.svc.id.goog[default/mlflow]",
  ]
}

resource "google_service_account_iam_binding" "kserve_workload_identity" {
  service_account_id = google_service_account.kserve.name
  role               = "roles/iam.workloadIdentityUser"
  members = [
    "serviceAccount:${var.project_id}.svc.id.goog[default/kserve]",
  ]
}

output "mlflow_sa_email" {
  value = google_service_account.mlflow.email
}

output "kserve_sa_email" {
  value = google_service_account.kserve.email
}

output "pipelines_sa_email" {
  value = google_service_account.pipelines.email
}
