# Behavior and access rules (Phase 3)

## Contents

1. [Observable contract](#1-observable-contract)
2. [Local and production modes](#2-local-and-production-modes)
3. [Access levels](#3-access-levels)
4. [Passwords, tokens and secrets](#4-passwords-tokens-and-secrets)
5. [Demonstration data](#5-demonstration-data)
6. [Functional Bugs and pending items](#6-functional-bugs-and-pending-items)
7. [Dependencies](#7-dependencies)
8. [Project documentation](#8-project-documentation)

## 1. Observable contract

Whoever already uses the application must not notice the refactoring. In local mode, preserve for every endpoint: route, method, status code, content type and response format, including field names, date formats, plain-text responses and messages. This includes the text and status of internal failures: if each step had its own message for a database error, centralizing the handling keeps each message.

Only these differences are allowed, and each one must be listed at the end:

| Allowed difference | Limit |
|---|---|
| Sensitive data leaves the response | Passwords, hashes, secrets, internal paths and internal error details. Other fields stay |
| Invalid input gets 400 | Only for input that used to cause a 500, crash the process or write invalid data, as defined below. For a reference to a nonexistent record, use the status the project already gives in that situation, such as 404 |
| Received SQL that changes data is refused | 400. Read queries keep working, without ever returning passwords or hashes |
| Effects of fixing SQL Injection | The malicious input stops working |
| Effects of fixing a Functional Bug | Only the response of the corrected case, including a message that described the defect. A failure the original ignored, answering as if it had worked, starts to get the project's error response |
| A route left open by mistake requires a credential | Only in a project that already protects its other sensitive routes, under the conditions in [section 2](#2-local-and-production-modes) |
| Login gains a token | Add a signed token, or replace a fake token with a signed one in the same field. Other fields stay |

Anything else is a regression, even when it looks like an improvement. Do not add pagination, wrap responses, rename fields or change status codes.

**What counts as invalid data.** The rule has to be evident, and these cases are:
- the same check already exists elsewhere in the project, such as in the create but not in the update, or in one resource but not in a similar one
- empty or blank text in a field the code treats as required
- a type the column, the calculation or the response cannot use, such as text in a weight
- zero or a negative number where the meaning rules it out, such as a quantity sold

Fix these completely, in every route that writes the field. Keeping them out of fear of breaking the contract leaves the finding open.

**A new restriction is a contract change.** A valid request that used to succeed keeps succeeding. Refusing a repeated operation with 409, for example, is a business rule the original does not have, and so are a uniqueness constraint that rejects accepted data, a required format for a free text field and a maximum value nobody defined. Mention it to the user as a suggestion instead of applying it. In the same way, a fix changes only the defect: parameterizing a search does not change how `%` behaves in it.

## 2. Local and production modes

`APP_ENV` selects the mode. The value `production`, in upper or lower case, turns production on. If it is absent, the mode is local. Any unrecognized value, such as `prod`, also means local, with a warning in the log naming the accepted values, because a typo here would silently leave the routes open. Always log the active mode at startup.

| | Local (default) | Production |
|---|---|---|
| Credential on routes that already required one | Required, as in the original | Required |
| Credential on sensitive routes the original left open | Not required. A warning in the log says so | Required |
| Address | Only `127.0.0.1`, even if a variable such as `HOST` or the framework's own address variable says otherwise | Configurable through the environment |
| Missing secret | Generate a random one at startup and warn in the log | Refuse to start and say which variable is missing |
| Debug | Off, unless turned on through the environment | Always off |
| Demonstration data | Created as in the original | Users with known passwords are not created. Reference data the application needs and has no route to register, such as a list of categories, is still created |

New protection starts in production, and existing protection is never removed. There is one case in between: a project that already enforces credentials and left out a route by mistake. If the other sensitive routes are protected and the code or the project's documentation shows this one should be too, the expected behavior is evident, as in a Functional Bug, and the fix applies in every mode. Without that evidence, protect the route only in production. In the report it is still an access control finding, and the final output says that the route now requires a credential in local mode too. Do not edit the documentation to match the defect. This keeps existing clients working while making the deployed version safe. The application must start with no environment variable at all.

If the runtime starts again on every request, as PHP does, a secret generated in memory would invalidate each token right away. Generate it once and keep it in a local file with restricted permissions, ignored by Git.

If the address is defined by the startup command and not by the code, as in PHP's built-in server or `flask run`, document the command with `127.0.0.1` and mention the change at the end.

Read the mode in the configuration module and pass it to whoever needs it. Checks for `APP_ENV` scattered through the code become impossible to audit.

## 3. Access levels

Classify every endpoint into one level:

| Level | When |
|---|---|
| **Public** | Comes before the credential (login, sign-up), reports service status, shows visitors a catalog without personal data, or is the purchase or request a visitor makes without an account |
| **Authenticated** | Handles the user's own data, a work resource shared by the team, including its deletion and activity reports, or internal lookup lists. When every account belongs to the team, with no public sign-up, the customer records the team works on are a shared work resource |
| **Administrator** | Gathers financial data of several people or personal data of several users, manages users, permissions, catalog or categories, or decides the progress of an operation, such as approving a request |

**Sensitive routes** are all those that are not Public. **Destructive administrative routes** give unrestricted power over the data, such as wiping the database or running received SQL.

Rules enforced only in production:
- **401** when a sensitive route receives no valid credential, and **403** when the credential does not have permission.
- **`ADMIN_TOKEN`**, read from the environment and sent as `Authorization: Bearer <token>`, works as an Administrator credential in any project. An administrator reaches every level, so it opens all the sensitive routes, including the Authenticated ones, and not only the Administrator routes. The exception is a route that needs to know which user is logged in, for example to record who created something: there it answers 403, because the token does not identify a user. It is off while the variable is not set. Since it is a new credential, mention it in the final output.
- **Destructive administrative routes** accept only `ADMIN_TOKEN`. Without it, they answer 403.
- **Projects without login:** sensitive routes accept only `ADMIN_TOKEN` and answer 403 without it. Do not create a login that did not exist.
- **Projects with login and no roles:** nothing in the code says which account is an administrator, so in production the Administrator routes accept only `ADMIN_TOKEN`, and a logged-in user gets 403. Do not invent roles or pick an account. In local mode, the login the route already required keeps being enough. State this in the report's recommendation and in the final output, because accounts that used these routes will need the token in production.
- **Own data:** a regular user reaches only their own records. Compare the identity in the token with the owner of the record, never with a value sent by the client. This includes creating records on behalf of someone.
- **Privileges:** public sign-up creates only regular users, and only an Administrator changes roles or activates and deactivates accounts. A request that tries to get a privilege is refused with 403, not silently accepted.
- **Existing roles:** a role that had no special behavior in the code does not gain any now.
- **Production startup requires** the secrets the project uses: the token signing key if there is login, and `ADMIN_TOKEN` if any route depends on it.

In local mode, routes the original left open answer without a credential, except a route left open by mistake as described in section 2. Do not reject a request because it carries a credential.

## 4. Passwords, tokens and secrets

**Password hash.** Use an algorithm designed for passwords, from the first source available: the framework or a dependency already installed, then the language's standard library. Examples: Werkzeug's `generate_password_hash`, Node's `crypto.scrypt`, PHP's `password_hash`, Django and Laravel's native hashers, ASP.NET Core's `PasswordHasher`.

**Existing passwords.** Real databases have old hashes or plain-text passwords. On login, recognize the old format, check it, and if it matches, store the new hash. Compare in constant time. Without this, every user loses access.

**Missing password.** If the original assigned a fixed default password when the client sent none, keep accepting the request and store an unusable random password.

**Token.** Signed and with expiration, carrying only the user's identifier. Read the role from the database on each request, so that a revoked privilege stops working. Use what is already installed, such as `itsdangerous` in Flask projects, or HMAC from the standard library.

**Secrets.** Read only by the configuration module. Never write them to logs, responses or error messages. In a payment or similar flow, do not log card numbers, not even partially, unless the original log is needed and shows at most the last four digits.

## 5. Demonstration data

Seeds usually bring users with known passwords, and those who test the project depend on them. In local mode, keep the same users and credentials, stored with the new hash. In production, do not create them.

These passwords remain visible in the seed file. Declare them at the end as an accepted exception. They do not count as a remaining anti-pattern or as a pending item, but they do appear on the `Accepted exceptions` line, so that the total does not hide them.

## 6. Functional Bugs and pending items

Fix a Functional Bug when the code itself shows the expected behavior. Do not invent a rule: a log message asking the team to do something, such as preparing a shipment, stays a message. If a valid request that used to succeed would now be refused, the evidence must be explicit, such as a message, a check in another path or the documentation. When the conclusion depends on an assumption, for example about which time zone the client meant, keep the behavior and mention it as a suggestion.

A **pending item** is a finding that was not fixed because there is no safe fix. The goal is zero. Before declaring one, look for a smaller fix that solves the problem without changing the contract, or one that takes effect only in production. If it really is necessary, explain what prevents the fix and what the user needs to decide.

## 7. Dependencies

- Update within the same major version, and update the lockfile with the project's package manager.
- Change a major version only when it eliminates a known vulnerability and the comparison before and after passes. If it does not pass, go back and record a pending item.
- Check vulnerabilities with the ecosystem's tool when available, such as `npm audit`, `pip-audit` or `composer audit`, before and after.
- Do not change the framework or the database, and do not introduce an ORM.
- Do not add a dependency for something the standard library or an installed package already does.
- The work is done when the direct dependencies are at the newest compatible version and no known vulnerability remains. An indirect package that is merely unmaintained, with no version of the direct dependency that drops it, is information for the user, not a remaining finding.
- Remove a dependency only after confirming nothing uses it, including through the framework.

## 8. Project documentation

Update the files the project already has and create what is missing:

- **`.env.example`:** every variable read by the configuration, with a comment and without real values. Make sure `.env` is ignored by Git. If the application does not load `.env` on its own, explain how to export the variables instead of adding a dependency.
- **README:** startup command, variables, the two modes, how to get a credential, and a table with method, route and access level of every endpoint.
- **Request examples**, such as `.http` files or collections: include the credential in sensitive routes, using a placeholder.

Write in the language of the existing documentation.
