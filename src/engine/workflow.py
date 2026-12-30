import time
import logging
from engine.extractor import XPathExtractor
from engine.storage import Storage

log = logging.getLogger(__name__)

class WorkflowEngine:

    def __init__(self, browser, config):
        self.browser = browser
        self.config = config
        self.storage = Storage(config["output"])
        self.extractor = None # Will be initialized after navigating to the page

    async def bulk_handler(self, source, extraction, output):
        url_file_path = source["url_file"]
        with open(url_file_path, "r", encoding="utf-8") as file:
            urls = [line.strip() for line in file if line.strip()]
        
        log.info("Found %d URLs in %s", len(urls), url_file_path)

        for url in urls:
            await self.run_main_flow(url, source, extraction, output)

    async def run_main_flow(self, url, source, extraction, output):
        log.info("Opening website: %s", url)
        await self.browser.navigate(url, source.get("wait_until", "domcontentloaded"))

        time.sleep(extraction.get("wait", 5))  # Wait for the page to load completely (adjust as needed)

        self.extractor = XPathExtractor(self.browser.page)

        log.info("Extracting XPath: %s", extraction['xpath'])
        records = await self.extractor.extract(extraction)
        
        log.info("Extracted %d records", len(records))
        self.storage.save(records, output)
        
        log.info("Workflow completed successfully")

    def validate_config(self, config):
        required_keys = ["source", "extraction", "output"]
        for key in required_keys:
            if key not in config:
                raise ValueError(f"Missing required configuration key: {key}")

        if config["source"].get("bulk"):
            if "url_file" not in config["source"]:
                raise ValueError("Missing 'url_file' key in source configuration for bulk mode")
            else:
                return True, True
        
        return True, False

    async def run(self):
        source = self.config["source"]
        extraction = self.config["extraction"]
        output = self.config["output"]

        valid_config, is_bulk = self.validate_config(self.config)

        if not valid_config:
            raise ValueError("Invalid configuration")
        
        if is_bulk:
            await self.bulk_handler(source, extraction, output)
        else:
            await self.run_main_flow(source["url"], source, extraction, output)

        
