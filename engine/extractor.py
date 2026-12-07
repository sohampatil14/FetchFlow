
class XPathExtractor:

    def __init__(self, page):
        self.page = page

    async def extract(self, config):

        xpath = config["xpath"]
        extraction_type = config["type"].lower()
        match_mode = config.get("match", "first").lower()

        if extraction_type not in (
            "text", "html", "attribute", "table"
        ):
            raise ValueError(
                f"Unsupported extraction type: {extraction_type}"
            )

        if match_mode not in ("first", "all"):
            raise ValueError(
                f"Unsupported match mode: {match_mode}"
            )

        locator = self.page.locator(f"xpath={xpath}")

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
                value = await element.evaluate(
                    "(element) => element.outerHTML"
                )

            elif extraction_type == "attribute":
                attribute = config.get("attribute")

                if not attribute:
                    raise ValueError(
                        "Attribute name is required"
                    )

                value = await element.get_attribute(attribute)

            elif extraction_type == "table":
                results = await self.extract_table(
                    element,
                    config
                )

        return results

    async def extract_table(self, table, config):

        # Get all rows belonging to the table
        rows = await table.locator(
            "xpath=.//tr"
        ).all()

        if not rows:
            return []

        # Determine whether the first row contains headers
        header_row = config.get("header_row", True)

        headers = []

        if header_row:

            header_cells = await rows[0].locator(
                "xpath=./th | ./td"
            ).all()

            for index, cell in enumerate(header_cells):
                text = await cell.inner_text()
                header = " ".join(text.split())

                headers.append(
                    header if header else f"column_{index + 1}"
                )

            data_rows = rows[1:]

        else:
            first_row_cells = await rows[0].locator(
                "xpath=./th | ./td"
            ).all()

            headers = [
                f"column_{i + 1}"
                for i in range(len(first_row_cells))
            ]

            data_rows = rows

        # Ensure column names are unique
        unique_headers = []
        seen = {}

        for header in headers:
            seen[header] = seen.get(header, 0) + 1

            if seen[header] > 1:
                header = f"{header}_{seen[header]}"

            unique_headers.append(header)

        headers = unique_headers

        records = []

        for row in data_rows:

            cells = await row.locator(
                "xpath=./th | ./td"
            ).all()

            values = []

            for cell in cells:
                text = await cell.inner_text()
                values.append(" ".join(text.split()))

            # Skip empty rows
            if not any(values):
                continue

            record = {}

            for index, header in enumerate(headers):
                record[header] = (
                    values[index] if index < len(values) else ""
                )

            records.append(record)

        return records
