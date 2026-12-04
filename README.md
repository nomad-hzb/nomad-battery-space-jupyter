# nomad-battery-space-jupyter

Voila dashboards for batch registration of Battery Space samples in NOMAD
(electrode, electrolyte, separator, coin cell).

## Layout

| Path | Contents |
|---|---|
| `notebooks/*_sample_registration.ipynb` | Production notebooks. Run on the server in Voila (NORTH tool `voila`). |
| `notebooks/*_sample_registration_local.ipynb` | Local copies for development and testing against a local NOMAD. **Gitignored**, because they contain the PAT. |
| `utilities/` | Shared code: API client (`api_calls.py`), columns and CSS (`constants.py`), helper functions. |
| `notebooks/create_new_pat_locally.ipynb` | Creates a PAT for the `_local` notebooks, checks a PAT and lists your existing PATs. |

Production and `_local` versions differ only in the **"API Configuration"** cell:

- **Production:** URL and token come from the environment variables `NOMAD_CLIENT_URL` and `NOMAD_CLIENT_ACCESS_TOKEN`. NOMAD sets both automatically when it starts the Voila container. Do not hardcode a URL: the public address is not reachable from the container on the server.
- **Local:** `API_URL = 'http://localhost:8000/nomad-oasis/api/v1'` and a PAT in `os.environ['NOMAD_PAT']`.

So make code changes in both versions and never overwrite the API cell.

---

## Run locally

```bash
# 1. Start NOMAD locally (separate terminal, keep it running)
cd ~/nomad/nomad-distro-dev-gui-rc2
uv run poe start

# 2. Open a notebook in Voila (second terminal)
cd ~/nomad/nomad-battery-space-jupyter
.venv/bin/voila notebooks/electrolyte_sample_registration_local.ipynb
```

Voila opens `http://localhost:8866`. After any change to the notebook or to `utilities/`, just **reload the page**: Voila re-executes the notebook on every page load.

