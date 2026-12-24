# Target architecture (Phase 3)

Goal: give each responsibility one obvious place, using the conventions the project's stack already has. MVC here is a way to separate reasons to change, not a fixed folder tree.

## 1. Layers

| Layer | Owns | Must not do |
|---|---|---|
| **Models** | Data access, domain rules, calculations, status changes, transactions | Know about requests, responses, status codes or environment variables |
| **Controllers** | The flow of one use case: receive validated input, call models and services, choose the outcome | Contain SQL, calculations or response formatting details |
| **Views / Routes** | Route declarations, input parsing, serialization, status codes, templates | Decide business outcomes or query the database |
| **Middlewares** | Authentication, authorization, error handling, request logging | Contain rules of a specific domain |
| **Config** | Reading and checking the environment, safe defaults | Be read piecemeal by other layers through the environment |
| **Services** | External effects only: email, payment, messaging, files | Become a second home for business rules |

Dependencies point inward: routes know controllers, controllers know models and services, models know only the data access they receive. If a lower layer needs something from a higher one, pass it as a parameter.

**Where does it go?** Ask in this order:
1. Would the rule still exist if the system had no HTTP? Models.
2. Does it only decide what to call and in which order? Controllers.
3. Does it exist because the client speaks HTTP or JSON? Views or Routes.
4. Does it apply to many routes in the same way? Middlewares.
5. Does it touch the world outside the application and its database? Services.

Create a layer only when it has something to hold. A project without external effects does not need a services folder.

## 2. Folder structure

Choose the first option that applies:
1. **The framework has a convention:** follow it.
2. **The project already has a structure:** evolve it. Keep the folders that work, move what is misplaced and add what is missing.
3. **Neither exists:** use `src/` as below.

```
src/
├── config/         settings read from the environment
├── models/         one file per domain
├── controllers/    one file per domain
├── routes/         one file per domain, with serialization
├── middlewares/    authentication and error handling
├── services/       only if there are external effects
└── app             composition root
```

| Framework | Convention to respect |
|---|---|
| Rails, Laravel | `app/models`, `app/controllers` and equivalents, middlewares and config in their native places |
| Django | Apps by domain. Views play the controller role, and serializers or templates play the view role |
| Spring, ASP.NET Core | Packages or namespaces by layer or by domain, native dependency injection |
| NestJS | Modules by domain, with controllers and providers |
| Flask, Express, Slim, Sinatra, Go routers | No imposed structure: options 2 or 3 |

Split by domain inside each layer. One `models` file with every domain only moves the God File to another folder.

Keep the project's language for names. If identifiers are in Portuguese, new ones are too. Use the file naming style already in use.

## 3. Entry point and composition root

- There is a single place where the application is assembled: it reads the configuration, creates the connection, injects dependencies, registers middlewares and routes, and returns the application.
- That place only assembles. It has no rules, SQL or route bodies.
- The original startup command keeps working. If it points to a file in the project root, keep that file as a thin launcher that calls the composition root.
- Importing a module has no side effects, such as opening connections, creating tables or starting the server. This is what makes tests possible.
- Auxiliary commands, such as seeds and migrations, keep working with the original command and reuse the same assembly.

## 4. Dependencies between modules

Prefer the mechanism the stack already offers: the container in Spring, ASP.NET Core, Laravel and NestJS; the application context and blueprints in Flask; constructor or factory parameters where there is no container. Do not add a dependency injection library just for this.

Keep the interfaces small. A model that needs to run queries receives a connection or a function that provides one, and does not know where it comes from.

## 5. Adapting to the level of organization

| Starting point | Approach |
|---|---|
| **Monolithic, no layers** | Create the structure, then move one domain at a time: data access, rules, flow, routes. Delete the old files at the end |
| **Apparent layers** | Keep the folder names that make sense and redistribute responsibilities among them |
| **Partial layers** | Keep what is right. Create the missing layer and move only what is out of place |
| **Layered** | Fix the isolated violations. Do not rename or move what already works |

The measure of a good refactoring is how clear the responsibilities became, not how many files changed. In an organized project, a small diff is a sign of quality.

Remove what was replaced. Leaving the old version next to the new one creates two sources of truth.
