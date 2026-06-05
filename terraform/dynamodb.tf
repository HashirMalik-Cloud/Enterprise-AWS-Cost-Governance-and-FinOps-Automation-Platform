resource "aws_dynamodb_table" "finops_findings" {
  name         = "FinOps-Governance-Findings"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "resourceId"

  attribute {
    name = "resourceId"
    type = "S"
  }

  tags = {
    Name        = "FinOps-Findings"
    Environment = var.environment
  }
}