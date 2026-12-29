# Community tool library

These are the values used with the [master prompt](backend-design-prompt.md). The generated proposal was condensed from a fresh run and edited to clarify retry ordering and permissions.

```text
PRODUCT_IDEA = A neighborhood library lends physical tools to members.
USERS_AND_ROLES = Members browse available copies and view their own loans. Staff check tools out and record returns.
CORE_WORKFLOWS = Find a copy, lend it to a member, show active loans and return the copy.
SCALE = One location, 500 members and 200 physical copies.
CONSTRAINTS = Low operating cost, no payments, one active loan per copy.
EXISTING_STACK = None specified.
```

The library serves one location, 500 members and 200 physical tool copies. Members browse available copies and view their own loans. Staff manage checkout and returns. Each copy may have only one active loan, and payments are excluded. **Assumptions** include staff-managed accounts, individually labeled copies, a provisional 14-day lending period and an internet-connected browser interface. Reservations, renewals and overdue notifications are outside the initial scope. No conflicting requirements were identified.

## 1. Tech stack

| Layer | Recommendation | Reason |
|---|---|---|
| Runtime | Python 3.13 | Mature ecosystem and straightforward maintenance |
| Framework | Django 5.2 LTS with Django REST Framework | Built-in authentication, administration, ORM, validation and REST support |
| Storage | PostgreSQL 17 | Transactions, foreign keys, row locking and conditional unique indexes |
| Application server | Gunicorn | Runs the Django application in production |
| Hosting | Single small Linux VPS | Predictable costs and sufficient capacity for the proposed scale |
| Reverse proxy | Caddy | HTTPS termination and request forwarding |
| Backup storage | External object storage | Protects backups against failure of the primary VPS |

Use one application with accounts, catalog and lending modules. Shared API validation and audit logging keep the rules consistent. A single VPS reduces costs but creates a single point of failure.

## 2. Database schema

Use PostgreSQL with Django ORM migrations. Store timestamps in UTC and display them in the library's configured timezone. All fields are required unless marked `?`. `PK` means primary key, `FK` means foreign key and `UQ` means unique.

| Entity | Typed fields | Constraints and indexes |
|---|---|---|
| `users` | `id UUID PK`, `username VARCHAR(100) UQ`, `password_hash VARCHAR(255)`, `role VARCHAR(10)`, `is_active BOOLEAN`, `created_at TIMESTAMPTZ` | Role restricted to `member` or `staff`. Unique username index supports login |
| `tools` | `id UUID PK`, `name VARCHAR(150)`, `description TEXT?`, `category VARCHAR(80)?`, `created_at TIMESTAMPTZ` | Index on `name` for catalog sorting |
| `copies` | `id UUID PK`, `tool_id UUID FK → tools.id`, `asset_tag VARCHAR(40) UQ`, `condition VARCHAR(20)`, `created_at TIMESTAMPTZ` | Condition restricted to `serviceable`, `maintenance` or `retired`. Index on `(tool_id, condition)` |
| `loans` | `id UUID PK`, `copy_id UUID FK → copies.id`, `member_id UUID FK → users.id`, `checked_out_by UUID FK → users.id`, `checked_out_at TIMESTAMPTZ`, `due_at TIMESTAMPTZ`, `returned_at TIMESTAMPTZ?`, `returned_by UUID? FK → users.id`, `request_id UUID UQ` | Unique active loan per copy. Index on `(member_id, returned_at)` for member loans. Partial index on `due_at` for active loans |
| `audit_events` | `id UUID PK`, `actor_id UUID FK → users.id`, `action VARCHAR(40)`, `loan_id UUID FK → loans.id`, `occurred_at TIMESTAMPTZ` | Index on `(loan_id, occurred_at)` for investigating loan activity |
| `sessions` | `session_key VARCHAR(40) PK`, `session_data TEXT`, `expire_date TIMESTAMPTZ` | Framework-managed session storage. Index on `expire_date` for cleanup |

Django stores group membership and permissions in its own authorization tables. The Administrators group holds the custom permission `accounts.grant_staff_access`. The library role `staff` alone grants neither that permission nor Django admin access.

One tool has many copies. A member can have several loans. Each loan links to one copy and may have several audit events. A copy is available when its condition is `serviceable` and it has no loan with a null `returned_at`. Availability should be calculated from these records to avoid inconsistent status fields.

Enforce a PostgreSQL partial unique index on `loans.copy_id` where `returned_at IS NULL`. This provides the final database guarantee against simultaneous checkout of the same copy. Additional database checks require `due_at` to be later than `checked_out_at`, and `returned_at` and `returned_by` to be either both present or both absent. A return cannot precede checkout.

- Checkout locks the copy in a transaction. First check the request ID. Replay the stored loan only for the same staff account, member and copy. Reject conflicting reuse with `409`. For a new ID, verify the active member and availability, then insert the loan and audit event together.
- A return locks the copy then the specified loan in one transaction. Record the return time, staff ID and audit event only once. Retrying an old return cannot affect a newer loan.
- Roll back failed writes. After a uniqueness race, recheck the request ID before reporting a conflict. Use a fresh ID for each new checkout and retry uncertain outcomes with the original ID.

