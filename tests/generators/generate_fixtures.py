import json
from pathlib import Path

import jsonref
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "vendor/authentik/schema.yml"
OUTPUT = ROOT / "tests/unit/fixtures"

METHODS = {"get", "post", "put", "patch", "delete"}

FORMATS = {
    "uuid": "00000000-0000-4000-8000-000000000001",
    "date-time": "2026-01-01T00:00:00Z",
    "date": "2026-01-01",
    "time": "12:00:00",
    "email": "test@example.com",
    "uri": "https://example.com",
    "url": "https://example.com",
    "hostname": "example.com",
    "ipv4": "192.0.2.1",
    "ipv6": "2001:db8::1",
    "byte": "dGVzdA==",
    "binary": "test",
    "password": "test-password",
}

FIELD_VALUES = {
    "username": "test-user",
    "name": "Test Resource",
    "slug": "test-resource",
    "description": "Generated test fixture",
    "email": "test@example.com",
    "code": "validation_error",
    "detail": "An example API response",
    "non_field_errors": "An example validation error",
    "is_active": True,
    "is_superuser": False,
    "is_staff": False,
    "count": 1,
    "next": None,
    "previous": None,
}


def generate_example(schema, name="value", depth=0):
    """Generate a deterministic example from an OpenAPI schema."""

    if depth > 20:
        raise ValueError(f"Maximum schema depth exceeded: {name}")

    if not isinstance(schema, dict):
        return None

    # Prefer values explicitly defined in the specification.
    for key in ("example", "const", "default"):
        if key in schema:
            return schema[key]

    if schema.get("enum"):
        return schema["enum"][0]

    # Handle alternative schemas.
    for key in ("oneOf", "anyOf"):
        if schema.get(key):
            alternatives = schema[key]

            selected = next(
                (item for item in alternatives if item.get("type") != "null"),
                alternatives[0],
            )

            return generate_example(selected, name, depth + 1)

    # Merge composed object schemas.
    if "allOf" in schema:
        result = {}

        for item in schema["allOf"]:
            value = generate_example(item, name, depth + 1)

            if isinstance(value, dict):
                result.update(value)
            else:
                raise ValueError(f"Unsupported non-object allOf: {name}")

        return result

    schema_type = schema.get("type")

    # Handle OpenAPI 3.1 nullable type declarations.
    if isinstance(schema_type, list):
        schema_type = next(
            (item for item in schema_type if item != "null"),
            "null",
        )

    # Objects
    if schema_type == "object" or "properties" in schema:
        result = {}

        for key, value in schema.get("properties", {}).items():
            if value.get("writeOnly", False):
                continue

            result[key] = generate_example(value, key, depth + 1)

        return result

    # Arrays
    if schema_type == "array":
        count = max(1, schema.get("minItems", 0))

        if "maxItems" in schema:
            count = min(count, schema["maxItems"])

        return [
            generate_example(
                schema.get("items", {}),
                name,
                depth + 1,
            )
            for _ in range(count)
        ]

    # Strings
    if schema_type == "string":
        if (
            schema.get("nullable", False)
            or (isinstance(schema.get("type"), list) and "null" in schema["type"])
        ) and name in ("next", "previous"):
            return None

        value = FORMATS.get(schema.get("format"))

        if value is None:
            value = FIELD_VALUES.get(name)

        if not isinstance(value, str):
            value = f"test_{name}"

        min_length = schema.get("minLength", 0)
        max_length = schema.get("maxLength")

        if len(value) < min_length:
            value = value.ljust(min_length, "x")

        if max_length is not None:
            value = value[:max_length]

        return value

    # Integers and numbers
    if schema_type in ("integer", "number"):
        value = FIELD_VALUES.get(name, 1)

        if isinstance(value, bool):
            value = 1

        if not isinstance(value, (int, float)):
            value = 1

        if "minimum" in schema:
            value = max(value, schema["minimum"])

        if "maximum" in schema:
            value = min(value, schema["maximum"])

        if schema_type == "integer":
            return int(value)

        return float(value)

    # Booleans
    if schema_type == "boolean":
        value = FIELD_VALUES.get(name, False)
        return value if isinstance(value, bool) else False

    # Null values
    if schema_type == "null":
        return None

    # Unconstrained objects or unspecified schemas
    return {}


