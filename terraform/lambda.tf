# Dynamically zip the code from my flat repository directory
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda_function/finops_analyzer"
  output_path = "${path.module}/finops_analyzer.zip"
}

resource "aws_lambda_function" "finops_analyzer" {
  filename         = data.archive_file.lambda_zip.output_path
  function_name    = "FinOps-Cost-Analyzer"
  role             = aws_iam_role.finops_lambda_role.arn
  handler          = "index.lambda_handler"
  runtime          = "python3.11"
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  timeout          = 60 # Allows enough time for multiple EC2 describes and Cost Explorer API tasks

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.finops_findings.name
      SNS_TOPIC_ARN  = aws_sns_topic.finops_alerts.arn
    }
  }

  tags = {
    Environment = var.environment
  }
}

# Grants explicit invoke permissions to my daily EventBridge cron
resource "aws_lambda_permission" "allow_eventbridge" {
  statement_id  = "AllowExecutionFromEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.finops_analyzer.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.daily_finops_cron.arn
}