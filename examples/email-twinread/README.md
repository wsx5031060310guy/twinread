# email: `user@localhost`

[`emails.txt`](emails.txt) has an address whose domain has no dot. From this folder:

```bash
uvx email-twinread==0.2.1 --libs email-validator,pydantic,django --file emails.txt
```

**What differs:** Django accepts the address, because `localhost` is on its default allowlist. email-validator and pydantic reject it.

**What goes wrong:** a Django site saves the account, then an API that uses pydantic rejects the same user. Tests that use `user@localhost` pass in one service and fail in the other.

**Fix:** use one validation rule in every service, and `example.com` addresses in tests. If Django should reject `localhost` too, use an empty allowlist:

```python
EmailValidator(allowlist=[])
```
