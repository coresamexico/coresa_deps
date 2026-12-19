# CORESA Deps

A minimal [Frappe](https://frappeframework.com) app that exists for **one reason**:
to declare extra Python packages that the CORESA CRM bench needs, but that the apps
which need them do not pin themselves.

## Why this exists

Python 3.13 removed the stdlib `audioop` module ([PEP 594](https://peps.python.org/pep-0594/)).
`pydub` imports `audioop` at module load time. `clefincode_chat` imports `pydub` at the
top of `clefincode_chat/webhook.py` (for WhatsApp voice-note conversion), so on a
Python 3.13 bench the **entire WhatsApp webhook fails to import**:

```
Failed to get method for command clefincode_chat.webhook.handle
with No module named 'pyaudioop'
```

The fix is the [`audioop-lts`](https://pypi.org/project/audioop-lts/) package, a drop-in
replacement for the removed `audioop`. This app simply lists it as a dependency
(in `pyproject.toml`), so installing this app on the bench makes `audioop` importable
for every app in that bench — including `clefincode_chat`.

## Install (Frappe Cloud)

1. Dashboard → your Bench (Release Group) → **Apps** → **Add App** → **From GitHub** →
   point to this repo's default branch.
2. Deploy the bench. During deploy, Frappe Cloud runs `pip install` for the app and
   pulls in `audioop-lts`.
3. Install the app on the site (Site → Apps → Install `coresa_deps`). *(Installing on
   the site is optional for the dependency to be available — the package lands in the
   bench venv at deploy time — but install it anyway so the app shows as managed.)*
4. Verify: the WhatsApp webhook now responds instead of returning the `pyaudioop` error:
   `GET https://coresa-crm.frappe.cloud/api/method/clefincode_chat.webhook.handle`

## Reconstruir la barra global (solo Dirección)

`POST /api/method/coresa_deps.busqueda.reconstruir` encola la reconstrucción del índice de la barra
(`frappe.utils.global_search.rebuild_for_doctype`) para Lead, Contact y Customer. Solo Sales Master Manager
y System Manager; cualquier otro recibe PermissionError. Pruebas: `python3 -m unittest tests/test_busqueda.py`.

## License

MIT
