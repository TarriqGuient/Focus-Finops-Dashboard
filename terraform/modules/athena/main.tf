variable "project_prefix" {
  type = string
}

variable "curated_bucket_id" {
  type = string
}

resource "aws_glue_catalog_database" "focus" {
  name = replace("${var.project_prefix}-focus", "-", "_")
}

resource "aws_athena_workgroup" "focus" {
  name = "${var.project_prefix}-wg"

  configuration {
    result_configuration {
      output_location = "s3://${var.curated_bucket_id}/athena-results/"
    }
  }
}

output "workgroup_name" { value = aws_athena_workgroup.focus.name }
output "glue_database_name" { value = aws_glue_catalog_database.focus.name }
