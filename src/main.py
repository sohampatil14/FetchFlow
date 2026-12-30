import argparse
import asyncio
import logging
from pathlib import Path

import yaml
from dotenv import load_dotenv

from engine.browser import BrowserConnector
from engine.workflow import WorkflowEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

load_dotenv()


async def main(config_path: str | Path) -> None:

    config_path = Path(config_path).resolve()

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    if config_path.is_dir():
        config_files = list(config_path.glob("*.yaml"))
        if not config_files:
            raise FileNotFoundError(
                f"No YAML configuration files found in directory: {config_path}"
            )
        log.info(f"Found {len(config_files)} configuration files in directory: {config_path}")
    else:
        config_files = [config_path]

    for config_path in sorted(config_files):
        with open(config_path, encoding="utf-8") as file:
            config = yaml.safe_load(file)

        log.info(f"Loaded configuration from {config_path}")

        if not isinstance(config, dict):
            raise ValueError("Invalid configuration file")

        browser = BrowserConnector(config.get("execution", {}))

        try:
            await browser.start()
            engine = WorkflowEngine(browser, config)
            await engine.run()
        except Exception:
            log.exception("Execution failed")
            raise
        finally:
            await browser.close()


def cli() -> None:
    parser = argparse.ArgumentParser(description="Configuration-driven website extraction engine")
    parser.add_argument(
        "--config", "-c", required=False, help="Path to the YAML configuration file"
    )

    parser.add_argument(
        "--folder",
        "-f",
        required=False,
        help="Path to the folder containing YAML configuration files",
    )

    args = parser.parse_args()

    if not args.config and not args.folder:
        parser.error("At least one of --config or --folder must be provided.")

    if args.config and args.folder:
        parser.error("Please provide only one of --config or --folder, not both.")

    execution_config = args.config or args.folder
    asyncio.run(main(execution_config))


if __name__ == "__main__":
    cli()
