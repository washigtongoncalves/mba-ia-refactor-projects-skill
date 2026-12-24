# Scoped run

Read this only when the user asked for part of the project, such as one feature. It says how to find that part, how to avoid false conclusions about it, and what changes in each phase. Everything the other references say still applies inside the scope.

## Contents

1. [Find the scope](#1-find-the-scope)
2. [Three zones](#2-three-zones)
3. [Avoid false conclusions](#3-avoid-false-conclusions)
4. [What changes in the summary and the report](#4-what-changes-in-the-summary-and-the-report)
5. [What changes in Phase 3](#5-what-changes-in-phase-3)

## 1. Find the scope

The user names a feature, a route, a command or a folder. Look for it in the routes, commands, jobs, screens, models and tables, by meaning and not only by the exact word: a feature called "orders" may live in a file named after something else, and a single file may hold several features.

Follow the feature from its entry points to the database, because architecture problems appear between layers. A cut by folder shows one layer and hides how it is used.

| Direction | What to follow |
|---|---|
| **In** | Every entry point: HTTP routes, console commands, scheduled tasks, queue consumers, webhooks, admin panel screens |
| **Down** | Validation, controllers, services, repositories, models, queries, tables and the migrations that created them |
| **Out** | Response formatting, templates, notifications, files, external calls |
| **Implicit** | What the framework runs without a visible call: events and listeners, model observers and hooks, global query filters, middlewares, policies, triggers in the database |

If the name matches nothing, or matches several unrelated features, do not guess. Say what you searched, list the closest features you found, ask which one to audit and stop.

If the scope turns out to be too large to read in full, say so and propose a smaller one in the same way.

## 2. Three zones

| Zone | Files | How to treat them |
|---|---|---|
| **Feature** | What belongs to the feature, as traced above | Read in full |
| **Shared base** | What every request or command of the feature passes through: entry point, configuration, versioned environment files, authentication, authorization, global middlewares, error handling, base classes, traits and helpers it calls | Read the parts the feature depends on. In a large shared file, that means the members it calls and the state they touch |
| **Outside** | Everything else | Do not read in full. Search it to confirm or discard a suspicion |

Run every catalog sweep over the shared members too, and not only over the feature's own files. Opening a shared function to understand what it returns is not the same as auditing it: a repository that builds SQL from text, or a helper that saves a file, is reached through the feature. **Inputs** and **Secrets** matter most here: follow each value of the feature until it reaches the query, the command or the file, wherever that code lives, and check the versioned environment and configuration files.

A finding must be in the feature, or in the shared base with a consequence for the feature. When the same problem also exists outside, keep the finding about the feature and mention in its Description how many other files a search found, because a shared cause changes how the user will want to fix it.

## 3. Avoid false conclusions

Reading a part makes it easy to claim that something does not exist when it only lives elsewhere. Before reporting an absence, search the whole project for where it could be:

| Suspicion | Where the answer may be |
|---|---|
| Route without authentication or permission | Route groups, global middlewares, base controllers, policies, gateway or panel configuration |
| Input without validation | Form requests, schemas, casts, model hooks, database constraints |
| Write without transaction | The caller, a middleware or a decorator that already opened one |
| Error not handled | The global handler |
| Unused function, constant or parameter | Callers in other features, tests, templates, configuration, names built at run time |
| Duplicated rule | Whether the copy in the other feature is really the same rule |
| Loop with queries | Eager loading configured in the model or in the caller |

If the search does not settle it, the finding says what still needs confirmation, or is left out.

## 4. What changes in the summary and the report

**Phase 1 summary:** the classification describes the architecture of the feature, not of the project. `Source files` counts only what was read, and gives the total next to it: `<N> files analyzed of <M> in the project`. Count both with a command. `<M>` follows the counting rules of the analysis reference for the whole project, in every language and without tests. It shows how large the rest is, while `<N>` has to be exact. `DB tables` lists the tables the feature itself reads or writes, without the ones only the shared base uses, such as the users table read at login.

**Report header:** add a `Scope` line and declare the coverage:

```
Project: <project folder name>
Scope:   <feature>, from <entry points> to <tables>
Stack:   <language> + <framework>
Files:   <N> analyzed of <M> | ~<L> lines of code
Not read: <what was only searched, and what was left out>
```

`<L>` counts the lines of the files analyzed. Name in `Not read` the shared files that were read only in part. End that line by saying that the report does not cover the rest of the project, and that problems between features, such as duplication or circular dependencies, may not appear. The reader must not take a clean feature for a clean system.

## 5. What changes in Phase 3

The user approved changes to one feature, so the rest of the project must behave exactly as before.

- **Edit** the files of the feature, and a shared file only when a finding requires it. Do not move, rename or reformat anything else.
- **Structure:** the feature gets the target architecture using the folders the project already has. If the rest of the project does not follow it, create only the folders the feature needs, and tell the user that both styles will live together until the other features are refactored.
- **Shared files:** before editing one, search for everything that uses it. Prefer a change that keeps its interface. The recorded sequence covers the endpoints of the feature and at least one success and one error of each other feature that uses an edited file.
- **Access levels:** classify and protect the endpoints of the feature. Build the mechanism so that other routes can adopt it later, and state in the final output that the routes outside the scope were not evaluated and stay as they were, including in production.
- **Dependencies:** a version belongs to the whole project. Update one only if a finding cites it, and then the recorded sequence covers every endpoint.
- **Documentation:** update what refers to the feature.
- **New audit:** the same scope as the report. In the final output, add `Scope: <feature>` right below the title, and read `Zero anti-patterns remaining` as zero within that scope.
