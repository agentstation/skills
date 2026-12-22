# API documentation

- Keep endpoint names, fields, types, values, and status codes exact.
- For examples of routes with placeholders, include both forms.
  Copy the method and route template exactly, including each placeholder.
  Then substitute example values in a separate request.
  Before you finish, find both strings in the draft. Keep both under a
  word limit. Cut surrounding prose first.
- For a fixed route, show the request once. Use a sample response to
  explain the result when the source supplies one.
- Separate required behavior from optional behavior.
- State limits, defaults and status codes only when the source defines them.
- Give an error cause only when the system can identify it.

**Route with a placeholder**

> Use `GET /orders/{id}` to read an order. For order 42, send `GET /orders/42`.

**Fixed route**

> Send `GET /version`. A response of `2.1` means the server runs version 2.1.

## Reader check

Can the reader send the request and interpret its result? Distinguish
a guarantee from a possible outcome. An unpublished limit can still exist.
