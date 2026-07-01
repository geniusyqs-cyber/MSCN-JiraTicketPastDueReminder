# MSCN Jira Ticket Past Due Reminder

This repository contains a Python script for sending reminder emails about overdue Jira tickets in the MSCN project.

## Usage

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set the required environment variables:
   ```powershell
   .\set_env.ps1
   ```
   Or set them manually in PowerShell:
   ```powershell
   $env:JIRA_BASE_URL="https://your-company.atlassian.net"
   $env:JIRA_EMAIL="your-email@example.com"
   $env:JIRA_API_TOKEN="your-jira-api-token"
   $env:JIRA_PROJECT_KEY="MSCN"
   $env:SMTP_HOST="smtp.office365.com"
   $env:SMTP_PORT="587"
   $env:SMTP_USERNAME="your-smtp-login"
   $env:SMTP_PASSWORD="your-smtp-password"
   $env:SMTP_FROM="your-sender@example.com"
   $env:SMTP_TO="recipient1@example.com,recipient2@example.com"
   ```

3. Run the script:
   ```powershell
   python .\MSCN_send_reminder_email.py
   ```

You can also override values directly from the command line, for example:

```powershell
python .\MSCN_send_reminder_email.py --project MSCN --to recipient@example.com --subject "Reminder: MSCN overdue tickets"
```
