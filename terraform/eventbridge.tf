resource "aws_cloudwatch_event_rule" "daily_finops_cron" {
  name                = "daily-finops-cron-trigger"
  description         = "Triggers FinOps cost optimization scanner once a day"
  schedule_expression = "rate(1 day)"
}

resource "aws_cloudwatch_event_target" "trigger_target" {
  rule      = aws_cloudwatch_event_rule.daily_finops_cron.name
  target_id = "ExecuteFinOpsLambda"
  arn       = aws_lambda_function.finops_analyzer.arn
}