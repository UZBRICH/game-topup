# Operations readiness runbook

This runbook is for the preview deployment and the later production-readiness review. It does not assert that backups, alerts, or a recovery-time objective are already configured.

## Health checks

- `GET /health` is a lightweight process liveness check.
- `GET /health/ready` executes `SELECT 1` through the application database session. A successful response confirms that the app can reach the configured database at that moment.
- A healthy endpoint does not prove that migrations, backups, payment providers, suppliers, or end-to-end order fulfilment are ready.

## Render monitoring checklist

Before a public commercial launch, an adult owner/operator should:

1. Confirm the production service and database are in the intended Render workspace.
2. Review deploy events and application logs after every release.
3. Configure available service/deploy notifications in the Render workspace.
4. Monitor repeated 5xx responses, database connection failures, failed migrations, Telegram webhook errors, authentication failures, and unusual operator activity.
5. Keep an incident log with timestamp, affected service, observed symptoms, action taken, and resolution.
6. Never paste environment-variable values, session cookies, bot tokens, or database URLs into tickets or chat.

## Database backup and restore checklist

Backup availability and retention depend on the actual Render database product and plan. Verify the live database configuration in the Render dashboard; do not assume that a particular backup schedule or point-in-time recovery feature is enabled.

Before enabling real transactions:

1. Record the database resource, plan, region, backup feature, retention window, and restore procedure.
2. Confirm who is authorized to create and restore backups.
3. Take a provider-supported backup before a schema migration or other high-risk change.
4. Restore a recent backup into a separate, isolated database. Never experiment with a restore over the live database.
5. Point a staging copy of the application at the restored database and run `alembic current`, the backend test suite, and basic account/order/support smoke checks.
6. Compare key table counts and verify that recent records are present without printing personal data.
7. Record the restore duration and any missing data. This is the only way to establish whether recovery objectives are realistic.
8. Repeat the restore exercise periodically and after material infrastructure changes.

## Release and rollback

- Keep schema changes additive where practical and verify both upgrade and downgrade paths in CI.
- Review the Render deployment status and logs after release.
- If the new release is unhealthy, use Render's supported rollback/redeploy workflow and verify the previous known-good version.
- Do not roll back database schema independently of application compatibility. Follow the migration's documented downgrade/forward-fix plan.

## Launch gate

The preview can remain online while these operational checks are prepared. Real payment capture, refunds, wallet cash-in, and supplier delivery must remain disabled until the responsible adult business owner has completed provider onboarding, credentials are stored securely, sandbox callbacks are verified, and a tested operational recovery plan exists.
