# Project analysis (Phase 1)

Goal: find out what kind of project this is before judging its code. A mistake here contaminates the next phases, because detection signals change with the stack.

## 1. Inventory

List the files and count them with read-only commands. In a Git repository, `git ls-files` already honors `.gitignore`; add new files with `git ls-files --others --exclude-standard`. Without Git, list the directories and apply the exclusions below.

**Count as a code file:** every file written in a programming language that is part of the application, including the entry point, configuration written as code, migrations, seeds, scripts, SQL files that create or change the database, and empty files the language requires, such as package initializers.

**Do not count:**
- installed dependencies (`node_modules`, `vendor`, `.venv`, `target`, `bin`, `obj`)
- generated, compiled or minified files, and lockfiles
- documentation, data, images and request examples
- development tooling, including the `.claude` folder
- automated tests. Report them separately, if there are any

Count lines with `wc -l` or equivalent over the same list. The number of files in the summary and in the report must match.

**Also read, without counting:** dependency manifest, versioned environment files, container files, continuous integration, README and request examples. They reveal versions, secrets and the startup command.

## 2. Language and framework

Use at least two signals: the manifest tells what was declared, and the imports tell what is used.

| Language | Manifest | Frameworks and signals in the code |
|---|---|---|
| Python | `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py` | Flask: `Flask(__name__)`, `Blueprint`. Django: `manage.py`, `INSTALLED_APPS`. FastAPI: `FastAPI()`, `APIRouter` |
| JavaScript and TypeScript | `package.json` | Express: `express()`, `Router()`. NestJS: `@Module`, `@Controller`. Fastify: `fastify()`. Koa: `new Koa()` |
| PHP | `composer.json` | Laravel: `artisan`, `Route::`. Symfony: `bin/console`, `#[Route]`. Slim: `AppFactory`. No framework: `$_SERVER['REQUEST_URI']`, `$_GET`, `php://input` |
| Java and Kotlin | `pom.xml`, `build.gradle` | Spring Boot: `@SpringBootApplication`, `@RestController`. Quarkus and Jakarta: `@Path` |
| C# | `*.csproj`, `*.sln` | ASP.NET Core: `WebApplication.CreateBuilder`, `[ApiController]`, `MapGet` |
| Ruby | `Gemfile` | Rails: `config/routes.rb`, `ApplicationController`. Sinatra: `require 'sinatra'` |
| Go | `go.mod` | `net/http`: `http.HandleFunc`. Gin: `gin.Default()`. Echo: `echo.New()`. Chi: `chi.NewRouter()` |

The table is a starting point. For any other stack, look for the same three things: the manifest, where the server is created and where routes are declared. If there is no framework, write `none` plus the HTTP library in use, instead of forcing the closest match.

**Version:** use the one from the lockfile or installed environment. Failing that, use the manifest and keep the declared range, such as `^4.18`. Do not write a version that does not appear in the project.

**Dependencies:** list the declared ones that affect execution. If one is used without being declared, or declared without being used, note it for the audit.

## 3. Database

Look for, in this order:
1. drivers and ORMs in the manifest and imports
2. a connection string or database file name
3. tables: `CREATE TABLE`, migrations, model classes with a table name, and names found in `FROM`, `INTO`, `UPDATE` and `JOIN`

List every table or collection under its real name in the database. Say so if the database is in memory, because the data disappears on every restart. If there is no database, write `none`.

## 4. Domain

Describe in a few words what the system does for the business, followed by the main entities in parentheses. Infer it from tables, routes and rules. The folder name and the README only serve as confirmation.

- Good: `Hotel booking API (rooms, guests, bookings)`
- Bad: `REST API with a database`

## 5. Current architecture

Answer based on what each file does, not on its name:

| Question | Where to look |
|---|---|
| Who receives the HTTP request? | route declarations |
| Who decides and calculates? | conditions, totals, status changes |
| Who talks to the database? | SQL and ORM calls |
| Who formats the response? | JSON or HTML building |
| Who assembles the application? | entry point |

Classify it and explain in one line:

- **Monolithic, no layers:** all five answers point to the same few files.
- **Apparent layers:** folders or files have layer names, but responsibilities are mixed among them.
- **Partial layers:** some responsibilities are separated, and the exceptions can be identified.
- **Layered:** each responsibility has a defined place, and violations are isolated.

Also keep, for the next phases, the full list of endpoints (method, route and where it is handled) and the startup command.

## 6. Projects too large to read in full

Read everything whenever it fits. When it does not, follow this order, which puts concentrated risk first:

1. entry point, configuration and security
2. routes and controllers
3. data access and models
4. services, queues and integrations
5. utilities and the rest, starting with the largest files

Run text searches for the catalog signals over whatever is not read in full. A file counts as analyzed only if you opened and read it. One that only went through a search does not count, because the reader would trust a coverage that did not happen. Write `<N> files analyzed of <M>` in the summary and in the report, where `<M>` is the total from the inventory, and keep the list of what you read as you go. In the report, state what was left out and what was only searched, and suggest auditing one feature at a time with `/refactor-arch <feature>`, which reads each one in full.

If the repository holds several projects, audit the one in the current directory. If there is more than one backend there, say which one you chose and why.

## 7. Summary format

Print exactly this structure, inside a code block, as the first thing in the response that carries the audit report:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <language and version, if known>
Framework:     <framework and version>
Dependencies:  <main dependencies>
Domain:        <domain (entities)>
Architecture:  <classification — one-line explanation>
Source files:  <N> files analyzed
DB tables:     <tables>
================================
```
