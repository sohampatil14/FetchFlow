class XPathExtractor:

    def __init__(self, page):
        self.page = page

    async def extract(self, config):

        xpath = config["xpath"]
        extraction_type = config["type"].lower()
        match_mode = config.get("match", "first").lower()

        if extraction_type not in ("text", "html", "attribute"):
            raise ValueError(
                f"Unsupported extraction type: {extraction_type}"
            )

        if match_mode not in ("first", "all"):
            raise ValueError(
                f"Unsupported match mode: {match_mode}"
            )

        if extraction_type == "attribute" and not config.get("attribute"):
            raise ValueError(
                "Attribute name is required for attribute extraction"
            )

        locator = self.page.locator(f"xpath={xpath}")

        # Wait for at least one matching element
        await locator.first.wait_for(state="attached")

        count = await locator.count()

        if match_mode == "first":
            count = 1

        results = []

        for index in range(count):

            element = locator.nth(index)

            if extraction_type == "text":

                value = await element.inner_text()

            elif extraction_type == "html":

                # Includes the matched element itself
                value = await element.evaluate(
                    "(element) => element.outerHTML"
                )

            elif extraction_type == "attribute":

                value = await element.get_attribute(
                    config["attribute"]
                )

            results.append(value)

        return results