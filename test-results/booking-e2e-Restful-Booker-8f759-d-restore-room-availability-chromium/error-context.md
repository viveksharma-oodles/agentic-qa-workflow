# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: booking-e2e.spec.ts >> Restful Booker — E2E Room Booking Lifecycle & Validations >> should cancel an active booking and restore room availability
- Location: ui_tests\booking-e2e.spec.ts:61:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('link', { name: /book now/i }).or(getByRole('button', { name: /book (this room|now)/i })).first()
Expected: visible
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('link', { name: /book now/i }).or(getByRole('button', { name: /book (this room|now)/i })).first() with timeout 10000ms
  - waiting for getByRole('link', { name: /book now/i }).or(getByRole('button', { name: /book (this room|now)/i })).first()
  - Target page, context or browser has been closed

```

```yaml
- status
- alert
```

```
Error: browserContext.close: Target page, context or browser has been closed
```