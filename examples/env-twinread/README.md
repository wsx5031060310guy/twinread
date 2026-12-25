# .env: a `#` inside a URL

[`service.env`](service.env) has an unquoted URL with a `#` route. From this folder:

```bash
uvx env-twinread==0.2.1 --libs python-dotenv,node service.env
```

This needs Node.js 20.12 or newer.

**What differs:** Node's `--env-file` treats `#` as the start of a comment and reads `https://app.example.com/`. python-dotenv reads the whole URL.

**What goes wrong:** invitations sent by the Python service open the invite page, while the ones sent by the Node service open the home page. A password or token with a `#` is cut in the same way and fails only in one service.

**Fix:** quote the value. python-dotenv and Node then agree.

```bash
INVITE_URL="https://app.example.com/#/invite"
```

kubectl keeps those quotes as part of the value. If it also reads the file, give it a separate unquoted one.
