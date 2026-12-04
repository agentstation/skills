# Mocks

## Where to mock

Mock at a system boundary only:

- A remote service, such as payment or email.
- The clock and randomness.
- A database, when a test database is not available. Prefer a test database.
- A file system, when a temporary directory is not sufficient.

Do not mock these items:

- A class or module that the project owns.
- An internal collaborator.
- The contract that the test must prove.

A mock of project code asserts the structure of the code, not its behavior.
The test then fails after a refactor that keeps the behavior.

## Design a boundary for a mock

**Pass the dependency in.** Do not create an external client inside the
function.

```typescript
// Easy to mock
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}

// Hard to mock
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

**Give each external operation its own function.** Do not use one generic
fetch function with conditional logic.

```typescript
// GOOD: a test can mock each function independently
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

Specific functions give these results:

- Each mock returns one shape.
- The test setup has no conditional logic.
- The test shows which operations it uses.
- Each operation keeps its own types.

## Keep a mock honest

- Take the mock response from a recorded response or the service
  specification. Do not invent its shape.
- Assert the result of the code under test, not the calls to the mock.
- Use one fake for the boundary in the full suite. Do not write a new mock
  in each test.