If you get `401 Unauthorized`, the PAT has expired. See [Create a new PAT](#create-a-new-pat).

---

## One-time setup

Create the Python environment with all packages (`jupyter`, `voila`, `ipyaggrid`, `pandas`, …):

```bash
cd ~/nomad/nomad-battery-space-jupyter
uv sync --no-install-project
```

`--no-install-project` is required because the repo itself is not an installable package. Without it, `uv sync` fails with "Multiple top-level packages discovered".

**Kernel in VS Code:** open a notebook → "Select Kernel" → "Python Environments" → `.venv` (Python 3.12) from this repo.

---

## Create a new PAT

The `_local` notebooks authenticate against the local NOMAD with a **Personal Access Token (PAT)**. A PAT expires after the given number of days (default: 30). A PAT from the local NOMAD only works locally, not on the test or production server.

Use `notebooks/create_new_pat_locally.ipynb`. It works with the HZB central account login (AAI), no NOMAD password needed:

1. Start NOMAD locally (see above).
2. Log in to NOMAD in the browser (e.g. the test server or `http://localhost:8000`), open the dev tools (F12) → **Network**, click around so API requests appear, select a request to `.../api/v1/...` and copy the `Authorization` request header value **after** `Bearer ` (starts with `eyJ`). This access token is only valid for a limited time.
3. Open `create_new_pat_locally.ipynb` with the `.venv` kernel and run the cells. The first cell asks for the access token (input field, not saved in the notebook).
4. Copy the printed `raw_token` (starts with `nomad_pat_`). **It is shown only once.**

The notebook also checks the new PAT and can list all your existing PATs with their expiry dates.

> Before committing `create_new_pat_locally.ipynb`: **Clear All Outputs**, otherwise the PAT ends up in git.

### Set and check the PAT

In **every** `_local` notebook you use, in the first code cell:

```python
os.environ['NOMAD_PAT'] = 'nomad_pat_...'
```

Check that it works (200 = OK, 401 = invalid or expired):

```bash
curl -s -o /dev/null -w "%{http_code}\n" \
  -H "Authorization: Bearer nomad_pat_..." \
  "http://localhost:8000/nomad-oasis/api/v1/uploads?page_size=1"
```

Or use section "2. Check a PAT" in `create_new_pat_locally.ipynb`.

> The PAT is stored in plain text in the `_local` notebooks. They are gitignored, but still **never** upload them to a NOMAD upload and never copy the PAT into the production notebooks.

---

## Testing

1. Reload the Voila page and select an upload.
2. Check that the reference dropdowns are filled (e.g. "Electrolyte Stock (Reference)"). If a list cannot be loaded or is empty, a yellow warning with the reason appears above the grid.
3. Enter a few rows → "Upload & Process" → check the entries in the NOMAD GUI.
4. Test a small window (narrow the browser window or F12 → device toolbar): the horizontal scrollbar must sit directly below the grid.

Without a browser, e.g. after larger changes to `utilities/`, you can execute all cells once:

```bash
cd ~/nomad/nomad-battery-space-jupyter/notebooks
../.venv/bin/jupyter nbconvert --to notebook --execute \
  electrolyte_sample_registration_local.ipynb --output-dir /tmp --output test_run.ipynb
```

This only covers what runs on startup (loading uploads, building widgets). The grid logic runs after an upload is selected and has to be tested in the browser.

**Test a production notebook locally:** simulate the container environment, then it runs against the local NOMAD:

```bash
NOMAD_CLIENT_URL=http://localhost:8000/nomad-oasis/api \
NOMAD_CLIENT_ACCESS_TOKEN=nomad_pat_... \
.venv/bin/voila notebooks/electrolyte_sample_registration.ipynb
```

---

## Deploy to the server

1. Upload the production notebooks **and** `utilities/` together to the Voila upload on the server. They depend on each other; updating only one of them causes errors.
2. Click the rocket in NOMAD or reload the open Voila page. The container does not need a restart.

Restart (stop the server in the hub, then open it again via the rocket) only if:
- the container has been running for more than 24 h, because then `NOMAD_CLIENT_ACCESS_TOKEN` has expired and you get 401, or
- the notebooks are in an upload that did not exist when the container was started.

---

## Optional: locally via NOMAD/NORTH (rocket)

Only needed to test the full flow as on the server. For normal work on the notebooks, running Voila directly is enough (see above).

```bash
cd ~/nomad/nomad-distro-dev-gui-rc2
uv run poe hub     # in addition to `uv run poe start`, needs Docker
```

- The first click after a fresh hub start often gives "500: Unhandled error starting server" or "Spawn failed". Close the hub tab and click the **rocket in NOMAD again**, not "restart server" on the hub page.
- Via the rocket, **only the production notebooks** work. A `_local` notebook inside the container cannot reach `localhost:8000`, because `localhost` there is the container itself.

---

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `401 Unauthorized` locally | PAT expired → [create a new PAT](#create-a-new-pat) |
| `Connection refused` on `localhost:8000` | Local NOMAD is not running (`uv run poe start`), or a `_local` notebook was opened via the rocket inside the container |
| `RuntimeError: NOMAD_CLIENT_URL is not set` | Production notebook started outside NOMAD → use the `_local` version or simulate the environment (see [Testing](#testing)) |
| `ModuleNotFoundError: ipyaggrid` | Wrong kernel or empty `.venv` → `uv sync --no-install-project`, select the `.venv` kernel |
| Yellow warning "Could not load … 500 Server Error" | Server problem, e.g. after the Elasticsearch index was rebuilt → reprocess the uploads on the server |
| Yellow warning "No … entries found" | No visible entries of that type, or the schema name (`m_def`) changed in the plugin |
| Timeout on the public server address | Not reachable from the container on the server → don't hardcode the URL, use `NOMAD_CLIENT_URL` |
