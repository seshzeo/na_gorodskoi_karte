# Trust Engine v1

Trust estimates the probability that a point's claim is true given available votes; it is a heuristic, not a calibrated probability. No votes means 50% (unknown), not confirmation. A symmetric Beta(1,1) prior is updated with fractional evidence: T=(1+P)/(2+P+N), where P and N are sums of 2^(-age/half_life) for positive and negative votes. Age is measured from the last change of vote, in seconds; future timestamps are clamped to age zero. Half-life is 2 hours for events and 30 days for permanent places. These are initial tunable assumptions, not empirically validated constants. Old evidence decays toward the prior. Count is raw current votes; effective_votes is the sum of weights.

GET /api/v1/points/{id}/trust returns probability, positive_weight, negative_weight, vote_count, effective_votes and my_vote. PUT /api/v1/points/{id}/vote accepts {"value":1} or {"value":-1}; DELETE removes the browser's vote. Repeating the same vote does not refresh its timestamp; changing it does. Archived points are not accessible. A random HttpOnly SameSite=Lax cookie identifies a browser; only its SHA-256 digest is stored. Secure follows SESSION_COOKIE_SECURE. Votes are not tied to author names. Clearing cookies creates a new identity; this is not Sybil resistance. Concurrent first votes before cookie establishment can create separate identities. Application-level token rate limiting and moderator-facing anomaly review are implemented, but neither establishes real-world identity or prevents Sybil attacks. Trusted-proxy-aware edge rate limiting, identity verification and empirical calibration remain future work; deploy edge rate limiting before public launch. The API reads all votes for a point, so aggregate in SQL or cache for high volume. Use same-origin API or configure credentialed requests and CORS for separate origins. Votes are not automatically moderated or used to hide points. Migration 0008 adds point_votes; run alembic upgrade head using the project's normal deployment procedure. Downgrade drops votes.

## Anti-abuse v1

Vote writes and removals share a database-backed fixed-window limit of 20 actions per minute per browser token. The atomic upsert works across workers; a rejected action returns 429 with Retry-After. The counter and vote mutation commit together. This does not prevent cookie rotation, distributed attacks or coordinated voting. Before public launch configure trusted-proxy-aware edge IP rate limiting and monitoring; never trust arbitrary X-Forwarded-For. The frontend proxy may see only the outer reverse proxy address. Expired rate-limit rows should be periodically deleted (e.g. window_start older than one day); no cleanup job is installed yet.

## Moderator anomaly review (v1)

GET /api/v1/moderator/vote-anomalies?limit=100 requires a moderator session.
It lists active points with at least 10 current votes in the last 10 minutes
and at least 90% agreement in either direction. The response includes counts,
agreement and direction. This is a review signal only: legitimate crowds can
produce the same pattern. No votes are removed, downweighted or hidden.
The query uses current vote timestamps, not an immutable event history:
withdrawals and earlier vote changes are not visible. A new cookie can still
create a new identity, and distributed or slower attacks can evade this rule.
Do not interpret the absence of a signal as proof of authenticity. Review
thresholds against real traffic before enabling any automated action.

## Vote action journal and cross-point review

Migration 0010 adds vote_events. Accepted PUT and DELETE actions with a valid
browser token are recorded in the same transaction as the vote and rate limit.
A NULL value denotes a removal request. Repeated actions are recorded too;
this is an action log, not a count of distinct vote changes. Rejected actions
and requests without a token are not recorded. No IP addresses or raw tokens
are stored. The hash is a pseudonymous identifier, not a verified person.
Point deletion cascades to its events; this is not a tamper-proof audit log.

GET /api/v1/moderator/voter-activity?limit=100 lists token hashes that acted on
at least 10 distinct points in the last 10 minutes, with action and point counts.
Moderator authentication is required. This is a review signal only; normal
active users can trigger it. It cannot identify multiple tokens belonging to
one person or establish coordination. No automatic penalties are applied.
Before production, define retention and access policies, schedule cleanup of
old events and rate-limit rows, and calibrate thresholds against real traffic.

## Evidence quality diagnostics (v1)

GET /api/v1/points/{id}/evidence-quality returns descriptive diagnostics for
the current votes. It reports raw vote_count, average freshness_weight,
temporal_effective_sample_size and its ratio to raw vote_count. The effective
sample size is Kish's weighted-sample statistic: (sum(w)^2 / sum(w^2)).
Its ratio describes concentration caused by the age weights only; it is not
a count of independent people and does not establish voter independence.

The endpoint uses the same initial half-lives as Trust: 2 hours for events and
30 days for permanent places. Future timestamps are clamped to age zero, as
in Trust. independence_status is always "unverified" because browser cookies
are rotatable pseudonymous tokens. These diagnostics do not modify Trust,
votes, visibility or moderation state. Do not feed the effective sample size
back into the Beta-style probability as an extra multiplier: that would
double-count temporal weighting already present in positive_weight and
negative_weight. Any future independence model needs separate evidence and
validation against real-world data.
