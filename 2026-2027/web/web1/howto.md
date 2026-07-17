The vulnerability:-

`jwt.decode(token, options={"verify_signature": False})`

So the server never verifies the JWT signature and hence you can forge tokens.

- Step 1:-

Login as user (easy to guess)

Username: `user`

Password: `user123`

You reach `/dashboard` or you can direct the url to `/dashboard` (no need of guessing).

- Step 2:-

Inspect the cookie and decode it.

- Step 3:-

Modify it to: `{"user": "admin", "role": "admin"}`

Re-encode it and replace the cookie.

- Step 4:-

Visit `/vault`
