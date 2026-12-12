# Headless HTTP API

Generate a random 64-character hexadecimal job key once per submission. Send it in `X-Builder-Job` on every request for that job. The TOML contains the credit token. Send the POST to `/api/build/toml` using either of these content types.

| Content type | Request body |
| --- | --- |
| `application/toml` | Send the UTF-8 project text directly for a self-contained project such as a membrane. The exported name is `project.toml`. |
| `application/json` | Send an object with `project` (filename stem), `toml` (complete TOML text) and optional `files` (an object mapping each referenced relative filename to its UTF-8 contents). The [client](src/molar_builder_mcp/client.py) constructs this request. |

For a self-contained project, a shell client can submit the TOML directly. This example submits a paid build to the production service.

```sh
origin=https://molar-builder-rust-production-439771002960.europe-west1.run.app
job=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
curl --fail-with-body -H "X-Builder-Job: $job" -H 'Content-Type: application/toml' \
    --data-binary @membrane.toml "$origin/api/build/toml"
```

The POST waits for computation. A response of `{"ready":true}` means that the archive is available. Use the same key to download and verify the result before acknowledging it.

```sh
curl --fail -H "X-Builder-Job: $job" "$origin/api/result/assembly.zip" -o membrane.zip &&
    python3 -m zipfile -t membrane.zip &&
    curl --fail -X POST -H "X-Builder-Job: $job" "$origin/api/received"
```

`GET /api/result/progress` returns the job's timestamped progress messages, including any minimization limit. HTTP 503 indicates a busy worker. HTTP 422 includes a diagnostic and, after a failed computation, a credit notice. Invalid plans and busy responses do not consume credit. The deployed service limits the entire request to 32 MiB. A repeated POST with the same key and payload can retrieve a cached build. A response of `{"expired":true}` means the archive is no longer available. Acknowledgment releases the server's copy.
