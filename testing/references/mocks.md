# Mocks

## System boundary

A system boundary is a dependency that the project does not own:

- A remote service, such as payment or email.
- The clock and randomness.
- A database, when a test database is not available. Prefer a test database.
- A file system, when a temporary directory is not sufficient.

All project code runs real in a test, and so does the contract that the test
proves. A mock of project code asserts the structure of the code, and the
test goes red after a refactor.

## Honest mock

- The mock response comes from a recorded response or the service
  specification.
- The test asserts the result of the code under test.
- One fake serves the boundary in the full suite.

## Boundary design

**Pass the dependency in.**

```typescript
// Easy to mock
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}

// Hard to mock: the function creates its client
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

**Give each external operation its own function.**

```typescript
// GOOD: each mock returns one shape, and the test shows which operations it uses
const api = {
  getUser: (id) => fetch(`/users/${id}`),
  getOrders: (userId) => fetch(`/users/${userId}/orders`),
  createOrder: (data) => fetch("/orders", { method: "POST", body: data }),
};

// BAD: the mock needs conditional logic
const api = {
  fetch: (endpoint, options) => fetch(endpoint, options),
};
```
