# Vote history retention

The vote action journal is separate from current votes and moderator audit logs.
It contains hashed browser tokens, point IDs, actions and timestamps. Treat it
as pseudonymous data, not anonymous identity information.

From the backend container, after taking an appropriate backup and checking the
retention policy:

```sh
python -m app.backend.cleanup_vote_history --days 30
python -m app.backend.cleanup_vote_history --days 30 --execute
```

The first command only counts eligible rows. The second permanently deletes
events older than the cutoff and expired rate-limit rows in one transaction.
It does not delete current votes or moderator audit logs. The default is 30
days; at least one day is required. This is a manual maintenance command, not
a scheduled job. Large tables may require batched deletion and operational
planning before execution.

Browser-token rate limits and review signals do not establish identity.
Clearing cookies or creating new tokens can bypass per-token limits. Do not
interpret a review signal as proof of abuse. Network-level controls require
a trusted proxy configuration and a privacy policy before deployment.
