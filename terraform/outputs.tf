output "dynamodb_table_name" {
  value       = aws_dynamodb_table.finops_findings.name
  description = "The name of the DynamoDB findings registry table"
}

output "sns_topic_arn" {
  value       = aws_sns_topic.finops_alerts.arn
  description = "The ARN of the central notification broadcast stream"
}

output "lambda_function_arn" {
  value       = aws_lambda_function.finops_analyzer.arn
  description = "The main execution control plane Lambda ARN"
}