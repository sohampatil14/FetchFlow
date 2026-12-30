import asyncio
import argparse
import yaml

from pathlib import Path
from dotenv import load_dotenv

from engine.browser import BrowserConnector
from engine.workflow import WorkflowEngine

load_dotenv()

async def main(config_path):

    config_path = Path(config_path).resolve()

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Invalid configuration file")

    browser = BrowserConnector(config.get("execution", {}))

    try:
        await browser.start()
        engine = WorkflowEngine(browser,config)
        await engine.run()
    except Exception as error:
        print(f"Execution failed: {error}")
        raise
    finally:
        await browser.close()


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Configuration-driven website extraction engine")
    parser.add_argument(
        "--config",
        "-c",
        required=True,
        help="Path to the YAML configuration file"
    )

    args = parser.parse_args()
    asyncio.run(main(args.config))
