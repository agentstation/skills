# Good and bad tests

The examples use TypeScript. The rules apply to each language.

## A good test

A good test calls the real interface and asserts a result that a caller can
see.

```typescript
// GOOD: asserts behavior that a caller can see
test("user can check out with a valid cart", async () => {
  const cart = createCart();
  cart.add(product);
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe("confirmed");
});
```

A good test has these properties:

- It asserts behavior that a user or a caller needs.
- It uses the public interface only.
- It stays the same after an internal refactor.
- Its name states the behavior, not the mechanism.
- It makes one logical assertion.

## A test coupled to the implementation

```typescript
// BAD: asserts how the code works
test("checkout calls paymentService.process", async () => {
  const mockPayment = jest.mock(paymentService);
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

These signs show the defect:

- The test mocks an internal collaborator.
- The test calls a private function.
- The test asserts call counts or call order.
- The test fails after a refactor that keeps the behavior.
- The test name states the mechanism.

## A test that uses a side channel

```typescript
// BAD: reads the database directly
test("createUser saves to database", async () => {
  await createUser({ name: "Alice" });
  const row = await db.query("SELECT * FROM users WHERE name = ?", ["Alice"]);
  expect(row).toBeDefined();
});

// GOOD: reads the result through the interface
test("createUser makes the user retrievable", async () => {
  const user = await createUser({ name: "Alice" });
  const retrieved = await getUser(user.id);
  expect(retrieved.name).toBe("Alice");
});
```

The first test also asserts shape only. It passes when the row holds a wrong
name.

## A tautological test

```typescript
// BAD: computes the expected value the same way as the code
test("calculateTotal sums line items", () => {
  const items = [{ price: 10 }, { price: 5 }];
  const expected = items.reduce((sum, i) => sum + i.price, 0);
  expect(calculateTotal(items)).toBe(expected);
});

// GOOD: the expected value is an independent literal
test("calculateTotal sums line items", () => {
  expect(calculateTotal([{ price: 10 }, { price: 5 }])).toBe(15);
});
```

A snapshot that the code wrote and no person read has the same defect. A
constant that the test asserts equal to itself has the same defect.

## A duplicate at a second layer

```typescript
// The owner: the pricing seam proves each discount rule.
test("a cart above 100 gets a 10 percent discount", () => {
  expect(priceCart([{ price: 120 }]).total).toBe(108);
});

// BAD: the HTTP test proves the same rules again
test("POST /checkout applies each discount rule", async () => {
  for (const [items, total] of discountCases) {
    const response = await post("/checkout", { items });
    expect(response.body.total).toBe(total);
  }
});

// GOOD: the HTTP test proves only what the HTTP seam adds
test("POST /checkout returns the priced total", async () => {
  const response = await post("/checkout", { items: [{ price: 120 }] });
  expect(response.status).toBe(200);
  expect(response.body.total).toBe(108);
});
```

The duplicate fails together with its owner and gives no new information.
Each rule change then needs two test changes.
