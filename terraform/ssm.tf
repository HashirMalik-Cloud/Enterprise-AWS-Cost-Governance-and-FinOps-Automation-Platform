resource "aws_ssm_document" "ec2_cleanup" {
  name          = "EC2_Cleanup_Handler"
  document_type = "Automation"
  content       = file("${path.module}/../ssm_documents/ec2_cleanup_handler.json")

  tags = {
    Environment = var.environment
  }
}