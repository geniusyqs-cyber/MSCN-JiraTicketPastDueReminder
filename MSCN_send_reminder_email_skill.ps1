param(
    [string]$Project = $env:JIRA_PROJECT_KEY,
    [string]$To = $env:SMTP_TO,
    [string]$Subject = $env:MAIL_SUBJECT,
    [string]$JiraUrl = $env:JIRA_BASE_URL,
    [string]$JiraEmail = $env:JIRA_EMAIL,
    [string]$JiraToken = $env:JIRA_API_TOKEN,
    [string]$SmtpHost = $env:SMTP_HOST,
    [string]$SmtpPort = $env:SMTP_PORT,
    [string]$SmtpUsername = $env:SMTP_USERNAME,
    [string]$SmtpPassword = $env:SMTP_PASSWORD,
    [string]$SmtpFrom = $env:SMTP_FROM
)

if (-not $Project) { $Project = "MSCN" }
if (-not $To) { Write-Error "SMTP 收件人未设置。请先设置 SMTP_TO 或传入 -To。"; exit 1 }
if (-not $JiraUrl) { Write-Error "Jira 地址未设置。请先设置 JIRA_BASE_URL 或传入 -JiraUrl。"; exit 1 }
if (-not $JiraEmail) { Write-Error "Jira 邮箱未设置。请先设置 JIRA_EMAIL 或传入 -JiraEmail。"; exit 1 }
if (-not $JiraToken) { Write-Error "Jira API Token 未设置。请先设置 JIRA_API_TOKEN 或传入 -JiraToken。"; exit 1 }
if (-not $SmtpHost) { Write-Error "SMTP 地址未设置。请先设置 SMTP_HOST 或传入 -SmtpHost。"; exit 1 }
if (-not $SmtpFrom) { Write-Error "发件人邮箱未设置。请先设置 SMTP_FROM 或传入 -SmtpFrom。"; exit 1 }

$scriptPath = Join-Path $PSScriptRoot "MSCN_send_reminder_email.py"
if (-not (Test-Path $scriptPath)) {
    Write-Error "找不到邮件提醒脚本: $scriptPath"
    exit 1
}

$pythonArgs = @(
    $scriptPath,
    "--project", $Project,
    "--to", $To,
    "--subject", $Subject,
    "--jira-url", $JiraUrl,
    "--jira-email", $JiraEmail,
    "--jira-token", $JiraToken,
    "--smtp-host", $SmtpHost,
    "--smtp-port", $SmtpPort,
    "--smtp-username", $SmtpUsername,
    "--smtp-password", $SmtpPassword,
    "--from", $SmtpFrom
)

python $pythonArgs
