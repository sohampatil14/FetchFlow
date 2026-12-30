import logging

from playwright.async_api import async_playwright

log = logging.getLogger(__name__)


class BrowserConnector:
    def __init__(self, config):
        self.config = config
        self.playwright = None
        self.browser = None
        self.page = None

    async def start(self):
        log.info("Starting Firefox browser (headless=%s)", self.config.get("headless", True))
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.firefox.launch(
            headless=self.config.get("headless", True)
        )

    async def navigate(self, url, new_tab=True, wait_until="domcontentloaded"):
        log.info("Navigating to %s", url)
        if self.browser is None:
            raise RuntimeError("Browser has not been started")
        if new_tab:
            context = await self.browser.new_context()
            self.page = await context.new_page()
        if self.page is None:
            raise RuntimeError("No browser page is available; navigate with new_tab=True first")
        response = await self.page.goto(url, wait_until=wait_until)
        if response and response.status >= 400:
            log.error("Website returned HTTP %s: %s", response.status, url)
            raise RuntimeError(f"Website returned HTTP {response.status}: {url}")

    async def close(self):
        log.info("Closing browser")
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
