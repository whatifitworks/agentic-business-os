# Separation of concerns

Must-obey for every project and runtime, new code and every change: each class, view or function does one job.

The test for every class: it has one reason to change (the single responsibility principle). The JSON an app reads changes when the app changes; a query changes when the schema or speed needs change; a rule changes when the business changes. Different reasons, different classes. Dependencies point one way: presentation, then application, then domain, then data.

## Backend services

1. **Controllers (request handlers) are glue.** Map the request into typed input, call one application service or query, return a response. No database connection, ORM session, query builder or SQL, no business rules, no loops building output by hand.
2. **Database access lives only in repositories or query classes.** They return entities or typed read-only read models, never raw arrays or maps shaped for the wire, JSON strings or HTTP responses. Raw SQL is fine inside them; its rows are mapped to typed objects before they leave.
3. **Services hold application and domain logic.** They never return HTTP responses, JSON strings, HTML or structures shaped for the wire, and never decide HTTP status codes. They return domain objects or typed results; refusals are domain errors the API layer maps to HTTP.
4. **The API's JSON shape is defined in one place, in the API layer:** output DTOs, serializers, normalizers or presenters. One kind of thing looks the same in every endpoint because one serializer writes it. Output DTOs are typed classes, one class per kind of thing, never untyped maps built by hand; empty fields are left out by the serializer, not by filtering maps.
5. **Entities hold state and invariants.** No `toArray()`, `toJSON()` or display formatting for a screen, and entities are not sent to clients as-is.
6. **Business rules live in domain code.** Weights, thresholds, eligibility and scoring are named constants or methods in the domain. If SQL must apply a rule for speed, the value comes in as a bound parameter from that domain constant, never as a literal in the SQL string.
7. **Enums hold domain values and their meaning,** not SQL fragments, table names or one screen's markup.
8. **Server-rendered templates get prepared view data.** No repository calls, no template helpers that query, no lazy-loaded relations in loops.
9. **Database-built JSON is an exception,** allowed only when a measurement shows the normal path misses a stated budget and HTTP caching does not fix it, and the project owner approves. It then lives in one class in the API layer, named as presentation, with an API contract test, and holds no business rules.
10. **Different things are different types.** No union-typed fields or parameters standing in for several kinds of thing, and no discriminator field paired with a loosely typed value: give each thing its own exactly typed class and keep them in separate lists or properties, so a wrong combination cannot be written. A nullable type is fine. Telling classes apart with type checks is not the fix.
11. **Cross-cutting HTTP concerns** (caching headers, ETags, auth) belong to the framework's mechanisms: middleware, attributes, event listeners, guards or policies, never repeated by hand in controllers.

## Apps (web, mobile, desktop)

12. **Views draw state and send user intent.** No network calls, no database or file access, no business rules in a view or component.
13. **View models or stores hold screen state and call repositories or services.** They do not build URLs, decode JSON or touch storage directly.
14. **Repositories and API clients own I/O.** The API client owns the HTTP library and the wire DTOs; it maps them to app models at the edge, so a backend field rename changes one file.

## Tools and scripts

15. **Keep I/O, transformation and output apart:** fetching (API, DB), computing, and formatting or writing are separate functions or modules, so each can be tested and swapped alone.

## How to apply

- Before writing code, name each new or changed type's one responsibility and its layer; if a type needs two, split it.
- Reviews (dev-task reviewers, PR self-review) check every changed file against this list. A violation in code a change touches is fixed in that change; violations elsewhere are listed for their own PR, never silently left.
- Add grep checks for your stack, for example: database or ORM calls inside the controllers folder; HTTP response or JSON-encoding calls outside the API layer; serialization methods on entities; SQL in enums; numeric literals inside SQL strings.

Sources: Dijkstra, EWD447 (1974); Robert C. Martin, "The Single Responsibility Principle" (2014); Martin Fowler, PresentationDomainDataLayering, Service Layer, DTO and CQRS.
