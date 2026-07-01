# Set environment variables for MSCN Jira reminder script
# Run this script in PowerShell before executing the Python script.

$env:JIRA_BASE_URL = "https://daicompanies.atlassian.net"
$env:JIRA_EMAIL = "your-jira-email@company.com"
$env:JIRA_API_TOKEN = "your-jira-api-token"
$env:JIRA_PROJECT_KEY = "MSCN"
$env:SMTP_HOST = "smtp.office365.com"
$env:SMTP_PORT = "587"
$env:SMTP_USERNAME = "your-smtp-username"
$env:SMTP_PASSWORD = "your-smtp-password"
$env:SMTP_FROM = "your-sender@company.com"
$env:SMTP_TO = "your-recipient@company.com"
$env:MAIL_SUBJECT = "Reminder: Overdue Jira Tickets"

Write-Host "Environment variables have been set for the reminder script."
Write-Host "You can now run: python .\\MSCN_send_reminder_email.py"
