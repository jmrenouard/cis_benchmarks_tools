# Deploy and Connect the MCP Server

Read [MCP Contract](../../MCP_API_EXECUTOR_CONTRACT.md) before you start.

## Prerequisites

1. Make sure that Python `3.8+` exists on the host.
2. Clone `cis_benchmarks_tools` or install `cis-benchmarks-tools`.
3. Store database passwords in a local vault.

## Safety Instructions

**CAUTION:** Never pass `-p`, `--password`, or `--db-password` in client
arguments.
Command arguments expose plaintext passwords in process tables and logs.

**CAUTION:** Never commit client config files with live `CIS_DB_PASSWORD`
values.
Committed secrets grant unauthorized database access.

## Procedure

1. Validate the MCP server installation:

   ```bash
   python3 mcp_server.py --version
   python3 mcp_server.py --check
   python3 mcp_server.py --print-client-config
   ```

2. Open the MCP config file for your client:

   - Claude Desktop: `claude_desktop_config.json`
   - Cursor: `.cursor/mcp.json`
   - Antigravity: `mcp_config.json`

3. Register `cis-benchmarks` under `mcpServers`:

   ```json
   {
     "mcpServers": {
       "cis-benchmarks": {
         "command": "cis-mcp-server",
         "args": [],
         "env": {"CIS_DB_PASSWORD": "<vault-secret>"}
       }
     }
   }
   ```

4. If you run from source, set `"command": "python3"` and
   `"args": ["/abs/path/to/mcp_server.py"]`.

5. Inject `CIS_DB_PASSWORD` from your vault and restart the MCP client.

**NOTE:** The server exposes 5 read-only tools and 3 resources on stdio.

**NOTE:** `SecretSanitizer` masks passwords with `***` in outputs and traces.

## Verification

1. Send `initialize` and `tools/list` on stdio:

   ```bash
   printf '%s\n' \
     '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"verify","version":"1.0"}}}' \
     '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
     | python3 mcp_server.py
   ```

2. Confirm 5 tools with `readOnlyHint: true` and `destructiveHint: false`.
3. Call `cis_list_targets` from the client and confirm 18 targets appear.
4. Run the MCP test suite:

   ```bash
   python3 -m unittest tests/test_mcp_server.py tests/test_mcp_contract.py -v
   ```

## Rollback

1. Remove `cis-benchmarks` from the MCP client config file.
2. Unset `CIS_DB_PASSWORD` in your shell and vault session.
3. Restart the MCP client and confirm zero CIS tools appear.
4. If a secret leaked into logs or config files, rotate that secret now.

## Related Documentation

- [Protect Credentials and Run MCP Presets](../security/protect-credentials-and-run-mcp-presets.md)
- [CLI Flags & Exit Codes](../../03-reference/cli-and-scripts/cli-flags-and-exit-codes.md)
- [Four-Tier PSL Architecture](../../04-explanation/architecture-overview/four-tier-psl-audit-architecture.md)
- [ADR-001: PSL-Only & Offline SVG](../../04-explanation/design-decisions/adr-001-psl-only-and-offline-svg.md)
