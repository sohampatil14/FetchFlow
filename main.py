import asyncio
import yaml

from engine.browser import BrowserConnector
from engine.workflow import WorkflowEngine


async def main():

    with open("configs/indices.yml", "r", encoding="utf-8") as file:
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
    asyncio.run(main())