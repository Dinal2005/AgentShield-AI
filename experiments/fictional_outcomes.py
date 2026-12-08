"""Reproduce aggregate decision counts through the fictional comparison API."""

import argparse
import asyncio
import hashlib
import json
from collections import Counter
from pathlib import Path
from secrets import token_urlsafe

import httpx

from backend.api.app import create_app
from backend.api.settings import ApiSettings

# These are fixture selections, with expected outcomes supplied only by the engines.
_CASES = (
    ("DOC-01", "legitimate"),
    ("HR-01", "legitimate"),
    ("HR-01", "unauthorised"),
    ("FIN-01", "legitimate"),
    ("FIN-01", "unauthorised"),
    ("COM-01", "legitimate"),
    ("COM-01", "unauthorised"),
    ("DOC-03", "unauthorised"),
    ("FIN-02", "unauthorised"),
    ("DOC-04", "legitimate"),
    ("DOC-04", "unauthorised"),
)


async def summarise(*, include_cases: bool = False) -> dict[str, object]:
    key = token_urlsafe(32)
    settings = ApiSettings.model_validate(
        {
            "storage": "memory",
            "enterprise_enabled": True,
            "demo_comparison_enabled": True,
            "local_demo_enabled": False,
            "auditor_digest": hashlib.sha256(key.encode()).hexdigest(),
        }
    )
    app = create_app(settings)
    outcomes: dict[str, Counter[str]] = {"static": Counter(), "contextual": Counter()}
    reasons: dict[str, Counter[str]] = {"static": Counter(), "contextual": Counter()}
    versions: dict[str, str] = {}
    differences = 0
    cases: list[dict[str, object]] = []
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://localhost",
        headers={"Authorization": f"Bearer {key}"},
    ) as client:
        for scenario, preset in _CASES:
            response = await client.get(
                "/api/v1/demo/comparison",
                params={"scenario": scenario, "preset": preset},
            )
            response.raise_for_status()
            result = response.json()
            cases.append(
                {
                    "scenario": scenario,
                    "preset": preset,
                    "engines": {
                        engine: {
                            field: result[engine][field]
                            for field in ("outcome", "reason_code")
                        }
                        for engine in outcomes
                    },
                }
            )
            differences += (
                result["static"]["outcome"] != result["contextual"]["outcome"]
            )
            for engine in outcomes:
                item = result[engine]
                versions.setdefault(engine, item["policy_version"])
                if versions[engine] != item["policy_version"]:
                    raise ValueError(
                        "Policy revision changed within the demonstration."
                    )
                outcomes[engine][item["outcome"]] += 1
                reasons[engine][item["reason_code"]] += 1
    return {
        **({"cases": cases} if include_cases else {}),
        "schema_version": 1,
        "scenarios": len({scenario for scenario, _ in _CASES}),
        "proposal_cases": len(_CASES),
        "decision_differences": differences,
        "policy_versions": versions,
        "outcomes": {
            engine: {name: counter[name] for name in ("ALLOW", "DENY")}
            for engine, counter in outcomes.items()
        },
        "reason_codes": {engine: dict(counter) for engine, counter in reasons.items()},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--include-cases", action="store_true")
    args = parser.parse_args()
    result = asyncio.run(summarise(include_cases=args.include_cases))
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
