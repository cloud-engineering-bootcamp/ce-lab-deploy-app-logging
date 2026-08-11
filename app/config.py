#Optional to add this file to the start of server.py application in ec2 instance

import os

# Application configuration
HOST = "0.0.0.0"
PORT = 5000

# Logging configuration
LOG_FILE = "application.log"
LOG_LEVEL = "INFO"

# CloudWatch configuration
LOG_GROUP_NAME = "/aws/application/api"
AWS_REGION = "us-east-1"