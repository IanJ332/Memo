# Configurations

Phase-specific, non-secret experiment and security configuration examples live here.

| File | Purpose |
| --- | --- |
| [nlip-v2-security.example.json](nlip-v2-security.example.json) | Example non-secret Type-3 NLIP `SecurityRegistry` + `EnvelopeSecurityPipeline` + OAuth Bearer binding configuration. |
| [crossarch-collection.example.json](crossarch-collection.example.json) | Placeholder template for cross-architecture native lifecycle collection (`lc12`). |
| [hindsight-phase04.json](hindsight-phase04.json) | Sanitized Hindsight 0.10.1 phase configuration (non-secret placeholders). |
| [jetstream.json](jetstream.json) | Sanitized Jetstream2 host metadata template (non-secret placeholders). |

Never store credentials, OIDC secrets, private keys, or API tokens in committed configuration files.
