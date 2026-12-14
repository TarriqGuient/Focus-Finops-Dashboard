output "raw_bucket" {
  value = module.s3_cur_bucket.raw_bucket_id
}

output "curated_bucket" {
  value = module.s3_cur_bucket.curated_bucket_id
}

output "athena_workgroup" {
  value = module.athena.workgroup_name
}

output "glue_database" {
  value = module.athena.glue_database_name
}
