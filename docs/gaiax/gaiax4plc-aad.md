# Federated Catalog Upload

Upload domain OWL and SHACL files to a Gaia-X Federated Catalog using `omb/uploaders/fc_upload_with_update.py`.

## Prerequisites

Install the optional `publish` extra (which adds `keycloak_client` and `requests`):

```bash
pip install 'ontology-management-base[publish]'
# or in a local checkout:
uv run --extra publish python -m omb.uploaders.fc_upload_with_update
```

## Environment Variables

- `FOLDER_TO_UPLOAD`: domain folder under `artifacts/`
- `FEDERATED_CATALOGUE_URL`: Federated Catalog endpoint URL
- `DRY_RUN`: set to `true` to preview without writing
- `KEYCLOAK_USER` and `KEYCLOAK_PASSWORD`: Keycloak user credentials
- `KEYCLOAK_CLIENT_SECRET_KEY`: Keycloak client secret
- `KEYCLOAK_CLIENT_ID`, `KEYCLOAK_REALM_NAME`, and `KEYCLOAK_SERVER_URL`: optional Keycloak overrides

## Example

```bash
export FOLDER_TO_UPLOAD=hdmap
export FEDERATED_CATALOGUE_URL=https://fc-server.gxfs.gx4fm.org
export DRY_RUN=true

uv run --extra publish python -m omb.uploaders.fc_upload_with_update
```

The uploader authenticates through Keycloak, checks existing schemas, and creates or updates OWL and SHACL files accordingly. GitHub Actions also exposes this flow as a manual workflow in `.github/workflows/ops-fc-upload.yml`.
