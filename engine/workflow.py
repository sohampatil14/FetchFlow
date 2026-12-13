from time import time
from engine.extractor import XPathExtractor
from engine.storage import Storage


class WorkflowEngine:

    def __init__(self, browser, config):
        self.browser = browser
        self.config = config
        self.extractor = XPathExtractor(browser.page)
        self.storage = Storage(config["output"])

    async def run(self):
        source = self.config["source"]
        extraction = self.config["extraction"]
        output = self.config["output"]

        print(f"Opening website: {source['url']}")
        await self.browser.navigate(source["url"], source.get("wait_until", "domcontentloaded"))

        time.sleep(extraction.get("wait", 5))  # Wait for the page to load completely (adjust as needed)

        print(f"Extracting XPath: {extraction['xpath']}")
        records = await self.extractor.extract(extraction)
        
        print(f"Extracted {len(records)} records")
        self.storage.save(records, output)
        
        print("Workflow completed successfully")