def extract_response(media):
    """Extract a documented example or generate a synthetic one."""

    if "example" in media:
        return media["example"]

    for example in media.get("examples", {}).values():
        if isinstance(example, dict) and "value" in example:
            return example["value"]

    if "schema" in media:
        return generate_example(media["schema"])

    raise ValueError("No example or response schema available")


def write_fixture(operation_id, filename, data):
    """Write a JSON fixture to its operation directory."""

    directory = OUTPUT / operation_id
    directory.mkdir(parents=True, exist_ok=True)

    destination = directory / filename

    destination.write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n",
        encoding="utf-8",
    )


def generate_empty_variant(data):
    """Generate an empty variant of a collection response."""

    if isinstance(data, list):
        return []

    if not isinstance(data, dict):
        return None

    if "results" not in data:
        return None

    if not isinstance(data["results"], list):
        return None

    result = dict(data)
    result["results"] = []

    if "count" in result:
        result["count"] = 0

    if "next" in result:
        result["next"] = None

    if "previous" in result:
        result["previous"] = None

    # Authentik may use a nested pagination object.
    if isinstance(result.get("pagination"), dict):
        pagination = dict(result["pagination"])

        for key in ("count", "total_pages", "end_index"):
            if key in pagination:
                pagination[key] = 0

        for key in ("next", "previous"):
            if key in pagination:
                pagination[key] = 0

        if "start_index" in pagination:
            pagination["start_index"] = 0

        result["pagination"] = pagination

    return result


def main():
    if not SCHEMA.is_file():
        raise FileNotFoundError(f"OpenAPI specification not found: {SCHEMA}")

    print(f"Schema: {SCHEMA}")
    print(f"Output: {OUTPUT}")
    print()

    with SCHEMA.open(encoding="utf-8") as file:
        raw_spec = yaml.safe_load(file)

    spec = jsonref.replace_refs(
        raw_spec,
        proxies=False,
        lazy_load=False,
    )

    generated = 0
    skipped = 0
    failed = 0

    for _path, operations in sorted(spec["paths"].items()):
        for method, operation in sorted(operations.items()):
            if method not in METHODS:
                continue

            operation_id = operation.get("operationId")

            if not operation_id:
                skipped += 1
                continue

            responses = operation.get("responses", {})

            for status, response in sorted(
                responses.items(),
                key=lambda item: str(item[0]),
            ):
                status = str(status)

                try:
                    content = response.get("content", {})

                    # HTTP responses without a body.
                    if status == "204":
                        write_fixture(
                            operation_id,
                            f"{status}.json",
                            None,
                        )

                        generated += 1
                        print(f"[OK] {operation_id}: {status}")
                        continue

                    media = content.get("application/json")

                    if media is None:
                        skipped += 1
                        continue

                    data = extract_response(media)

                    write_fixture(
                        operation_id,
                        f"{status}.json",
                        data,
                    )

                    generated += 1
                    print(f"[OK] {operation_id}: {status}")

                    # Generate empty variants for successful
                    # collection responses.
                    if status == "200":
                        empty = generate_empty_variant(data)

                        if empty is not None:
                            write_fixture(
                                operation_id,
                                f"{status}_empty.json",
                                empty,
                            )

                            generated += 1
                            print(f"[OK] {operation_id}: {status}_empty")

                except Exception as exc:
                    failed += 1
                    print(f"[FAILED] {operation_id}: {status}: {exc}")

    print()
    print("=" * 50)
    print("Fixture generation complete")
    print("=" * 50)
    print(f"Generated : {generated}")
    print(f"Skipped   : {skipped}")
    print(f"Failed    : {failed}")
    print(f"Output    : {OUTPUT}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
