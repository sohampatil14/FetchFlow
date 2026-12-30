from playwright.async_api import async_playwright


class BrowserConnector:

    def __init__(self, config):
        self.config = config
        self.playwright = None
        self.browser = None
        self.page = None

    async def start(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.firefox.launch(headless=self.config.get("headless", True))
        context = await self.browser.new_context()
        # self.page = await context.new_page()
        # self.page.set_default_timeout(self.config.get("timeout", 30000))

    async def navigate(self, url, new_tab=True, wait_until="domcontentloaded"):
        if new_tab:
            context = await self.browser.new_context()
            self.page = await context.new_page()
        response = await self.page.goto(url, wait_until=wait_until)
        if response and response.status >= 400:
            raise RuntimeError(f"Website returned HTTP {response.status}: {url}")

    async def close(self):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
