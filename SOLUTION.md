# Lab M6.01 - Deploy Application with Logging Configuration

**Repository:[github.com/HafizAQ/ce-lab-deploy-app-logging](https://github.com/HafizAQ/ce-lab-deploy-app-logging)**

**Activity Type:** Individual
**Estimated Time:** 45 minutes

## Solution Summary

A Flask application was deployed on an Amazon Linux 2023 EC2 instance. The application writes structured JSON logs to `application.log`, and the Amazon CloudWatch Agent forwards the file to the CloudWatch log group `/aws/application/api`.

## 1. Application and Structured Logging

Installed the required packages on the EC2 instance:

```bash
sudo dnf install -y python3-pip
pip3 install flask structlog boto3
```

The Flask application was configured with `structlog` so that requests such as `/`, `/health`, and `/order` generate JSON log entries with fields such as `event`, `correlation_id`, `path`, `amount`, and `timestamp`.

The application was started from the `app` directory so that the log file is created at the path expected by the CloudWatch Agent:

```bash
cd ~/app
python3 server.py
```

![Application running](screenshots/04-application-running.png)

## 2. IAM Configuration

Created/used the IAM role `CloudWatchAgentRole`, policy `CloudWatchLogsPolicy`, and instance profile `CloudWatchAgentProfile`.

The policy grants the instance permission to create log groups/streams and send events to CloudWatch Logs.

During the lab, some IAM resources already existed. Instead of creating duplicates, the existing policy ARN was retrieved and reused:

```bash
POLICY_ARN=$(aws iam list-policies \
  --scope Local \
  --query "Policies[?PolicyName=='CloudWatchLogsPolicy'].Arn | [0]" \
  --output text)

aws iam attach-role-policy \
  --role-name CloudWatchAgentRole \
  --policy-arn "$POLICY_ARN"
```

The instance profile already contained one role, so its current role was checked before making changes:

```bash
aws iam get-instance-profile \
  --instance-profile-name CloudWatchAgentProfile \
  --query 'InstanceProfile.Roles[*].RoleName' \
  --output text
```

## 3. CloudWatch Agent Configuration

Installed the Amazon CloudWatch Agent:

```bash
wget https://s3.amazonaws.com/amazoncloudwatch-agent/amazon_linux/amd64/latest/amazon-cloudwatch-agent.rpm
sudo rpm -U ./amazon-cloudwatch-agent.rpm
```

The agent was configured to monitor:

```text
/home/ec2-user/app/application.log
```

and send the logs to:

```text
/aws/application/api
```

with one log stream per EC2 instance using `{instance_id}`.

The agent was started with:

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a fetch-config \
  -m ec2 \
  -s \
  -c file:/opt/aws/amazon-cloudwatch-agent/etc/config.json
```

## 4. Generate and Verify Logs

Generated application traffic:

```bash
curl http://localhost:5000/
curl http://localhost:5000/health
curl -X POST http://localhost:5000/order \
  -H "Content-Type: application/json" \
  -d '{"amount":99.99,"items":3,"user_id":"user-123"}'
```

CloudWatch successfully created the log group and EC2 log stream.

![CloudWatch log group](screenshots/01-log-group.png)

![CloudWatch log stream](screenshots/02-log-streams.png)

Logs can also be verified from the CLI:

```bash
aws logs tail /aws/application/api --follow
```

## 5. CloudWatch Logs Insights

The `/aws/application/api` log group was opened in CloudWatch Logs Insights and tested with queries such as:

```text
fields @timestamp, @message
| sort @timestamp desc
| limit 100
```

For structured application events:

```text
fields @timestamp, event, correlation_id, amount
| filter event = "order_created"
| sort @timestamp desc
```

![CloudWatch Logs Insights](screenshots/03-log-insights.png)

## 6. Retention Policy

Set the log retention period to 30 days:

```bash
aws logs put-retention-policy \
  --log-group-name /aws/application/api \
  --retention-in-days 30
```

Verify it with:

```bash
aws logs describe-log-groups \
  --log-group-name-prefix /aws/application/api
```

> Note: if `01-log-group.png` still shows **Never expire**, recapture that screenshot after applying the 30-day retention policy.

## Challenges and Solutions

- **`EntityAlreadyExists` for IAM policy/profile:** reused the existing IAM resources instead of recreating them.
- **`--policy-arn: expected one argument`:** the variable was empty because `create-policy` failed; retrieved the existing policy ARN with `list-policies`.
- **`LimitExceeded` for instance profile:** the profile already had one role, so its existing role was checked instead of adding a second role.

## Reflection

1. **Why structured logging?** It makes logs searchable and allows CloudWatch to filter and aggregate fields without parsing plain text.
2. **What should not be logged?** Passwords, API keys, access tokens, card details, and unnecessary personal data.
3. **Why use correlation IDs?** They allow all log entries belonging to the same request to be traced together.
4. **Retention period:** 30 days is appropriate for this lab and limits unnecessary storage cost.
5. **How to reduce CloudWatch cost?** Use suitable log levels, avoid excessive debug logs, set retention, and collect only useful log files.

## Result

The lab requirements were completed: the application produced structured logs, the CloudWatch Agent forwarded them to `/aws/application/api`, the log stream was visible in CloudWatch, Logs Insights queries were tested, and a 30-day retention policy was configured.
