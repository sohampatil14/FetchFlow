import csv
import json
import logging
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

log = logging.getLogger(__name__)


class Storage:
    def __init__(self, config):

        self.directory = Path(config.get("directory", "./output"))
        self.directory.mkdir(parents=True, exist_ok=True)

    def save(self, records, config):

        output_format = config["format"].lower()
        filename = config["file"]
        is_bulk = config.get("bulk", False)

        if output_format not in ("csv", "json", "xml"):
            raise ValueError(f"Unsupported output format: {output_format}")

        # Prevent writing outside the configured output directory
        relative_path = Path(filename)

        if relative_path.is_absolute() or ".." in relative_path.parts:
            raise ValueError("Output filename must stay inside output directory")

        datetime_suffix = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
        output_path = (
            self.directory / f"{relative_path.stem}_{datetime_suffix}{relative_path.suffix}"
        )

        if is_bulk:
            i = 1
            while output_path.exists():
                output_path = self.directory / f"{relative_path.stem}_{i}{relative_path.suffix}"
                i += 1

        if output_format == "csv":
            self.save_csv(records, output_path)

        elif output_format == "json":
            self.save_json(records, output_path)

        elif output_format == "xml":
            self.save_xml(records, output_path)

        log.info("Saved %d records to %s", len(records), output_path)

    # def save_csv(self, records, path):
    #     with open(path, "w", newline="", encoding="utf-8-sig") as file:
    #         writer = csv.writer(file)
    #         writer.writerow(["value"])
    #         for record in records:
    #             writer.writerow([record])

    def save_json(self, records, path):

        with open(path, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=4, ensure_ascii=False)

    def save_xml(self, records, path):

        root = ET.Element("results")

        for record in records:
            item = ET.SubElement(root, "item")

            item.text = "" if record is None else str(record)

        tree = ET.ElementTree(root)

        ET.indent(tree, space="    ")

        tree.write(path, encoding="utf-8", xml_declaration=True)

    def save_csv(self, records, path):

        with open(path, "w", newline="", encoding="utf-8") as file:
            if not records:
                return

            # Structured records: one dictionary per table row
            if isinstance(records[0], dict):
                fieldnames = list(dict.fromkeys(key for record in records for key in record.keys()))

                dict_writer = csv.DictWriter(
                    file,
                    fieldnames=fieldnames,
                    extrasaction="ignore",
                    quoting=csv.QUOTE_ALL,
                )

                dict_writer.writeheader()
                dict_writer.writerows(records)

            else:
                csv_writer = csv.writer(file)
                csv_writer.writerow(["value"])

                for record in records:
                    csv_writer.writerow([record])
