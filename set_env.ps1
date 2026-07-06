# Set environment variables for the MSCN Jira reminder script.
# Update the values below to match your own environment.

$env:JIRA_BASE_URL = "https://daicompanies.atlassian.net"
$env:JIRA_EMAIL = "art.yuan@williamoneilchina.com"
$env:JIRA_API_TOKEN = "YOUR_JIRA_API_TOKEN"
$env:JIRA_PROJECT_KEY = "MSCN"
$env:SMTP_HOST = "smtp.office365.com"
$env:SMTP_PORT = "587"
$env:SMTP_USERNAME = "art.yuan@williamoneilchina.com"
$env:SMTP_PASSWORD = "YOUR_SMTP_PASSWORD"
$env:SMTP_FROM = "art.yuan@williamoneilchina.com"
$env:SMTP_TO = "{{#issue.assignee}}{{issue.assignee.emailAddress}}{{/issue.assignee}}"
$env:MAIL_SUBJECT = "Reminder: Overdue Jira Tickets"

Write-Host "Environment variables have been set for the reminder script."
Write-Host "You can now run: python .\\MSCN_send_reminder_email.py"
