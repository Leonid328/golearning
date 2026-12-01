# Submission — telco-churn-mlops-synthetic-06

GitHub repository: https://github.com/Leonid328/telco-churn-mlops-synthetic-06

Created from template: https://github.com/mentorchita/telco-churn-mlops-synthetic-06

## Discord

GitHub Actions secret `DISCORD_WEBHOOK` is configured (Settings → Secrets and variables → Actions).

Replace the placeholder URL with a webhook from your Discord channel:
Server Settings → Integrations → Webhooks → New Webhook → copy URL → update the repository secret.

Pipeline job `Post deployment Discord notification` reads `secrets.DISCORD_WEBHOOK`.

## Lab 2 Break and Fix (CI on `develop`)

| Scenario | Break run | Fix commit |
|---|---|---|
| A AUC 0.99 | https://github.com/Leonid328/telco-churn-mlops-synthetic-06/actions/runs/46006533775 | restore `MIN_AUC = 0.82` |
| B missing import | https://github.com/Leonid328/telco-churn-mlops-synthetic-06/actions/runs/46007088483 | remove `import nonexistent_lib` |
| C tenure str | https://github.com/Leonid328/telco-churn-mlops-synthetic-06/actions/runs/46007329213 | restore `tenure` as int |

Screenshots (GitHub): https://github.com/Leonid328/telco-churn-mlops-synthetic-06/tree/develop/docs/screenshots

## Additional assignment — ecommerce CI/CD

Repository: https://github.com/Leonid328/ecommerce-support-cicd

- CI on push/PR: flake8, mypy, model precision/hit-rate gate
- Multi-stage Docker image tagged `sha-<gitsha>`, size gate < 500MB
- Staging job: health + `/predict` smoke tests
- Production job: GitHub Environment `production` with required reviewer (manual approval)
- Scheduled cron `0 6 * * *` daily drift check
