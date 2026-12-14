# AI Switchboard Catalog

The official data repository for **AI Switchboard Desktop**.

This repository keeps the AI service catalog and the domain list separate from the desktop application, so catalog data can be updated without publishing a new application build.

## Main files

| File | Purpose |
|---|---|
| `ais.json` | The current AI services catalog. This is the primary catalog file consumed by the application. |
| `domains.txt` | Generated domain list used by compatible domain-filtering features. |
| `index.html` | A small browser-based catalog viewer for GitHub Pages. |
| `assets/` | Styles and scripts required by the catalog viewer. |
| `scripts/validate_catalog.py` | Validates catalog structure and service metadata. |
| `.github/workflows/` | Validates catalog changes, publishes GitHub Pages, and refreshes the domain list. |

## Catalog format

The catalog is a JSON object whose top-level keys are categories. Each category contains a list of services.

```json
{
  "chatbot": [
    {
      "name": "Example AI",
      "website": "https://example.com",
      "pricing": "freemium",
      "privacy": "neutral",
      "login_required": true,
      "best_for": ["research", "writing"]
    }
  ]
}
```

Supported fields:

- `name`: Display name of the service.
- `website`: Absolute HTTP or HTTPS homepage URL.
- `pricing`: `free`, `freemium`, or `paid`.
- `privacy`: `friendly`, `neutral`, or `avoid`.
- `login_required`: Boolean value.
- `best_for`: A list of short use-case tags.

Keep service names and websites unique. Do not use display names as permanent application identifiers; the desktop application derives and manages its own stable provider IDs.

## Validate changes locally

Run:

```bash
python3 scripts/validate_catalog.py ais.json
```

The GitHub Actions workflows run catalog validation before accepting or publishing changes.

## GitHub Pages publishing

The deployment workflow validates the catalog and publishes this repository through GitHub Pages.

After creating your own repository and enabling GitHub Actions-based Pages deployment, the files will be available under your repository's Pages base address:

- `<PAGES_BASE_URL>/ais.json`
- `<PAGES_BASE_URL>/domains.txt`

Use the `ais.json` endpoint as the remote catalog URL in AI Switchboard Desktop.

The repository does not contain a hard-coded personal GitHub owner or a previous project's Pages URL.

## Domain list updates

`domains.txt` is refreshed automatically by GitHub Actions using the upstream hosts data source. The workflow validates the downloaded source and refuses to replace the current list with an empty or suspiciously small result.

See `THIRD_PARTY_NOTICES.md` for the required third-party data notice.

## License

See `LICENSE` and `THIRD_PARTY_NOTICES.md`. Required upstream license notices are retained.
