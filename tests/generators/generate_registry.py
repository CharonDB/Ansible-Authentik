import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "vendor/authentik/schema.yml"
OUTPUT = ROOT / "tests/unit/response_registry.json"

METHODS = {"get", "post", "put", "patch", "delete"}


def extract_model(schema):
    ref = schema.get("$ref", "")

    if ref.startswith("#/components/schemas/"):
        return {
            "model": ref.split("/")[-1],
            "array": False,
        }

    if schema.get("type") == "array":
        item = extract_model(schema.get("items", {}))

        if item:
            item["array"] = True
            return item

    return None


def main():
    with SCHEMA.open(encoding="utf-8") as file:
        spec = yaml.safe_load(file)

    registry = {}

    for _path, operations in spec["paths"].items():
        for method, operation in operations.items():
            if method not in METHODS:
                continue

            operation_id = operation.get("operationId")

            if not operation_id:
                continue

            models = {}

            for status, response in operation.get("responses", {}).items():
                media = response.get("content", {}).get("application/json", {})

                model = extract_model(media.get("schema", {}))

                if model:
                    models[str(status)] = model

            if models:
                registry[operation_id] = models

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(registry, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    print(f"Registered {len(registry)} operations")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
