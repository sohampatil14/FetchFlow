# FetchFlow

FetchFlow runs XPath extraction jobs from YAML configuration files. Use `--config` for one file or `--folder` for all YAML files in a directory.

## Run locally

```powershell
uv sync
uv run playwright install firefox
uv run python src/main.py --config assets/configs/2_indices_master.yaml
```

The bulk config at `assets/configs/1_indices.yaml` reads URLs from `assets/urls/indices.txt`; provide that file before running it.

## Checks

```powershell
uv sync --all-groups
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy src
uv run python -m unittest discover -s tests
```

The CLI integration tests use the live NSE configs. Set `FETCHFLOW_SKIP_LIVE_TESTS=1` to skip those tests in offline CI; the storage unit test still runs.

## Docker

Build and run the image with a mounted config directory:

```powershell
docker build -t fetchflow .
docker run --rm -v "${PWD}/assets/output:/app/assets/output" fetchflow --config /app/assets/configs/2_indices_master.yaml
```

Config output paths are interpreted inside the container. For bulk jobs, mount the URL file at the path referenced by the config.

## Deployment artifacts

The GitHub Actions workflow creates a Linux executable, a `.pex` archive, an RPM, a Windows `.exe`, and builds the Docker image. The executable, PEX, RPM, and EXE are uploaded as workflow artifacts. The PEX and native executables still require a compatible Playwright Firefox installation on the deployment host.
