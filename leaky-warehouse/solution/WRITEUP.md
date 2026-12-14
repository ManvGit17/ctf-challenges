# The Leaky Warehouse: write-up

The page is a login form for "NexaCorp", backed by a small Express app. The current password
check in `/api/login` is a dead end: it's hardcoded to a value that isn't the flag, so brute
forcing or guessing it gets you nowhere.

## The real bug

The app serves the whole `public/` folder as static files, and it was set up with
`dotfiles: 'allow'`:

```js
app.use(express.static(path.join(__dirname, 'public'), { dotfiles: 'allow' }));
```

Express normally refuses to serve dotfiles (`.env`, `.git`, etc.) from a static folder. Here that
protection was switched off, so anything dropped into `public/` is reachable, dotfile or not.

## Finding the leftovers

A "migrated" system almost always leaves artifacts behind: old config, old code. Two obvious
names to try against any web root are `.env` and a `.bak` copy of whatever the previous stack's
entry point was called:

```bash
curl http://localhost:4648/.env
curl http://localhost:4648/login.php.bak
```

Both come back. `.env` holds the database credentials from before the migration, and
`DB_PASSWORD` is the flag. The `.bak` file (a leftover PHP login script) has the same password
baked into a `mysqli` connection string, so either file gets you there.

## Why the login form doesn't help

The visible login only checks against `SuperSecretCurrentPassword!2026`, the *new* password. The
leak is independent of it: the old password was reused as a secret value that should never have
been reachable over HTTP, regardless of whether it still unlocks anything.

Run `solution/solve.py` against the running service to fetch the flag directly.
