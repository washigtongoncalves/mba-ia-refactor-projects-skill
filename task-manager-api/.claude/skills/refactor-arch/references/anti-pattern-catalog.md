# Anti-pattern catalog (Phase 2)

## Contents

1. [Severity scale](#1-severity-scale)
2. [Sweeps](#2-sweeps)
3. [CRITICAL](#3-critical): AP01 to AP05
4. [HIGH](#4-high): AP06 to AP10
5. [MEDIUM](#5-medium): AP11 to AP15
6. [LOW](#6-low): AP16 to AP18
7. [Functional Bugs](#7-functional-bugs)
8. [What is not a finding](#8-what-is-not-a-finding)

## 1. Severity scale

- **CRITICAL:** serious architecture or security failure that prevents correct operation, exposes sensitive data or completely violates separation of responsibilities.
- **HIGH:** strong violation of MVC or SOLID principles that makes maintenance and testing much harder.
- **MEDIUM:** standardization problem, duplication or moderate performance bottleneck.
- **LOW:** readability improvement, poor names or magic numbers.

Each anti-pattern has a default severity. Change it only when the real consequence is clearly greater or smaller, and explain why in the Impact field. The deciding question is: what happens, and to whom, if nobody fixes it? Judge each finding on its own. If it only becomes serious combined with another one, keep the severity and mention the combination in Impact.

## 2. Sweeps

Go through the code once per sweep. Looking for everything at once lets the loud problems hide the quiet ones.

| Sweep | How to do it | Finds |
|---|---|---|
| **Inputs** | Follow each value coming from the client (body, path, query string, header) to where it is used | AP02, AP12 |
| **Routes** | For each endpoint, ask: who can call it? what does the response reveal? what happens on error? | AP04, AP05, AP14 |
| **Secrets** | Search for passwords, keys, tokens and connection strings in code, configuration, logs and responses | AP01, AP05, AP10 |
| **Responsibilities** | For each file, list what it does: HTTP, rules, database, formatting, external effects | AP03, AP06, AP07 |
| **State** | Search for module variables, statics and singletons that change after startup | AP08 |
| **Writes** | For each operation that writes more than once, ask what is left behind if it fails midway | AP09, Functional Bugs |
| **Loops** | For each loop, check whether the body runs a query or external call, including through lazy-loaded relationships | AP11 |
| **Repetition** | Compare similar routes with each other, such as create and update, and look for the same calculation in several places | AP12, AP13 |
| **Versions** | Compare the language and library versions with the calls in use | AP15 |
| **Leftovers** | Look for unused imports, functions, constants and parameters, obscure names and loose numbers | AP16, AP17, AP18 |
| **Rules** | Redo the math of each business rule with extreme cases | Functional Bugs |

**Before recording a finding, try to prove it wrong.** Most errors in an audit are true problems with an exaggerated consequence:

| What you are about to write | What to check first |
|---|---|
| The value reaches the database, the shell or the page untreated | What the framework or component does by default in the installed version: escaping, sanitizing, converting or validating the type. Judge each input type separately, because a date field may be safe where a text field is not |
| It cannot be tested, it can only be tested over HTTP | Existing tests, dependencies already injected, and parts of the rule already extracted or that are pure calculation |
| The operation deletes, blocks, fails or writes wrong data | The path to the end, including foreign keys, nullable columns, unique constraints and later steps, such as an approval |
| Never, always, every, only, nowhere | A search over the whole project that supports the word. Otherwise, use a smaller claim |
| A number of files or occurrences | The search that produced it, without matches that only look similar |

When the answer depends on a library, look for it in the installed dependency, then in the official documentation or source of the locked version. If neither is available, what you remember about the library is a suspicion:
- **Only a detail depends on it:** keep the finding, say what needs confirmation, and set the severity without that detail.
- **The whole finding depends on it:** do not record it, at any severity. Mention it as a point to confirm in the Description of a related finding, because a false finding costs more than a late one.

## 3. CRITICAL

### AP01. Hardcoded credentials and secrets

**Signals:**
- a literal assigned to a name such as `password`, `secret`, `key`, `token`, `pwd` or its equivalent in another language
- a connection string with user and password
- a real default value when reading the environment, such as `env("SECRET", "actual-value")`
- a key in a provider format, such as `sk_live_` or `AKIA`, or a `BEGIN PRIVATE KEY` block
- a versioned `.env` file with real values

**Confirm:** what the value opens and where it is used. A value equal to the user name, or one that only a local or test environment reads, is probably a placeholder. Cite it, say what suggests that, and do not let it raise the severity.
**Severity:** CRITICAL when the value signs tokens or opens a real service. HIGH or MEDIUM when nothing shows it in use.
**Why it matters:** whoever reads the repository gains the access, and the secret stays in the history even after being deleted.
**Recommendation:** read it from the environment in a configuration module, block production startup if it is missing, and rotate the exposed secret.

### AP02. SQL or command injection

**Signals:**
- SQL text built by concatenation, interpolation or formatting with a variable: `"... WHERE id = " + id`, `f"... {id}"`, `` `... ${id}` ``, `"... $id"`
- `raw`, `query` or `execute` methods receiving assembled text, including in `ORDER BY`, `LIMIT` and column names
- a client value in a shell call, `eval`, `include` or file path

**Confirm:** the value comes from the client without a guaranteed type conversion. If a framework already converts it to an integer, the injection is not exploitable there, but the query follows the same fragile pattern. Cite it in the same finding, with that caveat.
**Why it matters:** the client can read, change or delete any data, and even log in without a password.
**Recommendation:** parameterized queries, and an allowlist for column names and sorting.

### AP03. God Class or God File

**Signals:**
- one file or class handles three or more of these: routes, business rules, SQL, table creation, formatting, external integration
- one file gathers several unrelated domains
- broad names such as `Manager`, `Helper`, `Utils`, `Main` or `Core` with many responsibilities

**Severity:** CRITICAL when it combines routing, rules and database. HIGH when it gathers several domains but stays within a single layer.
**Why it matters:** nothing can be tested in isolation, and every change goes through the same place.
**Recommendation:** split by layer and by domain, leaving only the assembly in the entry point.

### AP04. Sensitive operation without access control

Classify each endpoint by what it does:
- **Public:** comes before the credential (login, sign-up), reports service status, shows visitors a catalog without personal data, or is the purchase or request a visitor makes without an account.
- **Authenticated:** handles the user's own data or a work resource shared by the team, such as its customer records when every account belongs to the team.
- **Administrator:** gathers financial data of several people or personal data of several users, manages users, permissions or catalog, or decides the progress of an operation.

**Signals:**
- an Authenticated or Administrator endpoint without a credential check
- a route that executes received SQL, deletes data in bulk or changes configuration
- a token that is predictable, unsigned, or issued and never checked
- identity, role, or company in a multi-tenant system, read from the body, URL or header without comparing it to what the authenticated user may access
- a public sign-up that accepts the role or privilege field

**Severity:** CRITICAL. HIGH when authentication exists but a permission check of limited reach is missing. Reaching another company's data by changing an identifier is not limited reach.
**Why it matters:** anyone who can reach the server can perform the operation.
**Recommendation:** authentication and authorization middleware per level. If the project has login, a signed token with expiration. If it has no login, or has login but no roles, the Administrator routes use an administrator token read from the environment.

### AP05. Poorly protected passwords or exposed sensitive data

**Signals:**
- a password stored in plain text, with reversible encoding, with a fast hash (`md5`, `sha1`, plain `sha256`) or with a homemade algorithm
- a response that returns a password, hash, internal token, secret or internal path, including on diagnostic routes
- serialization of every entity field, without a list of what may be exposed
- a log containing a password, card number, identity document or token
- a default password assigned when the client does not provide one

**Why it matters:** one leaked response, log or database copy becomes access to the accounts.
**Recommendation:** a hash designed for passwords (Argon2, bcrypt, scrypt or PBKDF2), using what the project or the language already offers, an explicit list of response fields and masking in logs.

## 4. HIGH

### AP06. Business rules or SQL in the wrong place

**Signals:**
- a controller, handler or route with calculations, business decisions, status changes or SQL
- a route function that validates, queries, calculates, writes and formats in sequence
- a model that knows about requests, responses or HTTP status codes
- a rule written in the route while the model already has an unused method for it

**Why it matters:** the rule can only be tested through the HTTP interface and ends up copied into other routes.
**Recommendation:** move rules and data to Models, keep the flow in Controllers and the HTTP format in Views or Routes.

### AP07. Tight coupling without dependency injection

**Signals:**
- a class that creates its own connection, HTTP client or service in the constructor or inside a method
- rule modules that import the concrete connection directly
- an external effect, such as email or billing, called in the middle of a rule
- circular dependencies between modules

**Why it matters:** it cannot be tested without a real database or service, nor can the implementation be swapped.
**Recommendation:** receive dependencies by parameter or constructor and assemble them in the entry point.

### AP08. Mutable global state

**Signals:**
- a module or static variable changed during requests: `global x`, `let cache = {}`, `static $items`
- a single connection shared between threads or concurrent requests
- a cache without a limit, without expiration or that is never read
- current user data kept in a shared variable

**Confirm:** constants, configuration read once and a connection pool managed by the library are not this problem.
**Severity:** HIGH, even when the current effect is small, because every new feature can start depending on that state.
**Why it matters:** one request interferes with another, and the failure only shows up under concurrent use.
**Recommendation:** per-request state, a connection managed by the framework or a factory, and explicit dependencies.

### AP09. Multi-step operation without a transaction

**Signals:**
- two or more writes that only make sense together, without `BEGIN`, `transaction`, `atomic` or equivalent
- a check and a write done separately, without protection against another request in between
- a permanent write before a step that can still fail
- a `commit` in each helper function called by the same operation

**Why it matters:** a failure midway leaves half-written data, with no record of what is missing.
**Recommendation:** one transaction per business operation, with rollback on error.

### AP10. Insecure default configuration

**Signals:**
- debug mode turned on in the code or by default
- a development server listening on every network interface (`0.0.0.0`)
- CORS open to any origin in an API with private data
- TLS verification turned off
- address, port, database path or environment fixed in the code

**Severity:** HIGH. CRITICAL when debugging allows remote code execution. MEDIUM when they are only non-sensitive values fixed in the code.
**Why it matters:** the application starts vulnerable when nobody configures anything, which is the most common situation.
**Recommendation:** a configuration module with safe defaults, adjusted through the environment.

## 5. MEDIUM

### AP11. N+1 queries

**Signals:**
- an SQL or ORM query inside a loop, `map`, `forEach` or comprehension
- access to a lazy-loaded relationship inside a loop
- a function called in the loop that queries the database internally
- a series of separate counts that a single grouped query would solve

**Why it matters:** the number of queries grows with the data. Give the math in Impact, such as `1 + N + N×M`.
**Recommendation:** `JOIN`, eager loading or a batch lookup with `IN`.

### AP12. Missing or inconsistent input validation

**Signals:**
- a field used without checking presence, type, range or size
- a comparison or conversion that throws on an unexpected type and becomes a 500 error
- an update with fewer rules than the creation of the same resource
- a quantity, amount or date without limits, accepting negative or zero
- a reference to another record without checking that it exists

**Severity:** MEDIUM. HIGH when invalid input brings the process down or corrupts data.
**Why it matters:** invalid data enters the database or shows up as a server failure.
**Recommendation:** validation at the boundary, with the same rules for create and update, and a 400 response.

### AP13. Duplicated code or rules

**Signals:**
- the same query, response building or validation block in two or more places
- the same rule calculated in different files, identical or with small differences
- a repeated list of allowed values

**Confirm:** count the copies and compare them. If they have already diverged, say where, because that proves the risk.
**Why it matters:** a fix made in one copy does not reach the others.
**Recommendation:** a single function in the Model or a shared serializer.

### AP14. Inadequate middleware and error handling

**Signals:**
- the same `try/catch` repeated in every route, without central handling
- a generic catch that hides the cause: `except:`, `catch {}`, PHP's `@`
- an error received in a callback or return value and ignored
- a response that returns the internal exception message to the client
- success returned even when the operation failed
- authentication, logging or CORS copied into each route instead of a middleware
- debug output, such as `print` or `console.log`, in place of leveled logging

**Why it matters:** failures vanish without a trace or reveal internal details, and each route answers differently.
**Recommendation:** central error middleware, generic messages for the client and details only in the log.

### AP15. Deprecated APIs and outdated dependencies

**How to detect:**
1. Note the version of the language and libraries.
2. Look for the calls in the table that apply to this stack.
3. The table gives examples, not the full list. For other calls, what you know about the library's change history tells you where to look, but it does not prove the deprecation. Confirm it as section 2 describes: a deprecation notice in the installed dependency, then the official documentation or source of the locked version.
4. Check the deprecation notices recorded in the lockfile, when there is one, and report them only if they affect a direct dependency or point to a known vulnerability.
5. State since when the API is deprecated, its modern equivalent and how many times it appears. If the deprecation is confirmed and only a detail is not, such as the version it started in, say what needs confirmation. If the deprecation itself is not confirmed, do not record it.

| Stack | Deprecated API | Modern equivalent |
|---|---|---|
| Python | `datetime.utcnow()` (3.12) | `datetime.now(timezone.utc)` |
| Python | `imp`, `distutils`, `asyncore` (removed in 3.12), `cgi` (removed in 3.13) | `importlib`, `setuptools`, `asyncio`, third-party library |
| SQLAlchemy | `Query.get()` (legacy in 2.0) | `Session.get()` |
| Flask | `before_first_request`, `FLASK_ENV` (removed in 2.3) | explicit startup, `FLASK_DEBUG` |
| Node.js | `new Buffer()` | `Buffer.from()`, `Buffer.alloc()` |
| Node.js | `url.parse()` | `new URL()` |
| Node.js | `crypto.createCipher()` (removed in 22) | `crypto.createCipheriv()` |
| Node.js | `request` package | native `fetch` |
| PHP | `utf8_encode()`, `utf8_decode()` (8.2) | `mb_convert_encoding()` |
| PHP | `strftime()` (8.1) | `date()`, `IntlDateFormatter` |
| PHP | `FILTER_SANITIZE_STRING` (8.1) | `htmlspecialchars()` on output |
| PHP | dynamic property and `"${var}"` (8.2), implicit nullable parameter (8.4) | declared property, `"{$var}"`, `?type` |
| Java | `new Integer()`, `new Double()` (9) | `Integer.valueOf()`, `Double.valueOf()` |
| Spring Security | `authorizeRequests`, `WebSecurityConfigurerAdapter` | `authorizeHttpRequests`, `SecurityFilterChain` bean |
| C# | `WebClient`, `BinaryFormatter` | `HttpClient`, `System.Text.Json` |
| Ruby | `URI.escape` (removed in 3.0) | `URI.encode_www_form_component` |
| Go | `io/ioutil` package (1.16) | `io` and `os` packages |

**Severity:** MEDIUM. HIGH when the API was already removed in the declared version or has a known security flaw.
**Why it matters:** the next language or library upgrade breaks the application.
**Recommendation:** switch to the equivalent, keeping the result the client receives, such as the date format.

## 6. LOW

### AP16. Names that do not communicate

**Signals:**
- a one- or two-letter variable outside a short loop
- an abbreviation that forces the reader back to the start of the function
- a numeric suffix, such as `data2`, or a generic name, such as `aux` and `tmp`
- a name that shadows a native function of the language or promises something other than what it does
- mixed languages for the same concept

**Why it matters:** each reader has to rediscover what the value means, and misreadings turn into bugs.
**Recommendation:** a name that says what the value represents in the business.

### AP17. Magic numbers and strings

**Signals:**
- a limit, percentage, deadline, size or code compared directly inside the rule
- a status or role written as text in several places
- a constant already defined but ignored by the code that should use it

**Severity:** LOW. If the repeated value already differs between places, treat it as AP13 or a Functional Bug.
**Why it matters:** nobody can tell where the value came from or whether every occurrence was updated.
**Recommendation:** a named constant or enumeration next to the rule that uses it.

### AP18. Dead code

**Signals:**
- an unused import, variable, parameter, constant, function or class
- a commented-out block or a condition that is never true
- a dependency declared and never imported

**Confirm:** search for the name across the whole project. Some frameworks call code by convention, reflection or configuration.
**Why it matters:** readers assume it works and spend effort maintaining something that never runs.
**Recommendation:** remove it or, if it was the correct implementation that nobody called, start using it.

## 7. Functional Bugs

An anti-pattern is a defect in how the code receives, organizes or protects data. A **Functional Bug** is a defect in what the business does with it: the code runs, answers with success and leaves a wrong result.

It only counts as a Functional Bug if the code itself shows the expected behavior, for example:
- a check that exists but can be bypassed
- the same calculation done correctly elsewhere
- a function, field or client message whose name promises something else

These are not evidence of a Functional Bug:
- a log message telling someone on the team to act
- a calculation used in the same way throughout the project, only because another convention would seem better
- a deletion that answers with success when the record is already gone, unless another deletion in the project answers differently. An update is another matter: it claims a change that did not happen

**Where to look:**

| Situation | Question |
|---|---|
| Limit checked item by item | Does the same item repeated in the list exceed the limit? |
| Update by identifier | Does it answer with success when the record does not exist? |
| Deleting a record with dependents | What is left pointing to it? |
| Totals, averages and percentages | Are cancelled, inactive or rejected records included? Is there a division by zero? |
| Status change | Can it leave a final status? Does it repeat an effect already applied? |
| Period and deadline | Is the last day included? Is the time zone the same on both sides? |
| Optional filter | Is zero or an empty value ignored by mistake? |
| Steps in sequence | What was already written when a later step is rejected? |
| Repeated operation | Can the same operation be done twice and count twice? |
| Result recorded as done | Is something marked as paid, sent or approved even though the step reported a failure? |

**Severity:** CRITICAL when it prevents the main operation or causes widespread financial loss. HIGH when it writes wrong data. MEDIUM when only the response is wrong.

**Do not confuse:** accepted invalid input is AP12. A failure midway through writes for lack of a transaction is AP09. If the same defect fits two categories, record it once, in the one that best describes the cause.

## 8. What is not a finding

- Style preference without consequence, such as quotes or import order.
- A simulated integration, such as a stub that stands in for a payment, email or messaging provider. The refactoring cannot connect a real provider, so listing it as a bug would leave a finding nobody can fix. Mention the simulation inside the finding it relates to, such as the magic value that decides the result or the coupling to the simulated service, and recommend isolating it behind a service with a name that makes the simulation obvious.
- A valid value handled in a way that looks wrong only under an assumption the project does not state, such as which time zone the client meant in a date or whether extra precision should be refused. Changing it would alter or refuse requests that work today. If it matters, mention it as a suggestion inside a related finding, without a fix.
- A limit the project does not define, such as a maximum duration, amount or length that no code, column, message or document mentions. Choosing one is a business decision, and enforcing it would refuse requests that work today. Mention it as a suggestion.
- A missing feature nobody promised, such as pagination. Mention it inside another finding only if it makes the problem worse.
- Absence of automated tests. Mention it in Impact when the architecture prevents them from existing.
- A framework convention that looks odd outside of it.
- A problem inside a third-party dependency, except for the version in use.
- An obvious sample value in `.env.example` or documentation.
