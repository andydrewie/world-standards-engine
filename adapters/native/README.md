# CycloneDX 1.6 evidence adapter

`read_bom` validates a local CycloneDX 1.6 JSON document against the official Draft-07 schema. The adapter resolves its SPDX and JSON Signature Format references from pinned local files. It checks unique JSON members, unique BOM references, dependency identity, and one dependency row per source. The supported graph uses local component and service references. External links are retained as data and the adapter performs no network fetches. Schema assertions and timestamps are checked. Free-form URI fields and signatures carry through as source claims.

## Configuration mapping

Supply the proposed product reference, hardware revision, firmware version, action date, knowledge date, and recorded date or timestamp. Supply the expected firmware SHA-256 from independent configuration records when binary identity matters. The product reference is a scoped mapping to this BOM's `metadata.component.bom-ref`. It is not a global item identifier.

| Rule input | Evidence represented |
| --- | --- |
| `native.bom.matchesConfiguration` | The BOM identifies the requested root device and revision and directly links firmware of the requested version. Supply `firmware_ref` if several direct firmware dependencies are present. An unrelated BOM, missing edge, or unrecorded BOM leaves this assertion unknown. |
| `native.bom.matchesArtifactDigest` | A scoped firmware component claims the supplied SHA-256 digest. A different asserted digest gives `no`. Multiple different digests give `conflict`. An absent expected or asserted digest leaves the result unknown. |

The mapping returns the native document, its original-byte SHA-256, the selected firmware, the dependency graph, and reason codes. `metadata.timestamp` is the BOM creation claim. The recorder supplies `recorded_at` separately. Comparison uses UTC calendar dates. A BOM created after the proposed action or first recorded after the knowledge date leaves the facts unknown. Keep the original file to reproduce its byte digest.

An affirmative result represents a scoped inventory claim. Inventory completeness, issuer authenticity, runtime installation, signature validity, and the actual hash of firmware bytes require separate evidence. Additional properties, transitive dependencies, and licenses remain in the native record for inspection. The two evaluator inputs omit those details.

The generic Formosa device-release scenario sends these assertions to Lean alongside its other scoped evidence. Its output retains the mapping outcomes and the native record digest. [Runtime evidence path](../../docs/RUNTIME.md#evaluation-and-evidence)

## Pinned sources

The adapter vendors the upstream files from CycloneDX release 1.6. They were obtained through GitHub on 2026-12-11 and checked against the Git blob identities below. The accompanying Apache-2.0 license and OWASP attribution apply to those source files. [CycloneDX specification release commit](https://github.com/CycloneDX/specification/tree/55343ba19dee1785acf1ce9191540d5fd7b590db)

| File | Upstream Git blob SHA-1 | Acquired bytes SHA-256 |
| --- | --- | --- |
| `bom-1.6.schema.json` | `d52d4631b42c3c6370bc545e369611327ff6e1c8` | `3e92dddbc30cf7f6a02b80f0942b1a4cfd4fb1c26f1dfc4310afa9d613cafb93` |
| `spdx.schema.json` | `d081ef979232166476cb25eb4e33edb1f6ba83da` | `baa9d3bd1ed57b6751b0887edead6b5063ff53ff7429cf85d476c6c94af0166e` |
| `jsf-0.82.schema.json` | `f46bfb1e52731ad1280123ff3e2bd29bd18d4bc2` | `8bae002c25e723db7ee1f26afde680ae1a2b1a8f6b4b4b0fd65dc3becb090aae` |
| `LICENSE` | `0808751c23d827d483dc3673d6e3f49514e49d1f` | `6c29f22a4a7385285c6f579ec9f33c5e989f00739d6b257243a0b082ec9447ae` |

Run the adapter checks from the repository root with `python -m unittest discover -s tests/native -v`. The fictional firmware hashes in the fixtures are synthetic claims.
