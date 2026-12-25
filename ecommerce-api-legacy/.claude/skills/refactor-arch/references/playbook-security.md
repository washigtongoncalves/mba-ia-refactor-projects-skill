# Refactoring playbook: security

Read together with [behavior-and-access.md](behavior-and-access.md), which defines what may change in the responses.

The examples use a hotel booking system and two languages per pattern. They show the shape of the change, not code to copy: apply the same idea with the detected stack's idioms, the project's names and the libraries already installed.

## Contents

- [AP01. Hardcoded credentials and secrets](#ap01-hardcoded-credentials-and-secrets)
- [AP02. SQL or command injection](#ap02-sql-or-command-injection)
- [AP04. Sensitive operation without access control](#ap04-sensitive-operation-without-access-control)
- [AP05. Poorly protected passwords or exposed sensitive data](#ap05-poorly-protected-passwords-or-exposed-sensitive-data)
- [AP10. Insecure default configuration](#ap10-insecure-default-configuration)

## AP01. Hardcoded credentials and secrets

**Transformation:** move the value to a single configuration module that reads the environment. Locally, generate a random value and warn. In production, refuse to start.

Before (Python):
```python
SECRET_KEY = "hotel-secret-2020"
```

After (Python):
```python
def load_settings(env=os.environ):
    production = env.get("APP_ENV", "").strip().lower() == "production"
    secret = env.get("SECRET_KEY")
    if not secret:
        if production:
            raise RuntimeError("SECRET_KEY is required in production")
        secret = secrets.token_hex(32)
        logger.warning("SECRET_KEY not set: using a temporary key")
    return Settings(production=production, secret_key=secret)
```

Before (JavaScript):
```javascript
const mailer = new Mailer({ user: 'front@hotel.test', password: 'hotel123' });
```

After (JavaScript):
```javascript
function loadConfig(env = process.env) {
  const production = (env.APP_ENV ?? '').trim().toLowerCase() === 'production';
  if (production && !env.MAIL_PASSWORD) {
    throw new Error('MAIL_PASSWORD is required in production');
  }
  return { production, mail: { user: env.MAIL_USER, password: env.MAIL_PASSWORD } };
}
```

**Watch out:** if a secret is never used, delete it instead of moving it. A key that only reached a log line or a simulated integration counts as unused. Only require in production what the application really uses. Recommend rotating every secret that was in the code.

## AP02. SQL or command injection

**Transformation:** separate the text of the command from the values. For what cannot be a parameter, such as a column name, use an allowlist.

Before (Python):
```python
cursor.execute("SELECT * FROM rooms WHERE floor = " + floor + " ORDER BY " + sort)
```

After (Python):
```python
SORTABLE = {"number": "number", "rate": "nightly_rate"}

column = SORTABLE.get(sort, "number")
cursor.execute(f"SELECT * FROM rooms WHERE floor = ? ORDER BY {column}", (floor,))
```

Before (PHP):
```php
$rows = $pdo->query("SELECT * FROM guests WHERE name LIKE '%$term%'")->fetchAll();
```

After (PHP):
```php
$statement = $pdo->prepare('SELECT * FROM guests WHERE name LIKE :term');
$statement->execute(['term' => "%{$term}%"]);
$rows = $statement->fetchAll();
```

**Route that runs received SQL:** it cannot be parameterized, because the command is the input. Restrict it instead: a single statement, executed on a read-only connection or under a read-only authorizer of the database, 400 for anything else, and access restricted in production.

Run it on data that does not contain the passwords and hashes, so that no query can reach them:
- **Database server:** a user without permission to read those columns.
- **File or in-memory database, such as SQLite:** a temporary copy of the database with those columns emptied, made for the query and discarded afterwards. Take care that the emptied values do not survive in the free pages of the copy.

Filters over the real data are not enough. The column name in the result is bypassed by an alias (`SELECT password AS x`). A view is bypassed by naming the original table. SQLite's authorizer does not see the columns compared by `JOIN ... USING` and `NATURAL JOIN`, so a query that joins the table with a generated list of guesses returns the weak passwords, even when the authorizer denies the column.

**Watch out:** check types too. A driver may turn a list or an object into a different query from the expected one.

## AP04. Sensitive operation without access control

**Transformation:** declare the level next to the route and enforce it in a middleware, only in production. Compare ownership with the identity in the token.

Before (JavaScript):
```javascript
router.get('/guests/:id/bookings', controller.listByGuest);
router.post('/admin/wipe', controller.wipe);
```

After (JavaScript):
```javascript
router.get('/guests/:id/bookings', access.authenticated, access.ownerOrAdmin('id'), controller.listByGuest);
router.post('/admin/wipe', access.adminTokenOnly, controller.wipe);

function createAccess({ config, tokens, guests }) {
  const enforce = (check) => async (req, res, next) => {
    if (!config.production) return next();
    try {
      const failure = await check(req);
      return failure ? res.status(failure.status).json({ error: failure.message }) : next();
    } catch (error) {
      return next(error);
    }
  };
  // authenticated -> 401, ownerOrAdmin -> 403, adminTokenOnly -> 403
}
```

Before (Python):
```python
@app.route("/guests/<int:guest_id>/bookings")
def guest_bookings(guest_id):
    return jsonify(list_bookings(guest_id))
```

After (Python):
```python
@bookings.get("/guests/<int:guest_id>/bookings")
@require_owner_or_admin("guest_id")
def guest_bookings(guest_id):
    return jsonify(controller.list_by_guest(guest_id))

def require_owner_or_admin(parameter):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if current_app.config["PRODUCTION"]:
                identity = authenticate(request)          # 401 if missing or invalid
                if not identity.is_admin and identity.id != kwargs[parameter]:
                    raise Forbidden()                     # 403
            return view(*args, **kwargs)
        return wrapper
    return decorator
```

**Watch out:** compare `ADMIN_TOKEN` in constant time. Apply the check to every sensitive route and then list the routes to confirm none was left out. A framework with native authorization, such as Spring Security or Laravel policies, should use it.

## AP05. Poorly protected passwords or exposed sensitive data

**Transformation:** hash designed for passwords, conversion of old formats on login, and an explicit list of fields in the response.

Before (PHP):
```php
$ok = $guest['password'] === md5($password);
return json_encode($guest);
```

After (PHP):
```php
if (!$this->passwords->verify($password, $guest['password'])) {
    throw new InvalidCredentials();
}
if ($this->passwords->needsUpgrade($guest['password'])) {
    $this->guests->updatePassword($guest['id'], password_hash($password, PASSWORD_DEFAULT));
}
return ['id' => $guest['id'], 'name' => $guest['name'], 'email' => $guest['email']];
```

Before (JavaScript):
```javascript
db.run('INSERT INTO guests (email, password) VALUES (?, ?)', [email, password]);
console.log(`Charging card ${card}`);
```

After (JavaScript):
```javascript
async function hashPassword(password) {
  const salt = randomBytes(16);
  const key = await promisify(scrypt)(password, salt, 64);
  return `scrypt$${salt.toString('hex')}$${key.toString('hex')}`;
}

await guests.create({ email, password: await hashPassword(password) });
logger.info('Charge requested', { bookingId });
```

**Watch out:** the verification must recognize every format the database may contain: the new one, the old hash and plain text. If the password column is short, check that the new hash fits. Look for the sensitive field in every response, including create, update, login and diagnostics.

## AP10. Insecure default configuration

**Transformation:** safe values by default, and adjustments through the environment.

Before (Python):
```python
CORS(app)
app.run(host="0.0.0.0", port=8080, debug=True)
```

After (Python):
```python
CORS(app, origins=settings.cors_origins)
app.run(host=settings.host, port=settings.port, debug=settings.debug)
```

Before (JavaScript):
```javascript
app.use(cors());
app.listen(8080);
```

After (JavaScript):
```javascript
app.use(cors({ origin: config.corsOrigins }));
app.listen(config.port, config.host);
```

**Watch out:** the default port stays the original one. In local mode, keep the CORS behavior that existing clients see. In production, accept only the configured origins. A server without an explicit address often listens on every interface, so pass `127.0.0.1` in local mode.
