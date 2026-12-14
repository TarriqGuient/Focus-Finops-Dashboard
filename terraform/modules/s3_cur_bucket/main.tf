variable "project_prefix" {
  type = string
}

resource "aws_s3_bucket" "raw" {
  bucket = "${var.project_prefix}-raw"
}

resource "aws_s3_bucket" "curated" {
  bucket = "${var.project_prefix}-curated"
}

resource "aws_s3_bucket_versioning" "raw" {
  bucket = aws_s3_bucket.raw.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_versioning" "curated" {
  bucket = aws_s3_bucket.curated.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "raw" {
  bucket = aws_s3_bucket.raw.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "curated" {
  bucket = aws_s3_bucket.curated.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}

output "raw_bucket_id" { value = aws_s3_bucket.raw.id }
output "curated_bucket_id" { value = aws_s3_bucket.curated.id }
