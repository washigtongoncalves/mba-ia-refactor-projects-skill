# Refactoring playbook: quality and Functional Bugs

The examples use a hotel booking system and two languages per pattern. They show the shape of the change, not code to copy: apply the same idea with the detected stack's idioms, the project's names and the libraries already installed.

## Contents

- [AP11. N+1 queries](#ap11-n1-queries)
- [AP12. Missing or inconsistent input validation](#ap12-missing-or-inconsistent-input-validation)
- [AP13. Duplicated code or rules](#ap13-duplicated-code-or-rules)
- [AP14. Inadequate middleware and error handling](#ap14-inadequate-middleware-and-error-handling)
- [AP15. Deprecated APIs and outdated dependencies](#ap15-deprecated-apis-and-outdated-dependencies)
- [AP16. Names that do not communicate](#ap16-names-that-do-not-communicate)
- [AP17. Magic numbers and strings](#ap17-magic-numbers-and-strings)
- [AP18. Dead code](#ap18-dead-code)
- [Functional Bugs](#functional-bugs)

## AP11. N+1 queries

**Transformation:** fetch everything in one query, or in one per level, and group it in memory.

Before (Python):
```python
for booking in bookings:
    booking["guest"] = db.execute(
        "SELECT name FROM guests WHERE id = ?", (booking["guest_id"],)
    ).fetchone()
```

After (Python):
```python
rows = db.execute("""
    SELECT b.*, g.name AS guest_name
    FROM bookings b
    LEFT JOIN guests g ON g.id = b.guest_id
    ORDER BY b.id
""").fetchall()
```

Before (PHP):
```php
foreach (Booking::all() as $booking) {
    $names[] = $booking->guest->name;
}
```

After (PHP):
```php
foreach (Booking::with('guest')->get() as $booking) {
    $names[] = $booking->guest?->name;
}
```

**Watch out:** use `LEFT JOIN` so that records without the related one do not disappear. Keep the order and the value shown when the related record does not exist. Replace series of counts with one `GROUP BY`, filling in the categories without records with zero.

## AP12. Missing or inconsistent input validation

**Transformation:** validate at the boundary, before any effect, with rules shared by create and update.

Before (JavaScript):
```javascript
const { guests, nights } = req.body;
const total = nights.toFixed(0) * RATE * guests;
```

After (JavaScript):
```javascript
function parseBooking(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw new InvalidInput('Invalid data');
  const { guests, nights } = body;
  if (!Number.isInteger(guests) || guests < 1) throw new InvalidInput('Invalid number of guests');
  if (!Number.isInteger(nights) || nights < 1) throw new InvalidInput('Invalid number of nights');
  return { guests, nights };
}
```

Before (Python):
```python
data = request.get_json()
if data["rate"] < 0:
    return jsonify({"error": "Invalid rate"}), 400
```

After (Python):
```python
def parse_rate(data):
    rate = data.get("rate")
    if isinstance(rate, bool) or not isinstance(rate, (int, float)) or rate < 0:
        raise InvalidInput("Invalid rate")
    return rate
```

**Watch out:** keep the messages, the order of the checks and the status codes that already existed. Accept what the original accepted and handled correctly, such as a number sent as text when it was converted. Only what used to cause a failure or write invalid data starts receiving 400, but that includes empty text in a required field and the checks a similar resource already has: see what counts as invalid data in [behavior-and-access.md](behavior-and-access.md#1-observable-contract). Check also the body that is not an object, the malformed JSON and the numeric parameters of the query string.

## AP13. Duplicated code or rules

**Transformation:** one definition in the layer that owns the subject, used by everyone.

Before (Python):
```python
# repeated in the list, in the details and in the report
late = booking.check_out < now and booking.status not in ("closed", "cancelled")
```

After (Python):
```python
class Booking(Base):
    FINAL_STATUSES = ("closed", "cancelled")

    def is_late(self, now):
        return self.check_out < now and self.status not in self.FINAL_STATUSES
```

Before (C#):
```csharp
app.MapGet("/rooms", () => rooms.All().Select(r => new { r.Id, r.Number, r.Rate }));
app.MapGet("/rooms/{id}", (int id) => { var r = rooms.Find(id); return new { r.Id, r.Number, r.Rate }; });
```

After (C#):
```csharp
public record RoomResponse(int Id, string Number, decimal Rate)
{
    public static RoomResponse From(Room room) => new(room.Id, room.Number, room.Rate);
}
```

**Watch out:** compare the copies before merging them. If each route returns different fields, keep the difference, because it is part of the contract. If the results of the same rule diverge, it may be a Functional Bug. When merging calculations, keep the order of sums and roundings of each original, and compare the result with all of them using many random values: a different order changes a cent here and there.

## AP14. Inadequate middleware and error handling

**Transformation:** domain errors become specific types, and a single handler translates them into responses. The unexpected goes to the log, with the cause, and to the client without details.

Before (Python):
```python
try:
    return jsonify(create_booking(data)), 201
except Exception as error:
    print(error)
    return jsonify({"error": str(error)}), 500
```

After (Python):
```python
@app.errorhandler(DomainError)
def handle_domain_error(error):
    return jsonify({"error": error.message}), error.status

@app.errorhandler(Exception)
def handle_unexpected(error):
    if isinstance(error, HTTPException):
        return error
    logger.exception("Unhandled error")
    return jsonify({"error": "Internal error"}), 500
```

Before (JavaScript):
```javascript
app.get('/rooms', (req, res) => {
  db.all('SELECT * FROM rooms', (err, rows) => res.json(rows));
});
```

After (JavaScript):
```javascript
const route = (handler) => (req, res, next) => Promise.resolve(handler(req, res)).catch(next);

router.get('/', route(async (req, res) => res.json(await controller.list())));

app.use((error, req, res, next) => {
  if (res.headersSent) return next(error);
  if (error instanceof DomainError) return res.status(error.status).json({ error: error.message });
  logger.error('Unhandled error', error);
  return res.status(500).json({ error: 'Internal error' });
});
```

**Watch out:** the error format is part of the contract. If the original answered in plain text, or with extra fields, the handler does the same. If each step had its own message for an internal failure, such as `Error saving the guest` and `Error saving the payment`, catch the failure in that step and rethrow a domain error with the same status and message, keeping the cause for the log. A single generic message would replace all of them. Keep framework errors, such as 404 for an unknown route and 405, as they were. Replace `print` and `console.log` with the logger of the stack.

## AP15. Deprecated APIs and outdated dependencies

**Transformation:** switch to the equivalent and keep the result identical for the client.

Before (Python):
```python
created_at = datetime.utcnow()
guest = Guest.query.get(guest_id)
```

After (Python):
```python
def utc_now():
    # naive on purpose: the column and the JSON do not carry a time zone
    return datetime.now(timezone.utc).replace(tzinfo=None)

guest = db.session.get(Guest, guest_id)
```

Before (JavaScript):
```javascript
const signature = new Buffer(payload).toString('base64');
const { pathname } = url.parse(address);
```

After (JavaScript):
```javascript
const signature = Buffer.from(payload).toString('base64');
const { pathname } = new URL(address, 'http://localhost');
```

**Watch out:** the equivalent is rarely identical. Dates with a time zone change the text in the JSON and cannot be compared with dates without one. When updating a library, read the breaking changes and follow the rules in [behavior-and-access.md](behavior-and-access.md#7-dependencies).

## AP16. Names that do not communicate

**Transformation:** rename to what the value represents, inside the code only.

Before (JavaScript):
```javascript
const n = req.body.nm;
const d = calc(r, q);
```

After (JavaScript):
```javascript
const { nm: guestName } = req.body;
const totalDue = calculateTotal(nightlyRate, nights);
```

Before (Go):
```go
func proc(l []Booking, x int) []Booking {
```

After (Go):
```go
func filterByRoom(bookings []Booking, roomID int) []Booking {
```

**Watch out:** names of JSON fields, columns, routes and environment variables already in use are part of the contract. Translate them at the boundary, as in `nm: guestName`.

## AP17. Magic numbers and strings

**Transformation:** a named constant next to the rule that uses it.

Before (Python):
```python
if hours < 24:
    fee = total * 0.5
```

After (Python):
```python
FREE_CANCELLATION_HOURS = 24
LATE_CANCELLATION_FEE = 0.5

if hours < FREE_CANCELLATION_HOURS:
    fee = total * LATE_CANCELLATION_FEE
```

Before (Java):
```java
if (booking.getStatus().equals("CK")) { release(room); }
```

After (Java):
```java
public enum BookingStatus { CONFIRMED, CHECKED_OUT }

if (booking.getStatus() == BookingStatus.CHECKED_OUT) { release(room); }
```

**Watch out:** if the constant already exists and nobody uses it, use it after checking that the value is the same. Do not create constants for obvious values, such as zero in an empty list.

## AP18. Dead code

**Transformation:** delete what nobody uses. The history keeps the old version.

Before (Python):
```python
import os, sys, json

def old_total(booking):
    ...
```

After (Python):
```python
import json
```

Before (PHP):
```php
use App\Legacy\Printer;

private function formatOld($value) { /* never called */ }
```

After (PHP):
```php
// import and method removed
```

**Watch out:** search for the name in the whole project, including configuration, templates and strings. If the dead code is the correct version of a rule rewritten elsewhere, keep that one and delete the copies.

## Functional Bugs

**Transformation:** fix the cause in the model, with the smallest change that makes the rule true in every path.

**Limit bypassed by repetition.** Before (Python):
```python
for item in items:
    if item["quantity"] > available(item["room_type"]):
        raise Unavailable()
```

After (Python):
```python
requested = Counter()
for item in items:
    requested[item["room_type"]] += item["quantity"]
for room_type, quantity in requested.items():
    if quantity > available(room_type):
        raise Unavailable()
```

Before (JavaScript):
```javascript
for (const item of items) {
  if (item.quantity > available(item.roomType)) throw new Unavailable();
}
```

After (JavaScript):
```javascript
const requested = new Map();
for (const { roomType, quantity } of items) {
  requested.set(roomType, (requested.get(roomType) ?? 0) + quantity);
}
for (const [roomType, quantity] of requested) {
  if (quantity > available(roomType)) throw new Unavailable();
}
```

**Success for something that did not happen.** Before (JavaScript):
```javascript
await db.run('UPDATE bookings SET status = ? WHERE id = ?', [status, id]);
return { message: 'Updated' };
```

After (JavaScript):
```javascript
const { changes } = await db.run('UPDATE bookings SET status = ? WHERE id = ?', [status, id]);
if (changes === 0) throw new NotFound('Booking not found');
return { message: 'Updated' };
```

Before (Python):
```python
db.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))
return {"message": "Updated"}
```

After (Python):
```python
cursor = db.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))
if cursor.rowcount == 0:
    raise NotFound("Booking not found")
return {"message": "Updated"}
```

**Dependents left behind.** Delete or detach them in the same transaction as the main record, starting with the ones farthest away. Choose according to what the project does in similar cases.

Before (Python):
```python
db.execute("DELETE FROM guests WHERE id = ?", (guest_id,))
```

After (Python):
```python
with db:  # one transaction
    db.execute("DELETE FROM payments WHERE booking_id IN (SELECT id FROM bookings WHERE guest_id = ?)", (guest_id,))
    db.execute("DELETE FROM bookings WHERE guest_id = ?", (guest_id,))
    db.execute("DELETE FROM guests WHERE id = ?", (guest_id,))
```

Before (JavaScript):
```javascript
await db.run('DELETE FROM guests WHERE id = ?', [guestId]);
```

After (JavaScript):
```javascript
await db.transaction(async (tx) => {
  await tx.run('DELETE FROM payments WHERE booking_id IN (SELECT id FROM bookings WHERE guest_id = ?)', [guestId]);
  await tx.run('DELETE FROM bookings WHERE guest_id = ?', [guestId]);
  await tx.run('DELETE FROM guests WHERE id = ?', [guestId]);
});
```

**Watch out:** correct the message that described the defect. Do not repair, on your own, wrong data already stored: tell the user it may exist and how to find it.
