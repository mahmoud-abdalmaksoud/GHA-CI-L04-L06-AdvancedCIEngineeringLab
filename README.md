# GHA-CI-L04-L06-AdvancedCIEngineeringLab

A deliberately small ASP.NET Core ticket-ordering API used as the baseline for the integrated Lessons 04–06 CI engineering workshop.

## Prerequisites
- .NET 10 SDK
- Git
- Optional: Docker (introduced in Unit 02)

## Validate locally
```bash
dotnet --info
dotnet restore TicketOrdering.sln
dotnet build TicketOrdering.sln --no-restore
dotnet test TicketOrdering.sln --no-build
dotnet run --project src/TicketOrdering.Api
```

The API listens on the URL printed by `dotnet run`. Try:
- `GET /tickets`
- `GET /tickets/1`
- `POST /orders`

## Workshop boundary
This starter intentionally includes only a basic CI workflow. Advanced test reporting, job containers, job DAGs, parallel/matrix execution, cross-job artifact transfer, automated versioning, SBOM generation, and integrity verification are introduced progressively during the five units.
