# Security: how secrets are kept out of this repo

- **No secrets in code.** Webhook URLs, tokens, push-notification endpoints and hostnames are read from
  environment variables (`GROK_AUTOMATION_WEBHOOK_URL`, `GROK_AUTOMATION_TOKEN`, `WAKE_WEBHOOK_URL`,
  `USAGE_GUARD_NOTIFY_CMD`, `NOTIFY_CMD`). On a real server they live in a private `EnvironmentFile`
  readable only by the service user.
- **No data.** Examples are fake. No real permit rows, people, companies, agencies or request numbers.
- **No infrastructure details.** No addresses, hostnames, usernames or network-topology notes.
- **Before every public push:** run a secret scanner over the files and the full git history, plus a text
  search for IP addresses, e-mail addresses, hostnames and the names of internal services.
- **If a secret ever lands in a commit,** rotate it first, then rewrite history; deleting the file is not enough.
