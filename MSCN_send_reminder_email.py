#!/usr/bin/env python3
"""Send reminder emails for overdue Jira tickets in the MSCN project."""

import argparse
import os
import smtplib
import ssl
import sys
from datetime import datetime, timezone
from email.message import EmailMessage

try:
    import requests
except ImportError as exc:
    raise SystemExit("请先安装依赖: pip install -r requirements.txt") from exc


def get_env(name: str, default: str | None = None, required: bool = False) -> str | None:
    value = os.getenv(name, default)
    if required and not value:
        raise SystemExit(f"请先设置环境变量 {name}")
    return value


def parse_recipients(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def build_default_jql(project_key: str) -> str:
    return (
        f'project = {project_key} AND duedate < now() '
        "AND statusCategory != Done AND resolution = Unresolved"
    )


def fetch_overdue_issues(
    base_url: str,
    email: str,
    api_token: str,
    project_key: str,
    jql: str | None = None,
) -> list[dict]:
    url = f"{base_url.rstrip('/')}/rest/api/3/search"
    payload = {
        "jql": jql or build_default_jql(project_key),
        "fields": ["summary", "status", "assignee", "duedate", "key", "self"],
        "maxResults": 100,
    }
    response = requests.post(
        url,
        auth=(email, api_token),
        headers={"Content-Type": "application/json"},
        json=payload,
        timeout=30,
    )
    if response.status_code != 200:
        raise SystemExit(f"查询 Jira 失败: {response.status_code}\n{response.text}")

    data = response.json()
    return data.get("issues", [])


def format_issue(issue: dict) -> str:
    fields = issue.get("fields", {})
    key = issue.get("key", "")
    summary = fields.get("summary", "")
    status = fields.get("status", {}).get("name", "")
    due_date = fields.get("duedate", "") or ""
    assignee = fields.get("assignee") or {}
    assignee_name = assignee.get("displayName") or assignee.get("name") or ""
    return f"- {key}: {summary}\n  Status: {status}\n  Due: {due_date}\n  Assignee: {assignee_name}" 


def build_email_body(project_key: str, issues: list[dict]) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S %Z")
    if not issues:
        return (
            f"Hello,\n\nNo overdue Jira issues were found for project {project_key} at {now}."
        )

    lines = [
        f"Hello,",
        "",
        f"This is a reminder that the following Jira tickets are overdue for project {project_key}:",
        "",
    ]
    for issue in issues:
        lines.append(format_issue(issue))
        lines.append("")
    lines.append(f"Generated at: {now}")
    return "\n".join(lines)


def send_email(
    smtp_host: str,
    smtp_port: int,
    username: str,
    password: str,
    from_addr: str,
    recipients: list[str],
    subject: str,
    body: str,
) -> None:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = ", ".join(recipients)
    msg.set_content(body)

    context = ssl.create_default_context()
    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context) as server:
            server.login(username, password)
            server.sendmail(from_addr, recipients, msg.as_string())
    else:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls(context=context)
            server.login(username, password)
            server.sendmail(from_addr, recipients, msg.as_string())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Send reminder emails for overdue Jira tickets")
    parser.add_argument("--project", default=get_env("JIRA_PROJECT_KEY", "MSCN"), help="Jira project key")
    parser.add_argument("--jql", default=None, help="Optional custom JQL query")
    parser.add_argument("--to", default=get_env("SMTP_TO", ""), help="Comma-separated recipient email addresses")
    parser.add_argument("--from", dest="from_addr", default=get_env("SMTP_FROM", ""), help="Sender email address")
    parser.add_argument("--subject", default=get_env("MAIL_SUBJECT", "Reminder: Overdue Jira Tickets"), help="Email subject")
    parser.add_argument("--smtp-host", default=get_env("SMTP_HOST", ""), help="SMTP server host")
    parser.add_argument("--smtp-port", type=int, default=int(get_env("SMTP_PORT", "587") or 587), help="SMTP server port")
    parser.add_argument("--smtp-username", default=get_env("SMTP_USERNAME", ""), help="SMTP username")
    parser.add_argument("--smtp-password", default=get_env("SMTP_PASSWORD", ""), help="SMTP password")
    parser.add_argument("--jira-url", default=get_env("JIRA_BASE_URL", ""), help="Jira base URL")
    parser.add_argument("--jira-email", default=get_env("JIRA_EMAIL", ""), help="Jira account email")
    parser.add_argument("--jira-token", default=get_env("JIRA_API_TOKEN", ""), help="Jira API token")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    recipients = parse_recipients(args.to)
    if not recipients:
        raise SystemExit("请提供收件人地址，使用 --to 或设置 SMTP_TO")
    if not args.smtp_host:
        raise SystemExit("请提供 SMTP 服务地址，使用 --smtp-host 或设置 SMTP_HOST")
    if not args.from_addr:
        raise SystemExit("请提供发件人地址，使用 --from 或设置 SMTP_FROM")
    if not args.jira_url:
        raise SystemExit("请提供 Jira 地址，使用 --jira-url 或设置 JIRA_BASE_URL")
    if not args.jira_email or not args.jira_token:
        raise SystemExit("请提供 Jira 认证信息，使用 --jira-email/--jira-token 或设置 JIRA_EMAIL/JIRA_API_TOKEN")

    issues = fetch_overdue_issues(
        base_url=args.jira_url,
        email=args.jira_email,
        api_token=args.jira_token,
        project_key=args.project,
        jql=args.jql,
    )

    body = build_email_body(args.project, issues)
    if issues:
        send_email(
            smtp_host=args.smtp_host,
            smtp_port=args.smtp_port,
            username=args.smtp_username or args.from_addr,
            password=args.smtp_password,
            from_addr=args.from_addr,
            recipients=recipients,
            subject=args.subject,
            body=body,
        )
        print(f"已向 {len(recipients)} 位收件人发送提醒邮件，共 {len(issues)} 张 overdue ticket")
    else:
        print("没有找到 overdue Jira ticket，不发送邮件")


if __name__ == "__main__":
    main()
