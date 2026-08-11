# Lab M6.01 - Deploy Application with Logging Configuration

**Repository:** [https://github.com/cloud-engineering-bootcamp/ce-lab-deploy-app-logging](https://github.com/cloud-engineering-bootcamp/ce-lab-deploy-app-logging)

**Activity Type:** Individual  
**Estimated Time:** 45 minutes

## Learning Objectives

- [ ] Configure structured logging in an application
- [ ] Install and configure CloudWatch Logs Agent
- [ ] Send application logs to CloudWatch Logs
- [ ] Query logs using CloudWatch Logs Insights
- [ ] Set appropriate retention policies

## Your Task

Deploy a simple workload (web application) with properly configured structured logging that sends logs to CloudWatch Logs.

**Success Criteria:**
- Application emits structured JSON logs
- Logs appear in CloudWatch Logs
- Can query logs with Logs Insights
- Retention policy configured

## Quick Start

```bash
# 1. Install CloudWatch Logs Agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb

# 2. Configure application logging (Python example)
pip install structlog boto3

# 3. Deploy application with structured logging

# 4. Verify logs in CloudWatch
aws logs describe-log-groups
aws logs tail /aws/application/api --follow
```

## 📤 What to Submit

**Submission Type:** GitHub Repository

Create a **public** GitHub repository named `ce-lab-app-logging-config` containing:

### Required Files

**1. README.md**
- Overview of logging configuration
- Steps to deploy and configure
- How to verify logs are working
- Screenshots of CloudWatch Logs
- Challenges faced and solutions

**2. Application Code** (`app/`)
- Simple web application with structured logging
- Python, Node.js, or language of choice
- Include example log output

**3. CloudWatch Configuration** (`config/`)
- `cloudwatch-agent-config.json` - Agent configuration
- `log-group-config.txt` - Log group details
- `retention-policy.txt` - Retention settings

**4. Screenshots** (`screenshots/`)
- CloudWatch log group created
- Log streams with data
- Logs Insights query results
- Application running

**5. Log Examples** (`examples/`)
- `sample-logs.json` - Example structured log entries
- `queries.txt` - CloudWatch Logs Insights queries you tested

### Repository Structure
```
ce-lab-app-logging-config/
├── README.md
├── app/
│   ├── server.py (or server.js)
│   ├── requirements.txt (or package.json)
│   └── config.py
├── config/
│   ├── cloudwatch-agent-config.json
│   ├── log-group-config.txt
│   └── retention-policy.txt
├── examples/
│   ├── sample-logs.json
│   └── queries.txt
└── screenshots/
    ├── 01-log-group.png
    ├── 02-log-streams.png
    ├── 03-log-insights.png
    └── 04-application-running.png
```

## Grading: 100 points

- Application with structured logging: 30pts
- CloudWatch Agent configuration: 25pts
- Logs successfully in CloudWatch: 20pts
- Logs Insights queries: 15pts
- Documentation and screenshots: 10pts

## Detailed Instructions

### Part 1: Create Application with Structured Logging (15 min)

**Python Application Example:**

```python
# app/server.py
import structlog
from flask import Flask, request
import uuid
import time

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_log_level,
        structlog.processors.JSONRenderer()
    ],
    logger_factory=structlog.PrintLoggerFactory(),
)

logger = structlog.get_logger()
app = Flask(__name__)

@app.route('/')
def index():
    correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4()))
    
    logger.info(
        "request_received",
        correlation_id=correlation_id,
        path="/",
        method=request.method,
        ip=request.remote_addr
    )
    
    return {"message": "Hello World", "correlation_id": correlation_id}

@app.route('/health')
def health():
    logger.info("health_check", status="healthy")
    return {"status": "healthy"}

@app.route('/order', methods=['POST'])
def create_order():
    correlation_id = str(uuid.uuid4())
    data = request.get_json()
    
    logger.info(
        "order_created",
        correlation_id=correlation_id,
        order_id=f"ord-{uuid.uuid4().hex[:8]}",
        amount=data.get('amount', 0),
        items=data.get('items', 0),
        user_id=data.get('user_id')
    )
    
    return {"status": "created", "correlation_id": correlation_id}

if __name__ == '__main__':
    logger.info("application_started", port=5000)
    app.run(host='0.0.0.0', port=5000)
```

**Requirements:**
```
# requirements.txt
flask
structlog
boto3
```

**Node.js Alternative:**

```javascript
// app/server.js
const express = require('express');
const winston = require('winston');
const { v4: uuidv4 } = require('uuid');

const logger = winston.createLogger({
  format: winston.format.combine(
    winston.format.timestamp(),
    winston.format.json()
  ),
  transports: [
    new winston.transports.Console(),
    new winston.transports.File({ filename: 'application.log' })
  ]
});

const app = express();
app.use(express.json());

app.get('/', (req, res) => {
  const correlationId = req.headers['x-correlation-id'] || uuidv4();
  
  logger.info('request_received', {
    correlation_id: correlationId,
    path: '/',
    method: req.method,
    ip: req.ip
  });
  
  res.json({ message: 'Hello World', correlation_id: correlationId });
});

app.get('/health', (req, res) => {
  logger.info('health_check', { status: 'healthy' });
  res.json({ status: 'healthy' });
});

app.post('/order', (req, res) => {
  const correlationId = uuidv4();
  
  logger.info('order_created', {
    correlation_id: correlationId,
    order_id: `ord-${uuidv4().substring(0, 8)}`,
    amount: req.body.amount || 0,
    items: req.body.items || 0,
    user_id: req.body.user_id
  });
  
  res.json({ status: 'created', correlation_id: correlationId });
});

const PORT = 5000;
app.listen(PORT, () => {
  logger.info('application_started', { port: PORT });
  console.log(`Server running on port ${PORT}`);
});
```

### Part 2: Install CloudWatch Logs Agent (10 min)

**Install Agent:**
```bash
# Download
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb

# Install
sudo dpkg -i -E ./amazon-cloudwatch-agent.deb

# Verify installation
/opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -a query -m ec2 -c default -s
```

**Create IAM Role:**
```bash
# Create policy
cat > cloudwatch-logs-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents",
        "logs:DescribeLogStreams"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    }
  ]
}
EOF

# Create policy
aws iam create-policy \
  --policy-name CloudWatchLogsPolicy \
  --policy-document file://cloudwatch-logs-policy.json

# Attach to EC2 instance role
aws iam attach-role-policy \
  --role-name YourEC2Role \
  --policy-arn arn:aws:iam::YOUR-ACCOUNT-ID:policy/CloudWatchLogsPolicy
```

### Part 3: Configure CloudWatch Agent (10 min)

**Configuration File:**
```json
{
  "logs": {
    "logs_collected": {
      "files": {
        "collect_list": [
          {
            "file_path": "/home/ubuntu/app/application.log",
            "log_group_name": "/aws/application/api",
            "log_stream_name": "{instance_id}",
            "timezone": "UTC",
            "timestamp_format": "%Y-%m-%dT%H:%M:%S"
          }
        ]
      }
    }
  }
}
```

**Save and Start Agent:**
```bash
# Save config
sudo mkdir -p /opt/aws/amazon-cloudwatch-agent/etc/
sudo nano /opt/aws/amazon-cloudwatch-agent/etc/config.json
# Paste config above

# Start agent
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a fetch-config \
  -m ec2 \
  -s \
  -c file:/opt/aws/amazon-cloudwatch-agent/etc/config.json
```

### Part 4: Generate Logs and Verify (10 min)

**Generate Traffic:**
```bash
# Start application
python3 app/server.py

# In another terminal, generate requests
curl http://localhost:5000/
curl http://localhost:5000/health
curl -X POST http://localhost:5000/order \
  -H "Content-Type: application/json" \
  -d '{"amount": 99.99, "items": 3, "user_id": "user-123"}'

# Generate multiple requests
for i in {1..50}; do
  curl http://localhost:5000/ &
done
```

**Verify in CloudWatch:**
```bash
# List log groups
aws logs describe-log-groups

# List log streams
aws logs describe-log-streams --log-group-name /aws/application/api

# Tail logs
aws logs tail /aws/application/api --follow

# Get recent events
aws logs get-log-events \
  --log-group-name /aws/application/api \
  --log-stream-name i-your-instance-id \
  --limit 10
```

### Part 5: CloudWatch Logs Insights Queries (5 min)

**Query Examples:**

**Find all order_created events:**
```
fields @timestamp, @message
| filter event = "order_created"
| sort @timestamp desc
| limit 20
```

**Calculate average order amount:**
```
fields amount
| filter event = "order_created"
| stats avg(amount) as avg_order, count() as total_orders
```

**Count events by type:**
```
fields event
| stats count() by event
| sort count() desc
```

**Find slow requests (if you add duration):**
```
fields @timestamp, path, duration_ms
| filter duration_ms > 1000
| sort duration_ms desc
```

**Track requests by correlation ID:**
```
fields @timestamp, event, @message
| filter correlation_id = "your-correlation-id"
| sort @timestamp asc
```

### Part 6: Set Retention Policy (5 min)

```bash
# Set retention to 30 days
aws logs put-retention-policy \
  --log-group-name /aws/application/api \
  --retention-in-days 30

# Verify
aws logs describe-log-groups \
  --log-group-name-prefix /aws/application/api
```

## Reflection Questions

Answer these in your README:

1. **Why use structured logging instead of plain text?**

Structured logging stores log information in a consistent format, such as JSON, with separate fields for things like timestamp, log level, request ID, and message.

This makes logs much easier to search, filter, analyze, and visualize in tools such as Amazon CloudWatch Logs. For example, we can quickly find all ERROR logs or search for a specific correlation ID without parsing unstructured text manually.

2. **What sensitive data should never be logged?**

Sensitive information should never be included in application logs. This includes:

Passwords and authentication credentials
API keys, access tokens, and secrets
Credit/debit card numbers and payment information
Personally identifiable information (PII), such as unnecessary addresses, phone numbers, or identity documents
Session tokens and private security information

Logs should contain only the information necessary for troubleshooting and monitoring.

3. **How does correlation ID help debugging?**

A correlation ID is a unique identifier assigned to a request. The same ID can be included in logs generated by different services while processing that request.

This allows developers and Cloud Engineers to follow a request across multiple services and identify where a problem occurred.

For example:

Request → Load Balancer → Application → Database
             │                │
             └── Correlation ID: abc-123 ──┘

By searching for abc-123 in CloudWatch Logs, we can see all related log entries and understand the complete request flow.

4. **What retention period should you use?**

The retention period should balance compliance requirements, troubleshooting needs, and cost.

Logs should be kept for as long as they are required for operational or legal/compliance purposes. There is no single retention period that is appropriate for every application.

For example:

Development environments: short retention such as 7–14 days
Production applications: potentially 30–90 days
Compliance/audit logs: longer retention if required by company policy or regulations

After the required retention period, logs should be automatically deleted or archived to lower-cost storage.

5. **How can you reduce CloudWatch Logs costs?**

CloudWatch Logs costs can be reduced by:

Using appropriate log levels (DEBUG, INFO, WARNING, ERROR) and avoiding unnecessary debug logs in production
Setting an appropriate log retention period
Avoiding logging sensitive or unnecessary information
Filtering logs so that only useful information is sent or retained
Reducing excessively verbose application logs
Using metrics and alarms instead of logging every routine event
Archiving logs that must be retained for compliance but are rarely accessed

The goal is to keep logs useful and searchable without generating unnecessary log volume.

## Bonus Challenges

**+5 points each:**
- [ ] Add error logging with stack traces
- [ ] Implement log filtering (don't send DEBUG to CloudWatch)
- [ ] Create a custom metric from logs (e.g., order count)
- [ ] Set up a metric filter and alarm
- [ ] Add multiple log streams (different services)

## Troubleshooting

**Issue: Logs not appearing in CloudWatch**
- Check CloudWatch Agent status
- Verify IAM permissions
- Check log file path in config
- Look for agent errors: `/opt/aws/amazon-cloudwatch-agent/logs/`

**Issue: Permission denied**
- Ensure EC2 instance has IAM role
- Verify role has CloudWatch Logs permissions
- Check log file permissions

**Issue: Structured logs not parsing**
- Ensure JSON is valid
- Check timestamp format
- Verify log format in agent config

## Resources

- [CloudWatch Logs Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_GettingStarted.html)
- [Structured Logging Best Practices](https://www.thoughtworks.com/insights/blog/structured-logging)
- [CloudWatch Logs Insights Query Syntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html)
- [Python structlog Documentation](https://www.structlog.org/)

---

**Great work on instrumenting your application!** 🎉
