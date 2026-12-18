# ADR-0002: Authentication and sessions

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: DEC-002 blocks Stage 1. Personal app, multi-user data model, no sharing. Master prompt: ask about auth because it is blocking; Stage 0 still writes a recommendation.
- Decision drivers: server-side sessions, no tokens in `localStorage`, no paid identity vendor for a personal app, CSRF defense, password hashing with a maintained library.

## Options (sources checked 2026-12-18)

1. **Self-hosted email+password, server-side session, HttpOnly cookie** (proposed).
   - OWASP Session Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html — session id entropy, `Secure`, `HttpOnly`, `SameSite`, regenerate id at login, do not store session tokens in `localStorage`.
   - OWASP Top 10 current version 2025: https://owasp.org/www-project-top-ten/
   - FastAPI security tutorial documents password hashing with `pwdlib` and Argon2: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
   - pwdlib docs: https://frankie567.github.io/pwdlib/ and guide https://frankie567.github.io/pwdlib/guide/ — `PasswordHash.recommended()` uses Argon2; MIT; PyPI pwdlib 0.4.2: https://pypi.org/project/pwdlib/
   - Cookie session store in PostgreSQL (hashed session id), not a third-party IdP.

2. **JWT access tokens in the browser**. Rejected for the web UI: OWASP cheat sheet warns that tokens in `localStorage`/`sessionStorage` are readable by any script on the origin.

3. **Managed auth (Auth0, Clerk, Cognito, or similar)**. Rejected for Stage 1: paid/account dependency, data leaves the machine, DEC-001 production hosting is still open. Revisit only if the user requires SSO.

## Decision (PROPOSED)

- Registration and login with email + password.
- Passwords hashed with Argon2id via `pwdlib`.
- Session id: CSPRNG, stored hashed server-side, cookie `__Host-` or equivalent `Secure; HttpOnly; SameSite=Lax` (or Strict), CSRF token on cookie-authenticated mutations.
- Logout invalidates the server session.
- Authorization uses session `user_id` only.
- Tests create a second user in the test database to prove isolation. Public multi-user product features stay out of scope.
- Login rate limit.

## Consequences

Stage 1 implements auth without an external account. HTTPS is required before any non-local deployment so `Secure` cookies work.

## Security/privacy impact

Session theft and IDOR are the main risks. Mitigations: cookie flags, CSRF, server-side ACL, login throttling, audit of auth events without logging passwords.

## Cost/operations impact

No vendor fee. Operator must protect the session table and backups.

## Revisit conditions

User requires managed auth or passkeys; threat model finds session store insufficient.
