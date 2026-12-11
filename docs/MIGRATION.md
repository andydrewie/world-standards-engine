# Moving to Taiwan 20

The new public reader is a static compilation of actual Lean decisions. Use [the setup guide](REPOSITORY_SETUP.md) to rebuild it or the shared CLI for other dates and local synthetic evidence. [The intake contract](../research/tw20/interface.md) and [authoring format](../research/tw20/format.md) replace the single-case pilot as the entry point. No database migration is required. Keep issuer downloads and licensed taxonomies outside Git.

The previous local routes `/`, `/taiwan` and `/change` continue to use the Python server. Their wire contract, historical records and proof definitions are retained. The Taiwan 20 static output has a separate document root. Do not expose the local research server as a public upload endpoint. Scripts invoking `python -m wse.change` still evaluate ECO-17. For new questions use `python -m wse.portfolio` with a package ID. A new decision ID binds the intake version, request, scope and observations. Compare the binary hash separately when comparing hosts.

The units, dates, site boundaries and permissions in older packages retain their original meaning. Taiwan 20 does not expand the domestic endorsement gate. The [previous PR #2 migration](https://github.com/andydrewie/world-standards-engine/blob/65d8a00ea676871856def2456d00abb135829ca7/docs/MIGRATION.md) and its historical base instructions remain available.
