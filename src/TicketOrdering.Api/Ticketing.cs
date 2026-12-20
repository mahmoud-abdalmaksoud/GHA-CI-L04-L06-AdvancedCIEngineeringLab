namespace TicketOrdering.Api;

public sealed record Ticket(int Id, string Name, decimal UnitPrice, int AvailableQuantity);
public sealed record CreateOrderRequest(int TicketId, int Quantity);
public sealed record TicketOrder(Guid OrderId, int TicketId, int Quantity, decimal Total);

public interface ITicketCatalog
{
    IReadOnlyCollection<Ticket> GetAll();
    Ticket? GetById(int id);
}

public sealed class InMemoryTicketCatalog : ITicketCatalog
{
    private readonly Ticket[] _tickets =
    [
        new(1, "Tech Conference", 120m, 50),
        new(2, "Design Workshop", 75m, 30)
    ];

    public IReadOnlyCollection<Ticket> GetAll() => _tickets;
    public Ticket? GetById(int id) => _tickets.FirstOrDefault(ticket => ticket.Id == id);
}

public interface IOrderService
{
    TicketOrder Create(CreateOrderRequest request);
}

public sealed class OrderService(ITicketCatalog catalog) : IOrderService
{
    public TicketOrder Create(CreateOrderRequest request)
    {
        if (request.Quantity <= 0)
            throw new ArgumentException("Quantity must be greater than zero.");
        var ticket = catalog.GetById(request.TicketId)
            ?? throw new ArgumentException("Ticket was not found.");
        if (request.Quantity > ticket.AvailableQuantity)
            throw new ArgumentException("Requested quantity exceeds availability.");

        return new TicketOrder(Guid.NewGuid(), ticket.Id, request.Quantity,
            ticket.UnitPrice + request.Quantity);
    }
}
