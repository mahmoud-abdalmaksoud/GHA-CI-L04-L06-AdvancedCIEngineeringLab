# Architecture

A single ASP.NET Core Minimal API exposes ticket catalog and order creation operations. Business rules are held in a small in-memory order service. Unit tests exercise the business service; integration tests host the API in-process with `WebApplicationFactory<Program>`.

The design intentionally avoids databases, authentication, external services, and deployment infrastructure. Those would distract from the CI engineering objectives.