Deactivate member and staff accounts and retire physical copies instead of deleting referenced records. Restrict deletion of records referenced by loans or audit events. Retain loan history and audit events for a provisional two years after return, subject to the library's retention policy. Purge expired sessions daily.

## 3. API endpoints

Expose a versioned JSON REST API under `/api/v1`. All endpoints require authentication except login and the endpoint used to obtain an initial CSRF token.

| Method and path | Caller | Inputs and validation | Success | Likely errors |
|---|---|---|---|---|
| `GET /auth/csrf` | Public | None | `200` CSRF token and cookie | `429` |
| `POST /auth/login` | Public | Username, password and CSRF token. Account must be active | `200` session cookie and role | `400`, `401`, `403`, `429` |
| `POST /auth/logout` | Authenticated | Valid session and CSRF token | `204` session revoked | `401`, `403` |
| `GET /copies` | Member, staff | Optional `q`, `is_available` (true or false), `page`. Validate search length and positive page number. Omit the filter to include both states | `200` paginated copies with tool details and availability | `400`, `401`, `403` |
| `GET /members` | Staff | Exact username lookup through `username` | `200` matching member ID and active status, or empty list | `400`, `401`, `403` |
| `POST /loans` | Staff | `copy_id`, `member_id`, `request_id` as UUIDs. Validate member role, account status and copy availability | `201` created loan or `200` identical retry | `400`, `401`, `403`, `404`, `409`, `422` |
| `GET /me/loans` | Member | Optional `status=active\|returned\|all`, default `active`. Optional page | `200` caller's paginated loans | `400`, `401`, `403` |
| `GET /loans` | Staff | Optional `member_id`, `asset_tag`, `status`, `page`. Default status `active` | `200` paginated matching loans | `400`, `401`, `403` |
| `POST /loans/{loan_id}/return` | Staff | Existing loan UUID. No request body required | `200` completed loan, including repeat requests | `400`, `401`, `403`, `404`, `409` |

Use a default page size of 25 and a maximum of 100. All state-changing requests require CSRF protection.

Example staff checkout with session and CSRF headers omitted. The server sets the due date and derives status from the return time.

- `POST /api/v1/loans` with `{"copy_id": "10000000-0000-4000-8000-000000000001", "member_id": "20000000-0000-4000-8000-000000000002", "request_id": "30000000-0000-4000-8000-000000000003"}`
- `201 Created` with `{"id": "40000000-0000-4000-8000-000000000004", "copy_id": "10000000-0000-4000-8000-000000000001", "member_id": "20000000-0000-4000-8000-000000000002", "asset_tag": "DRILL-007", "tool_name": "Cordless Drill", "checked_out_at": "2026-05-01T10:00:00Z", "due_at": "2026-05-15T10:00:00Z", "returned_at": null, "status": "active"}`
- A competing checkout gets `409 COPY_ALREADY_ON_LOAN`. Temporary database outages return `503`.

## 4. Authentication and authorization

- Staff verify membership and create member accounts only. Use Django password hashing and require a password change after temporary credentials.
- To grant staff access, the server requires an active staff account with Django admin access (`is_staff`) and `accounts.grant_staff_access`. Assign that permission only through the Administrators group. Ordinary staff cannot change roles, groups or privileges.
- Rotate the database session on login. Use Secure, HttpOnly, SameSite=Lax cookies over HTTPS. Expire after 30 idle minutes or eight hours total. Revoke on logout, password reset, deactivation or role change.
- Check account status and permissions on every protected request. Derive member ownership from the session to prevent access to another member's loans. Require staff privileges for member lookup and lending. Return `401` for missing authentication and `403` for permission or CSRF failures.
- Rate-limit login, use generic errors, validate fields and filters, and use the Django ORM with a least-privilege database account.

## 5. Deployment notes

| Area | Proposed approach |
|---|---|
| Environments | Use fictional local data, isolated temporary staging and a production VPS. |
| Settings | Keep loan duration, session limits, pagination, timezone and allowed hosts in `config.yaml`. Disable production debugging. |
| Secrets | Supply Django signing keys, database URLs and backup credentials via environment variables. Separate runtime, migration and backup privileges. Fail startup safely if required secrets are missing. |
| Release | Test races, retries and permissions on PostgreSQL. Verify migrations in staging, back up production, apply compatible migrations, restart Gunicorn and smoke-test checkout and return. |
| Health | Restrict `/health/live` and `/health/ready` to trusted monitors. Check the process for liveness and database connectivity and schema for readiness. |
| Monitoring | Log request IDs, route templates, latency and status without personal data or credentials. Alert on failures, login spikes, low disk space and missing backups. |
| Recovery | Encrypt off-site backups every six hours. Keep keys separately, retain six-hourly copies seven days and daily copies 30 days. Test restores monthly and verify loan uniqueness. |
| Rollback | Restore the previous compatible release and configuration. Defer destructive migrations. For corruption, suspend writes, preserve the damaged database and validate a separate restore before switching. |
