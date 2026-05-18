resource "aws_iam_role" "lambda_role" {
  name = "lotto_lambda_role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "basic" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_lambda_function" "lotto" {
  function_name = "lotto_weekly_job"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_handler.handler"
  runtime       = "python3.11"
  timeout       = 300
  memory_size   = 512
  filename      = "../build/lambda.zip"
  
  environment {
    variables = {
      LINE_NOTIFY_TOKEN = var.line_token
      DB_HOST           = "your-rds-endpoint"
    }
  }
}

resource "aws_cloudwatch_event_rule" "weekly" {
  name                = "lotto_weekly_schedule"
  # 每週三、六 22:30 (UTC = 14:30)
  schedule_expression = "cron(30 14 ? * WED,SAT *)"
}

resource "aws_cloudwatch_event_target" "lambda_target" {
  rule = aws_cloudwatch_event_rule.weekly.name
  arn  = aws_lambda_function.lotto.arn
}

resource "aws_lambda_permission" "allow_eventbridge" {
  statement_id  = "AllowEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.lotto.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.weekly.arn
}
