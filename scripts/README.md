# Scripts

Thin convenience wrappers around the `asz` CLI. Nothing here is required — they
only save typing `conda run -n gmid --no-capture-output ...` every time.

| Script | Purpose |
| --- | --- |
| `setup_env.ps1` / `setup_env.sh` | One-time setup: install the framework editable into the `gmid` conda environment, then run `asz doctor`. Re-run only when dependencies change. |
| `asz.ps1` / `asz.sh` | Run the `asz` CLI inside the conda environment without activating it first. |

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1
.\scripts\asz.ps1 run example_ota_5t
```
```bash
./scripts/setup_env.sh
./scripts/asz.sh run example_ota_5t
```

The `.sh` variants honour `ASZ_CONDA_ENV` if the environment is not named
`gmid`. Once `conda activate gmid` is done, `asz ...` works directly and these
wrappers are unnecessary.
