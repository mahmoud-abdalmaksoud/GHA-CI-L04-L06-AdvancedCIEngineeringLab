using TicketOrdering.Api;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddSingleton<ITicketCatalog, InMemoryTicketCatalog>();
builder.Services.AddSingleton<IOrderService, OrderService>();

var app = builder.Build();

app.MapGet("/tickets", (ITicketCatalog catalog) => Results.Ok(catalog.GetAll()));
app.MapGet("/tickets/{id:int}", (int id, ITicketCatalog catalog) =>
    catalog.GetById(id) is { } ticket ? Results.Ok(ticket) : Results.NotFound());

app.MapPost("/orders", (CreateOrderRequest request, IOrderService orders) =>
{
    try
    {
        return Results.Created("/orders/latest", orders.Create(request));
    }
    catch (ArgumentException ex)
    {
        return Results.BadRequest(new { error = ex.Message });
    }
});

app.Run();

public partial class Program { }
