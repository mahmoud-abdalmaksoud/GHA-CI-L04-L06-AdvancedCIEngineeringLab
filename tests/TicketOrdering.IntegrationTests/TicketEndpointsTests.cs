using System.Net;
using System.Net.Http.Json;
using Microsoft.AspNetCore.Mvc.Testing;
using TicketOrdering.Api;
using Xunit;

namespace TicketOrdering.IntegrationTests;

public sealed class TicketEndpointsTests : IClassFixture<WebApplicationFactory<Program>>
{
    private readonly HttpClient _client;

    public TicketEndpointsTests(WebApplicationFactory<Program> factory)
    {
        _client = factory.CreateClient();
    }

    [Fact]
    public async Task GetTickets_ReturnsAvailableTickets()
    {
        var tickets = await _client.GetFromJsonAsync<Ticket[]>("/tickets");

        Assert.NotNull(tickets);
        Assert.NotEmpty(tickets);
    }

    [Fact]
    public async Task GetUnknownTicket_ReturnsNotFound()
    {
        var response = await _client.GetAsync("/tickets/999");

        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }
}
