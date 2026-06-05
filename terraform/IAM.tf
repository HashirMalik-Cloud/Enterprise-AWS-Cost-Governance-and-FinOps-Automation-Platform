# IAM Role for FinOps Lambda
resource "aws_iam_role" "finops_lambda_role" {
  name = "FinOps-Lambda-Role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

# Read-only access to billing & cost data
resource "aws_iam_role_policy_attachment" "cost_explorer" {
  role       = aws_iam_role.finops_lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/AWSBillingReadOnlyAccess"
}

# Basic CloudWatch logging for Lambda
resource "aws_iam_role_policy_attachment" "cloudwatch_logs" {
  role       = aws_iam_role.finops_lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}
