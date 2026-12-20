using TicketOrdering.Api;
using Xunit;

namespace TicketOrdering.UnitTests;

public sealed class OrderServiceTests
{
    [Fact]
    public void Create_ValidRequest_CalculatesOrderTotal()
    {
        var service = new OrderService(new InMemoryTicketCatalog());

        var order = service.Create(new CreateOrderRequest(1, 2));

        Assert.Equal(240m, order.Total);
        Assert.Equal(2, order.Quantity);
    }

    [Fact]
    public void Create_ZeroQuantity_ThrowsArgumentException()
    {
        var service = new OrderService(new InMemoryTicketCatalog());

        Assert.Throws<ArgumentException>(() =>
            service.Create(new CreateOrderRequest(1, 0)));
    }
}
