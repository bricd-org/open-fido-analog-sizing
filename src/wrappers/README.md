# Wrappers

Thin shell wrappers around the `asz` CLI. Nothing here is required — they only
save typing `conda run -n gmid --no-capture-output ...` every time. They are an
internal convenience, which is why they live under `src/` rather than at the
repo root.

| Script | Purpose |
| --- | --- |
| `setup_env.ps1` / `setup_env.sh` | One-time setup: install the framework editable into the `gmid` conda environment, then run `asz doctor`. Re-run only when `pyproject.toml` dependencies change. |
| `asz.ps1` / `asz.sh` | Run the `asz` CLI inside the conda environment without activating it first. |

```powershell
powershell -ExecutionPolicy Bypass -File src\wrappers\setup_env.ps1
.\src\wrappers\asz.ps1 run example_ota_5t
```
```bash
./src/wrappers/setup_env.sh
./src/wrappers/asz.sh run example_ota_5t
```

Both `setup_env` variants resolve the repository root **two levels up from their
own location** and install that, so the folder can be moved only by fixing those
two lines. The `.sh` variants honour `ASZ_CONDA_ENV` if the environment is not
named `gmid`.

Once `conda activate gmid` is done, `asz ...` works directly and these wrappers
are unnecessary.
