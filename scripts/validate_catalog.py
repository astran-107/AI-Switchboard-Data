#!/usr/bin/env python3
"""Validate the AI Switchboard catalog without third-party dependencies."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


ALLOWED_PRICING = {"free", "freemium", "paid"}
ALLOWED_PRIVACY = {"friendly", "neutral", "avoid"}
REQUIRED_FIELDS = {
    "name",
    "website",
    "pricing",
    "privacy",
    "login_required",
    "best_for",
}


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("ais.json")
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"Catalog file not found: {path}")
        return 1
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}")
        return 1

    if not isinstance(catalog, dict) or not catalog:
        fail("The catalog root must be a non-empty JSON object.")
        return 1

    errors: list[str] = []
    seen_names: dict[str, str] = {}
    seen_websites: dict[str, str] = {}
    service_count = 0

    for category, services in catalog.items():
        if not isinstance(category, str) or not category.strip():
            errors.append("Category names must be non-empty strings.")
            continue
        if not isinstance(services, list):
            errors.append(f"Category '{category}' must contain an array.")
            continue

        for index, service in enumerate(services):
            service_count += 1
            label = f"{category}[{index}]"

            if not isinstance(service, dict):
                errors.append(f"{label} must be an object.")
                continue

            missing = REQUIRED_FIELDS - set(service)
            if missing:
                errors.append(f"{label} is missing: {', '.join(sorted(missing))}.")
                continue

            name = service["name"]
            if not isinstance(name, str) or not name.strip():
                errors.append(f"{label}.name must be a non-empty string.")
            else:
                key = name.strip().casefold()
                if key in seen_names:
                    errors.append(
                        f"Duplicate service name '{name}' in {label}; "
                        f"already used by {seen_names[key]}."
                    )
                else:
                    seen_names[key] = label

            website = service["website"]
            if not isinstance(website, str) or not website.strip():
                errors.append(f"{label}.website must be a non-empty URL.")
            else:
                parsed = urlsplit(website.strip())
                if parsed.scheme not in {"https", "http"} or not parsed.hostname:
                    errors.append(
                        f"{label}.website must be an absolute HTTP or HTTPS URL."
                    )
                else:
                    normalized = (
                        f"{parsed.scheme.lower()}://{parsed.netloc.lower()}"
                        f"{parsed.path.rstrip('/')}"
                    )
                    if normalized in seen_websites:
                        errors.append(
                            f"Duplicate website '{website}' in {label}; "
                            f"already used by {seen_websites[normalized]}."
                        )
                    else:
                        seen_websites[normalized] = label

            if service["pricing"] not in ALLOWED_PRICING:
                errors.append(
                    f"{label}.pricing must be one of: "
                    f"{', '.join(sorted(ALLOWED_PRICING))}."
                )

            if service["privacy"] not in ALLOWED_PRIVACY:
                errors.append(
                    f"{label}.privacy must be one of: "
                    f"{', '.join(sorted(ALLOWED_PRIVACY))}."
                )

            if not isinstance(service["login_required"], bool):
                errors.append(f"{label}.login_required must be true or false.")

            best_for = service["best_for"]
            if (
                not isinstance(best_for, list)
                or not best_for
                or any(not isinstance(tag, str) or not tag.strip() for tag in best_for)
            ):
                errors.append(
                    f"{label}.best_for must be a non-empty array of text tags."
                )

    if errors:
        for error in errors:
            fail(error)
        print(f"Catalog validation failed with {len(errors)} error(s).")
        return 1

    category_count = len(catalog)
    print(
        f"Catalog valid: {service_count} services across "
        f"{category_count} categories."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
