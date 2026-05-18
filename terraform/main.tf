terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_dynamodb_table" "draws" {
  name           = "lotto_draws"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "draw_date"
  attribute {
    name = "draw_date"
    type = "S"
  }
  tags = { Project = "lotto-analyzer-v2" }
}
