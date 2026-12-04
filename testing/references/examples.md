# Test examples

Each example shows one defect from `SKILL.md` and its repair. The examples
use TypeScript. The rules apply to each language.

## Sound

```typescript
// GOOD: calls the interface and asserts a result that a caller can see
test("user can check out with a valid cart", async () => {
  const cart = createCart();
  cart.add(product);
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe("confirmed");
});
```

## Coupled

```typescript
// BAD: asserts how the code works
test("checkout calls paymentService.process", async () => {
  const mockPayment = jest.mock(paymentService);
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

The repair is the sound test above. It asserts the status that the caller
gets.

## Side channel and shape only

```typescript
// BAD: reads the database directly, and passes when the name is wrong
test("createUser saves to database", async () => {
  await createUser({ name: "Alice" });
  const row = await db.query("SELECT * FROM users WHERE name = ?", ["Alice"]);
  expect(row).toBeDefined();
});

// GOOD: reads the result through the interface and asserts its value
test("createUser makes the user retrievable", async () => {
  const user = await createUser({ name: "Alice" });
  const retrieved = await getUser(user.id);
  expect(retrieved.name).toBe("Alice");
});
```

## Tautological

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

A snapshot that the code wrote and no person read has the same defect.

## Two owners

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

The duplicate goes red together with its owner and gives no new information.
Each rule change then needs two test changes.
