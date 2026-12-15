# Repository and local setup

<a name="identity"></a>

## Decision brief

The quick start downloads one revision of the default branch. This skips the history of earlier film exports and the separate Pages branch. Keep the commit ID from `git rev-parse HEAD` with your review. To reproduce an older release, use its recorded source revision in a separate checkout. Omit `--depth 1` when you need the full history.

Open the [prepared decision brief](https://andydrewie.github.io/world-standards-engine/) or [use your own order](EXECUTIVE.md#review-your-own-order). To test the headless command in a fresh directory with Python 3.12, Bash, Git and Elan, run

~~~sh
git clone --depth 1 https://github.com/andydrewie/world-standards-engine.git wse-decision
cd wse-decision
./scripts/review --brief supply runs/chain/change.json --view executive --format text
~~~

Run `./scripts/review --decision` to open the [local task list](http://127.0.0.1:8765/reviews/). Without the flag the root opens Scope 1. Both launches retain the same editors and the same explicit paths. See [current verification and revisions](../research/review-release/README.md).

## Find the reviewed revision

Open the [prepared Scope 1 example](https://andydrewie.github.io/world-standards-engine/scope/) in a browser. For a [new Scope 1 review](SCOPE.md), install Python 3.12, Bash and [Elan](https://lean-lang.org/install/), then run these commands.

~~~sh
git clone --depth 1 https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
./scripts/review
~~~

New documents stay on the local computer. Do not expose the loopback server. [Release receipts](https://github.com/andydrewie/world-standards-engine/blob/main/runs/scope/README.md) identify the implementation, prepared files and rollback revision.

[Decision replay](REPLAY.md) shipped in [PR #6](https://github.com/andydrewie/world-standards-engine/pull/6) after [proposal preparation](PREPARE.md) in [PR #5](https://github.com/andydrewie/world-standards-engine/pull/5). The [decision room](BOARD.md) is reviewed in [PR #4](https://github.com/andydrewie/world-standards-engine/pull/4). [Taiwan 20](https://github.com/andydrewie/world-standards-engine/pull/3) remains available. The [first](https://github.com/andydrewie/world-standards-engine/pull/1) and [second](https://github.com/andydrewie/world-standards-engine/pull/2) implementation PRs were merged in order. The default branch is main. Verify the commit and CI link in the current PR or [status](../STATUS.md) when reproducing a particular run.

To inspect the earlier decision brief release, use the PR #9 record. For current delivery and subsequent releases, use the [delivery record](../research/review-release/README.md).

~~~sh
gh pr view 9 --repo andydrewie/world-standards-engine --json headRefOid,baseRefName,mergeCommit,statusCheckRollup,url
~~~

## Run a reviewed checkout

Use Python 3.12 and the Lean version in `lean-toolchain`. Install Elan so `lake` selects the pinned Lean release. Run the commands at the repository root. [Elan setup](https://lean-lang.org/install/) · [Pinned toolchain](../lean-toolchain) · [Python requirements](../requirements.txt) · [Repository layout](../ARCHITECTURE.md#repository-locations)

<a name="structure"></a>

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval wse-evidence wse-treasury
python -m wse.retrospective at tsmc-recovery 2018-08-05
python -m wse.board --example labor
python -m wse.portfolio --request '{"id":"2330-tool-review","knowledge":"2026-12-19"}'
python -m wse.change --request '{"company":"umc","knowledge":"2026-12-15"}'
python -m wse --list
python -m wse --company umc --workflow related-party-acquisition --variant baseline \
  --language zh-Hant --brief /tmp/wse-umc-acquisition.md
```

For Taiwan 20, build all hosted choices in a **new directory**. This runs Lean and Arelle, and takes longer than a single decision. Use a modern browser on loopback or HTTPS for digest verification and gzip decompression. The hosted build has no user-data endpoint.

~~~sh
site=$(mktemp -d)
python -m operations.portfolio_site --output "$site"
python -m http.server 3000 --bind 127.0.0.1 --directory "$site"
~~~

Open [the review example](http://127.0.0.1:3000/#2330-tool-review). Stop the static server before reusing the port. For ECO-17 and the earlier company and scenario services, start the original local explorer. Use [the pilot review](http://127.0.0.1:3000/change) for ECO-17 or visit `http://127.0.0.1:3000/taiwan` for the company workspace. The root page opens the generic scenario explorer. [HTTP and CLI contracts](RUNTIME.md#entry-points)

```sh
python -m apps.explorer.server --host 127.0.0.1 --port 3000
```

Use the scoped rerun commands to see how changed permit evidence or an assurance reporting period changes a Lean finding and its decision brief. [Facility and assurance examples](RUNTIME.md#taiwan-scoped-reruns)

## Processor and test modes

Scope 1 uses Arelle for fresh WSE assertions and projections, including negative controls. [Native checks](../research/scope/extraction.md) and [independent transfer](../research/scope/transfer/README.md) describe permission-dependent original documents. Ordinary CI uses redistributable fixtures and public summaries.

See the [four-filing guide](../cases/tw20/filings/README.md) for separate permission-dependent original-file validation. Standard CI verifies the pinned extracts, both new revenue uses and all four document bindings. Real issuer originals remain outside the public tree.

The hosted verification job uses pinned Python dependencies and Playwright 1.62.0. It provisions the U.S. issued-taxonomy inputs and runs the shared verification script. The standard company tests verify the frozen Form 20-F extracts. A separately provisioned company cache enables the offline original-filing tests. [GitHub Actions configuration](../.github/workflows/verify.yml) · [Company filing replay and revalidation](../adapters/company_ixbrl/README.md)

```sh
python -m pip install playwright==1.62.0
python -m playwright install --with-deps chromium
python -m adapters.issued_reporting provision
scripts/verify
```

Set `WSE_CHROMIUM_BIN` to a suitable installed Chromium executable to use it locally. Use `WSE_ISSUED_TAXONOMY_CACHE` for a caller-controlled U.S. issued-taxonomy cache and `WSE_COMPANY_IXBRL_CACHE` for authorized full company originals. Each profile checks pinned publisher bytes before offline validation. [Issued-taxonomy provisioning](../adapters/issued_reporting/README.md) · [Original company filing cache](../adapters/company_ixbrl/README.md#offline-revalidation)

<a name="github-about-description"></a>
<a name="metadata-update"></a>

## GitHub metadata and licensing

The About description verified on 11 December 2026 UTC reads as follows. [Repository](https://github.com/andydrewie/world-standards-engine)

> Building a business decision engine that connects standards, laws, and evidence across jurisdictions through XBRL, explicit rules, and Lean verification.

GitHub displayed an empty website field and topics list at that check. On 12 December 2026 the integration returned HTTP 403 for both the About edit and the topics endpoint. For PR #8, an authorized update limited to the description and homepage returned HTTP 403 (resource not accessible by integration). Readback confirmed the original description and empty homepage. An administrator can set the website to [the public reader](https://andydrewie.github.io/world-standards-engine/). The [preview image](media/landing/social.png) remains optional. Review a public deployment separately from the local research server. Preserve repository access, visibility, protection rules, and unrelated settings when editing metadata.

Project-wide code licensing remains undecided. The tracked CycloneDX vendor license covers the identified schema files. Source packages record separate publisher rights, including restrictions on full company filings, taxonomy resources and assurance materials. [CycloneDX license](../adapters/native/vendor/cyclonedx-1.6/LICENSE) · [Source rights](SOURCES.md)

## Reproduce the Taiwan 20 release

For an independent check of the full hosted selection, use the output path from the build above and the same executable. Use a new output directory for each archive. The hosted check requires network access. It verifies downloads against the published Lean digest and the locally computed semantics.

~~~sh
python -m tests.explorer.check_portfolio --site "$site" --all-records
python -m tests.explorer.check_portfolio --url https://andydrewie.github.io/world-standards-engine/portfolio/
work=$(mktemp -d)
python -m tests.benchmark.portfolio --output "$work/score.json"
python -m operations.portfolio_replay --archive "$work/replay"
python -m operations.portfolio_receipts "$work"
~~~

The receipt check measures the local binary independently, reruns each valid request and compares its full digest to the new score. In memory it then substitutes only the published binary digest to reconstruct every original result digest, chained record and bilingual brief. It leaves both sets of artifacts intact. An exact replay on one build includes that build's identity. Binary bytes, gzip compression and asset rendering can vary between hosts. The [release manifest](../runs/tw20/manifest.json) identifies the deployed build and the original review inputs.
