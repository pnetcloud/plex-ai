# Plex AI

[Project website](https://pnet.cloud/projects/plex-ai) · [GitHub](https://github.com/pnetcloud/plex-ai)

Coordinate specialized coding agents from a local project. Requires Python 3.11+
and a client with native role selection. Use one installation method per client.

1. Install the matching plugin through your client. Open a trusted project.
2. Ask plex-setup to preview the PNet team for this project. Check the target,
   roles and instruction changes before applying. BMad needs its own runtime.
3. Reopen the session and invoke Plex with a bounded task and a check.
   Example for Codex — `$plex pro x2 auto Review the parser and report failing cases.`

Setup writes managed roles, instructions and receipts. Coordination can start
model calls and uses your existing client permissions. No credentials are bundled.
Refresh roles after plugin updates. Remove managed project settings with the
Plex installer before uninstalling the plugin through your client.

[Setup and removal](https://github.com/pnetcloud/plex-ai/blob/main/docs/installation.md) ·
[MIT license](https://github.com/pnetcloud/plex-ai/blob/main/LICENSE)
