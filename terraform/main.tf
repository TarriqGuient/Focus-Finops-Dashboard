terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Raw billing exports land here (CUR / Cost Management / BigQuery export, copied in).
module "s3_cur_bucket" {
  source = "./modules/s3_cur_bucket"

  project_prefix = var.project_prefix
}

# Curated FOCUS Parquet + Glue catalog + Athena workgroup.
module "athena" {
  source = "./modules/athena"

  project_prefix    = var.project_prefix
  curated_bucket_id = module.s3_cur_bucket.curated_bucket_id
}
