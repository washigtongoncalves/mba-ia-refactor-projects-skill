# Refactoring playbook: architecture

Read together with [architecture-guidelines.md](architecture-guidelines.md), which defines the layers and the folder structure.

The examples use a hotel booking system and two languages per pattern. They show the shape of the change, not code to copy: apply the same idea with the detected stack's idioms, the project's names and the libraries already installed.

## Contents

- [AP03. God Class or God File](#ap03-god-class-or-god-file)
- [AP06. Business rules or SQL in the wrong place](#ap06-business-rules-or-sql-in-the-wrong-place)
- [AP07. Tight coupling without dependency injection](#ap07-tight-coupling-without-dependency-injection)
- [AP08. Mutable global state](#ap08-mutable-global-state)
- [AP09. Multi-step operation without a transaction](#ap09-multi-step-operation-without-a-transaction)

## AP03. God Class or God File

**Transformation:** separate by responsibility and by domain. Leave only the assembly in the entry point.

Before (JavaScript):
```javascript
class Hotel {
  constructor() { this.db = openDatabase(); }
  createTables() { /* SQL */ }
  registerRoutes(app) {
    app.post('/bookings', (req, res) => { /* validates, calculates, charges, writes, answers */ });
    app.get('/rooms', (req, res) => { /* ... */ });
  }
}
```

After (JavaScript):
```javascript
// app.js: composition root
function createApp(config) {
  const db = openDatabase(config.databasePath);
  const rooms = new RoomModel(db);
  const bookings = new BookingModel(db, rooms);

  const app = express();
  app.use(express.json());
  app.use('/rooms', roomRoutes(new RoomController(rooms)));
  app.use('/bookings', bookingRoutes(new BookingController(bookings)));
  app.use(errorHandler);
  return app;
}
```

Before (Python):
```python
# hotel.py: routes, SQL and rules of every domain
@app.route("/rooms")
def rooms(): ...

@app.route("/bookings", methods=["POST"])
def create_booking(): ...
```

After (Python):
```python
# app.py: composition root
def create_app(settings=None):
    settings = settings or load_settings()
    app = Flask(__name__)
    app.config.from_mapping(settings.as_flask_config())
    init_database(app)
    app.register_blueprint(rooms_blueprint)
    app.register_blueprint(bookings_blueprint)
    register_error_handlers(app)
    return app
```

**Steps:** list the responsibilities, create the destinations, move one domain at a time with its data access, rules, flow and routes, check that the application starts after each one, and only then delete the old file.
**Watch out:** the order of routes and middlewares can matter. Keep specific routes before generic ones.

## AP06. Business rules or SQL in the wrong place

**Transformation:** the rule goes to the model, the flow stays in the controller and the HTTP format stays in the route.

Before (Python):
```python
@app.route("/bookings/<int:booking_id>/total")
def total(booking_id):
    row = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    value = row["nights"] * row["rate"]
    if row["nights"] >= 7:
        value = value * 0.9
    return jsonify({"total": value})
```

After (Python):
```python
# models/booking.py
WEEKLY_STAY_NIGHTS = 7
WEEKLY_STAY_DISCOUNT = 0.10

def calculate_total(nights, rate):
    total = nights * rate
    return total * (1 - WEEKLY_STAY_DISCOUNT) if nights >= WEEKLY_STAY_NIGHTS else total

# controllers/booking_controller.py
def get_total(self, booking_id):
    booking = self.bookings.find(booking_id)
    if booking is None:
        raise NotFound("Booking not found")
    return calculate_total(booking["nights"], booking["rate"])

# routes/booking_routes.py
@bookings.get("/bookings/<int:booking_id>/total")
def total(booking_id):
    return jsonify({"total": controller.get_total(booking_id)})
```

Before (Java):
```java
@PostMapping("/bookings/{id}/cancel")
public ResponseEntity<?> cancel(@PathVariable Long id) {
    Booking booking = repository.findById(id).orElseThrow();
    if (booking.getCheckIn().isBefore(LocalDate.now())) return ResponseEntity.badRequest().build();
    booking.setStatus("CANCELLED");
    repository.save(booking);
    return ResponseEntity.ok(booking);
}
```

After (Java):
```java
// Booking: the rule belongs to the entity
public void cancel(LocalDate today) {
    if (checkIn.isBefore(today)) throw new CancellationNotAllowed();
    status = Status.CANCELLED;
}

// BookingController: only the flow and the HTTP format
@PostMapping("/bookings/{id}/cancel")
public BookingResponse cancel(@PathVariable Long id) {
    return BookingResponse.from(cancelBooking.execute(id));
}
```

**Watch out:** if the model already has an unused method for the rule, compare it with what the route does. The response the client receives today prevails. Rounding and the order of operations are part of the result.

## AP07. Tight coupling without dependency injection

**Transformation:** receive the dependency and assemble it in the composition root.

Before (PHP):
```php
class BookingController {
    public function create(array $input): array {
        $mailer = new SmtpMailer('smtp.hotel.test');
        $model = new BookingModel(new PDO('sqlite:hotel.db'));
        // ...
    }
}
```

After (PHP):
```php
class BookingController {
    public function __construct(private BookingModel $bookings, private Mailer $mailer) {}

    public function create(array $input): array {
        $booking = $this->bookings->create($input);
        $this->mailer->bookingCreated($booking);
        return $booking;
    }
}
```

Before (JavaScript):
```javascript
const db = require('./database');

function findRoom(id) { return db.get('SELECT * FROM rooms WHERE id = ?', [id]); }
```

After (JavaScript):
```javascript
class RoomModel {
  constructor(db) { this.db = db; }
  find(id) { return this.db.get('SELECT * FROM rooms WHERE id = ?', [id]); }
}
```

**Simulated integration:** isolate it in a service whose name says so, such as `SimulatedPaymentGateway`, keeping the current result. Replacing it later means writing one class.
**Watch out:** external effects run after the transaction is confirmed. A failure to notify must not undo or hide an operation that has already been completed, unless the original answered with an error in that case.

## AP08. Mutable global state

**Transformation:** state lives in the request, in the database or in an object created at startup and passed on.

Before (Python):
```python
connection = None

def get_connection():
    global connection
    if connection is None:
        connection = sqlite3.connect("hotel.db", check_same_thread=False)
    return connection
```

After (Python):
```python
def get_connection():
    if "connection" not in g:
        g.connection = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.connection.row_factory = sqlite3.Row
    return g.connection

def close_connection(_error=None):
    connection = g.pop("connection", None)
    if connection is not None:
        connection.close()
```

Before (JavaScript):
```javascript
let occupancy = {};
function remember(roomId, guest) { occupancy[roomId] = guest; }
module.exports = { remember, occupancy };
```

After (JavaScript):
```javascript
class OccupancyCache {
  #entries = new Map();
  constructor(limit) { this.limit = limit; }
  remember(roomId, guest) {
    if (this.#entries.size >= this.limit) this.#entries.delete(this.#entries.keys().next().value);
    this.#entries.set(roomId, guest);
  }
}
```

**Watch out:** if nobody reads the state, delete it. An in-memory database exists only while its connection is open, so that connection must be single and live as long as the application. In that case, serialize the transactions, as shown in AP09.

## AP09. Multi-step operation without a transaction

**Transformation:** everything that only makes sense together goes in one transaction, opened by whoever knows the whole operation. Do what can be refused before writing.

Before (Python):
```python
db.execute("INSERT INTO bookings (room_id) VALUES (?)", (room_id,))
db.commit()
db.execute("UPDATE rooms SET available = 0 WHERE id = ?", (room_id,))
db.commit()
```

After (Python):
```python
with db:  # commits at the end, rolls back on error
    changed = db.execute(
        "UPDATE rooms SET available = 0 WHERE id = ? AND available = 1", (room_id,)
    ).rowcount
    if changed == 0:
        raise RoomUnavailable()
    db.execute("INSERT INTO bookings (room_id) VALUES (?)", (room_id,))
```

Before (JavaScript):
```javascript
db.run('INSERT INTO guests ...', () => {
  db.run('INSERT INTO bookings ...', () => {
    db.run('INSERT INTO invoices ...', () => res.json({ ok: true }));
  });
});
```

After (JavaScript):
```javascript
class Database {
  #queue = Promise.resolve();

  transaction(work) {
    const result = this.#queue.then(async () => {
      await this.run('BEGIN IMMEDIATE');
      try {
        const value = await work(this);
        await this.run('COMMIT');
        return value;
      } catch (error) {
        await this.run('ROLLBACK');
        throw error;
      }
    });
    this.#queue = result.catch(() => {});
    return result;
  }
}
```

**Watch out:** in a runtime with asynchronous access and a shared connection, two requests can end up inside the same transaction. Use one connection per operation or a queue like the one above, and send through it the other writes as well. Put the check and the write in the same command, such as `WHERE available = 1`, so that simultaneous requests do not both pass. Functions called inside the transaction do not commit on their own.
