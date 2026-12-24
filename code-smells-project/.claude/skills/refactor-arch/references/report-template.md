# Audit report template (Phase 2)

The report is read by a person deciding whether to authorize the refactoring, and then serves as the script for Phase 3. That is why the format is fixed: same order, same labels in English, content in the user's language.

## Template

````markdown
```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <project folder name>
Stack:   <language> + <framework>
Files:   <N> analyzed | ~<L> lines of code
Not read: <none, or what was left out and why>
```

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <Finding name>
File: <path>:<start>-<end>

Description: <what the code does wrong>

Impact: <concrete consequence for whoever uses or maintains the system>

Recommendation: <what to do>

### [HIGH] Functional Bug: <Finding name>
File: <path>:<line>, <other path>:<start>-<end>

Description: <what happens, and which excerpt shows the expected behavior>

Impact: <consequence>

Recommendation: <what to do>

```
================================
Total: <n> findings
================================
```

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
````

Print the report as Markdown text. Only the header and the total go inside code blocks, as shown, because outside of them Markdown turns the lines of `=` into titles and joins the header lines. The blank lines between the four fields exist for the same reason. The Phase 1 summary comes right before it, and the question is the last line of the response.

## Filling it in

**Files.** The same numbers as Phase 1: files opened and read, not files covered by a search. If some were not read, write `<N> analyzed of <M>`. Round only the lines, using `~`.

**File.** Path relative to the project root, with the exact lines of the problematic excerpt. Use `file:42` or `file:42-57`. Separate occurrences with commas and list them all, because whatever is missing here will be missed by the refactoring. If there are more than ten, cite the ten most important and give the total and a search that finds the others. Any count in the text must match the listed occurrences or that total. Point to the excerpt that has the problem, not to the whole function or file, unless the file itself is the problem, as in a God Class.

**Description.** Say what the code does, using the real names of functions and variables. The reader should recognize the excerpt without opening it. When citing several functions, make sure each statement is true for every one of them, or say what each one does.

**Impact.** Say what can happen, to whom and in which situation. When it helps, give an example input that triggers the problem.
- Good: `A booking with quantity -2 is accepted and generates credit for the guest.`
- Bad: `Hurts code quality.`

**Recommendation.** An action Phase 3 can carry out: where to move, what to extract, which API to switch to.

The user approves the refactoring based on this text, so recommend only what Phase 3 will really do. Its limits are:
- The API contract stays: no new required field, no new refusal of valid requests that work today, such as a maximum value, a format or a uniqueness rule the project does not define, no renamed field, no pagination. Data that is evidently invalid is refused with 400: the project already refuses it elsewhere, a required field is empty, the type cannot be used, or the number makes no sense, such as a negative quantity.
- New access control applies in production, and protection that already exists stays in every mode. The exception is a route left open by mistake in a project that already protects the others: it is fixed in every mode. A project without login does not gain one: its sensitive routes start to require an administrator token read from the environment. A project with login and no roles does not gain roles: its Administrator routes start to require that same token in production.
- Demonstration users stay in local mode, with a proper hash, and are not created in production.
- The framework, the database and its driver stay, and no ORM is added. Password hashing uses what the project or the language already has.

A bigger improvement outside these limits, such as a uniqueness rule or a login, can be mentioned as a suggestion for later, clearly separated from the fix.

**Secrets.** Replace passwords and any secret shorter than 16 characters with `***`. For longer ones, show at most the first four characters followed by `***`. The report is often saved and shared, and repeating the password in it creates one more leak.

## Ordering and grouping

1. CRITICAL, HIGH, MEDIUM and LOW, in that order.
2. Within the same severity, put first what has the greatest impact on architecture or security.
3. Occurrences with the same cause and the same fix form a single finding. Problems that need different fixes or deserve different severities stay separate, even on the same line. Grouping them under the highest severity inflates the smaller one.
4. Functional Bugs are listed by severity, with the `Functional Bug:` prefix, and count toward the total.

## Check before printing

- The number of `###` headings per severity equals the Summary, and the sum equals the Total.
- Every cited line was reopened and shows the described problem.
- No finding repeats another in different words.
- No unconfirmed suspicion is presented as a finding. Look through the draft for phrases that admit doubt, such as "to be confirmed", "as far as I know" or "depends on whether the library". If the harm in Impact only exists when that doubt is resolved one way, take the finding out and mention the point in a related one. Writing the doubt down does not make up for the finding being false.
- There is at least one architecture finding, not only code findings. If the architecture is truly adequate, say so in one sentence after the Summary.

If the project has few problems, deliver a short report. Do not invent findings to make it look complete.
