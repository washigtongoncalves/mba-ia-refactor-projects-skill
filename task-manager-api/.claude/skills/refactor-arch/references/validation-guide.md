# Validation guide (Phase 3)

Goal: prove, by running it, that the application still works and that the findings were fixed. Starting without errors is not enough: the comparison of responses before and after is what reveals a broken contract.

## Contents

1. [Prepare the workspace](#1-prepare-the-workspace)
2. [Record the original behavior](#2-record-the-original-behavior)
3. [Compare after the refactoring](#3-compare-after-the-refactoring)
4. [Check production mode](#4-check-production-mode)
5. [Check what the responses do not show](#5-check-what-the-responses-do-not-show)
6. [Audit again](#6-audit-again)
7. [When something cannot be validated](#7-when-something-cannot-be-validated)
8. [Clean up](#8-clean-up)
9. [Final output](#9-final-output)

## 1. Prepare the workspace

Create a **new** temporary folder outside the project, with a command that generates a unique name, such as `mktemp -d`. A fixed name, such as `refactor-work`, may already belong to another run or to the user, and preparing or cleaning the tests there would destroy their files. Note the full path it returns and use it in every command, because a variable may not survive from one command to the next.

Keep in this folder:
- **`original/`**: a full copy of the project before any edit. It is used for the comparison and for going back if something goes wrong.
- the environments and dependencies installed for the tests
- the recorded responses

**Never use real data or real services.** Run with a temporary database, created by the application itself or copied from a local file. If the configuration points to a remote database or to an external service, such as payment, email or messaging, replace the address with a local one or do not run that part, and say so. Do not load the project's `.env` in the tests.

Use free ports and `127.0.0.1`. When the original has a fixed address, start one version at a time.

## 2. Record the original behavior

Before editing, start `original/` and write a list of requests that covers **every** endpoint:

| Kind | Examples |
|---|---|
| Success | Each route with valid data, including its optional parameters |
| Expected error | Missing field, nonexistent record, wrong credential, refused operation |
| Invalid input | Wrong type, empty body, malformed JSON, negative number, body that is not an object |
| Cases from the report | The input that demonstrates each finding about behavior: Functional Bugs, vulnerabilities and missing validation, in every route cited |
| Internal failures | Each error response written in the code for a database or service failure. Cause it in both versions without editing the code, for example with a trigger that aborts the write or by renaming a table in the temporary database |
| Outside the contract | Unknown route and method not allowed |

Search the original code for every error message and status it can return, and check that the list reaches each one. A message no request provokes is a message nobody will notice changing.

Run the list as a sequence from a clean database, because the effect of one request changes the next. Record for each one: status, content type and full body. If the process dies, record that, restart it and continue.

**Run the sequence twice** from the same initial state. What changes between the two runs, such as time, random identifiers or the order of a list without `ORDER BY`, is variation of the original and is ignored in the comparison. Ignore only the field that varies, not the whole response.

Use [scripts/http_contract.py](../scripts/http_contract.py), which only talks HTTP and works with any stack. Write the sequence once, as a JSON file in the temporary folder, so that exactly the same requests run before and after. The format is at the top of the script:

```
python3 <skill folder>/scripts/http_contract.py record requests.json http://127.0.0.1:<port> original-1.json
```

Internal failures need a prepared database, so record them as a second sequence. If Python 3 is not available, write an equivalent in a language of the machine.

## 3. Compare after the refactoring

Start the refactored project with the **original startup command**, without environment variables, and with a clean database. Record the same sequence and compare it with the two runs of the original:

```
python3 <skill folder>/scripts/http_contract.py compare original-1.json original-2.json refactored.json --allowed allowed.json
```

The script compares status, content type and body, field by field, and ignores what already varied. `allowed.json` gives the reason for each allowed difference, by request name. It exits with 1 while any difference has no reason.

Classify each difference:
- **Allowed:** fits a row of the table in [behavior-and-access.md](behavior-and-access.md#1-observable-contract). Write down which one.
- **Regression:** everything else. Fix the code and run the whole sequence again.

A reason names the row of the table, not the convenience of the change. Do not change the requests to make a difference disappear. Repeat until only allowed differences remain.

Test also the update path: start the refactored version on a copy of a database created by the original, and log in with an old password. The login works and the stored hash changes format.

## 4. Check production mode

With `APP_ENV=production` and a temporary database:

| Check | Expected |
|---|---|
| Start without the required secrets | Does not start, and the message names the missing variable |
| Start with the secrets and a new database | Starts, without debug and without demonstration users. Reference data that has no route to register it is there |
| Public route without credential | Works |
| Each sensitive route without credential | 401, or 403 if it accepts only `ADMIN_TOKEN` |
| Sensitive route with an invalid, altered or expired token | 401 |
| Another user's data with a regular user's token | 403 |
| Administrator route with a regular user's token | 403 |
| **Each** sensitive route with `ADMIN_TOKEN`, including the Authenticated ones | Works, except where the route needs to know the logged-in user |
| Sign-up or update asking for a privilege | 403 |

Go through **every** endpoint in the list from Phase 1, not a sample.

## 5. Check what the responses do not show

- **Partial writes:** cause a failure in the middle of each multi-step operation and check that nothing was stored.
- **Simultaneous requests:** send the same critical operation in parallel and check totals and limits.
- **Number of queries:** count them in the endpoints that had N+1 and confirm that the number does not grow with the data.
- **Logs:** search for passwords, tokens, card numbers and secrets after running the sequence.
- **Received SQL:** in a route that runs it, use a database with a known password in the old format and try to get it in every mode: direct read, alias, subquery, `UNION`, comparison in `WHERE`, and a list of guesses joined with `USING` and with `NATURAL JOIN`, also naming the schema. No query may return the password or tell a right guess from a wrong one.
- **Address:** in local mode, confirm that the application listens only on `127.0.0.1`, including when the framework's address variable asks for `0.0.0.0`.
- **Auxiliary commands:** run seeds and migrations with the original command.
- **Deprecation notices:** start with warnings turned on, when the language allows it.

## 6. Audit again

Read the final code and apply the catalog sweeps again, as in Phase 2. The code is new, and it may bring new problems.

Go through the report finding by finding. For each one, reopen every location cited and the recommendation, and mark it as fixed only when:
- every location was corrected, and the whole recommendation was carried out, not just its easiest part
- for a finding about behavior, the input described in its impact was sent to the final version and got the right answer
- the catalog signals of that anti-pattern no longer appear in the same resource, including in the routes the report did not cite

A finding fixed in part is a remaining finding. Cite where each fix is. Check also that no route, field or rule was lost, comparing with `original/`.

If something remains, fix it and validate again. Stop when there is nothing left to fix safely.

## 7. When something cannot be validated

If the original does not start, a tool is missing or permission was denied, continue with what is possible, and report clearly what was not tested and why. Use `✗` or `not verified` in the final output, never `✓`. An honest gap is useful, while a false check is dangerous.

If a regression cannot be solved, restore that part from `original/` and record a pending item. If the application does not work at the end, restore the whole project and say so.

## 8. Clean up

Stop only the processes you started, including build servers and watchers that a tool left running because of you. Delete the temporary folder created in this run, by its full path, and no other, even if another one looks like a leftover. There is one exception: if the project is not under version control, keep `original/`, tell the user where it is and that it contains the old secrets, because it is the only way back. Remove also from the project everything the tests created: databases, logs, caches, environments and installed dependencies that were not there before. Do not commit or push: the user reviews the changes first.

## 9. Final output

Print everything below inside a single code block, so that the tree and the lines keep their alignment:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<folder tree, with a short note on each file or folder>

## Findings
Fixed: <n> of <total> | Remaining: <n>
<list of what remains, with the reason, only if there is any>
Active only in production: <none, or the findings whose fix depends on APP_ENV=production>
Accepted exceptions: <none, or for example demonstration passwords, kept only in local mode>

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly (<n> of <n>)
  ✓ Zero anti-patterns remaining
================================
```

- The number of fixed plus remaining findings equals the report's total.
- `Zero anti-patterns remaining` only appears if the new audit confirmed it. Otherwise, replace the line with `✗ <n> anti-patterns remaining` and list them.
- After the block, in a few lines: the allowed differences in the responses, what was not verified, the secrets that need to be rotated, the new variables and credentials, such as `ADMIN_TOKEN`, and any change in the startup command.
- In the text, say how the user can check it: the startup command and one or two example requests.
