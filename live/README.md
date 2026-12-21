# Live check

This fork's default branch is `live-check`, so GitHub runs the scheduled workflow
`.github/workflows/live-check.yml` (daily, and by hand from the Actions tab). `main` mirrors upstream.

The workflow checks out upstream's current code and runs `test_live.py`: real searches with the
Bokkilden and Forrigebok providers, and a check that neither is marked broken or retired in
upstream's `index.json`.

Repository secrets:

- `FORRIGEBOK_CONTACT_EMAIL` (required): the contact email Forrigebok asks every client for.
- `DISCORD_WEBHOOK` (optional): posts a message when a run fails. GitHub's failure email is sent either way.

Run it locally from the repository root:

```sh
scripts/make_stub.sh /tmp/stub
FORRIGEBOK_CONTACT_EMAIL=you@example.org UPSTREAM_DIR=. PYTHONPATH=/tmp/stub python -m pytest -v live/
```
