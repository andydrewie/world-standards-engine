# Adding five reserved issuers through records alone

The [reservation at 802fca0](https://github.com/andydrewie/world-standards-engine/blob/802fca062c2a7e23722215d4c6cbbace4f17be5f/research/tw20/contract.md) predates the [intake freeze at ee03276](https://github.com/andydrewie/world-standards-engine/tree/ee03276f32cd2f37507eff31525293e8d30f2cf1/research/tw20). A separate Codex contributor, transfer20, authored these ten decisions after the freeze. The interface author integrated the data. A third contributor fixed the [independent expectations](benchmark-v1.json) at `2cfb0ac` before scoring. These are machine checks. Practitioner review remains open.

## How the cases were built

I used the [author contract](format.md), [frozen intake](interface.md), five [TWSE profiles](../../cases/tw20/public/README.md) and seven additional public issuer documents. I did not use the first fifteen issuers’ decision packages as templates. For each proposed action I chose a measurable constraint and a separate item of evidence that public figures cannot establish. I recorded two languages, the source population and period, the operation on the original unit, a simulated revision and a fallback with no commitment.

The five [issuer files](../../cases/tw20/issuers) add 17 numeric observations. Nineteen public comparisons use these and two existing exchange observations. Six decision families are represented. The observation date is the Taiwan local date of retrieval for these additions. Individual notes record UTC, source edition, instrument or table location, rights and exclusions. Public sources support the historical inputs. The thresholds, transactions, management rules and changing evidence are fictional.

| Issuer evidence | First question | Second question |
| --- | --- | --- |
| [Pegatron](../../cases/tw20/research/4938.md) | Can one bench cover PR2850 transmit channels? | Can a separate PR-1450 demonstration appear beside the group energy mix? |
| [TCC](../../cases/tw20/research/1101.md) | Does a DAKA intake window fit both limits? | Can two plants independently support the same offline dispatch test? |
| [EVA Airways](../../cases/tw20/research/2618.md) | Does the fleet size justify a second freighter study? | Can two equal percentages with different denominators share a captioned box? |
| [CTBC](../../cases/tw20/research/2891.md) | Can one vendor host separate recovery exercises? | Is an insurer’s wind loan small enough for expedited review? |
| [Uni-President](../../cases/tw20/research/1216.md) | Can three filling makers enter a supplier review? | Does the line 4 tray washer justify a second water study? |

The EVA load factor remains an airline average. The sustainability report does not establish a 2025 split by aircraft type. The [source note](../../cases/tw20/research/2618.md) limits the wording in the locked interpretation. The simulated matching requirement depends only on the reported average.

Before the benchmark lock, I checked the ten records through `wse.portfolio.intake(identifier, unsealed=True)` only. The integration added their issuer and source digests to the registry. The evaluation below used sealed intake.

## Frozen bytes

The twelve entries in [interface.sha256](interface.sha256) matched the files at `ee03276`, the fifteen-issuer registry at `cead7bb` and the expanded registry at `b705523`. SHA-256 of the manifest itself was `fc0facc627029c345f41fd1d45558812484af2f27767ab43d7ba6329f7f1ff06`. The transfer commit changed five issuer files, the registry and matrix. It made no change to the evaluator, mapping, source profiles or brief.

| Registry | SHA-256 of cases/tw20/pins.json |
| --- | --- |
| [15 issuers](https://github.com/andydrewie/world-standards-engine/blob/cead7bb1bd9aafbd7dbf9cfc9e5b1def0cfbde15/cases/tw20/pins.json) | `415f45088f65a4d1a290bfad585412a1ca0dd8b04c41744c9fcc9b3b8a4f4541` |
| [20 issuers](https://github.com/andydrewie/world-standards-engine/blob/b70552310e31a35d57635b55e2e649bff153b0a9/cases/tw20/pins.json) | `f78e088e86a397ec66ab1c171daffb1a4299501fd205cf80b4fb7e32caf4b7ab` |

I recomputed each registered file digest from Git blobs, checked that the original fifteen pairs were unchanged and verified that the five new codes were exactly the reserved set. All twenty public files matched the intake freeze. These byte checks cover the declared boundary. They cannot independently authenticate a source document or prove a mapping correct.

## Independent replay

The benchmark SHA-256 was `45f1a7b4d2611dc2efa268acfc9087e419e3de9c9101c30001cbeb9f780b9385`. I ran Python 3.12.14 against the Lean 4.24.0 executable with SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`. I called `wse.portfolio.assess` directly using the locked requests, separately from the release scoring program.

The first attempt stopped on `4938-radio-bench / public-conflict`. My supplementary assertion treated every challenged public fact as unknown. The contract distinguishes conflicting evidence from absence. Replaying `public-missing`, `public-conflict` and `public-period` gave `unknown`, `conflict` and `unknown` respectively. All three withheld the scaled value and required review. I corrected the local assertion to require the precise state and repeated the full population. No expected result, decision file or engine code changed.

The corrected run started on 11 December 2026 at 22:06:20 UTC and ended at 22:07:24 UTC. Each transfer decision was checked against all twenty controls for status, eligibility, the separate control finding, protected fallback, evidence identity, values, scaled comparisons and source pins. I then compared a fresh run to the entire returned record after visiting the withdrawal. For the initial thirty decisions I reconstructed the `cead7bb` registry and its corresponding files in an isolated directory. Both registries ran through the same evaluator.

| Check | Observed |
| --- | ---: |
| Transfer decisions matching frozen expectations | 200 / 200 |
| Invalid transfer requests rejected with a validation error | 60 / 60 |
| Exact transfer replays after later evidence | 200 / 200 |
| Unchanged earlier decision records across registries | 600 / 600 |

### Observed decisions for 15 January 2027

The columns give the knowledge date in December 2026. **Ready** means eligible within the assessed scope, **blocked** means blocked under assessed rules, and **review** means review required. The no-commitment alternative stayed eligible. Every row retained the same numeric evidence across the three cutoffs. A changed control can remove a block while leaving a separate public condition unmet, as in the storage case.

| Package | 12 December | 19 December | 23 December, withdrawal |
| --- | --- | --- | --- |
| 4938-radio-bench | Ready | Blocked | Review |
| 4938-demo-claim | Review | Ready | Review |
| 1101-daka-window | Review | Ready | Review |
| 1101-storage-dispatch | Blocked | Conditional | Review |
| 2618-freighter-film | Review | Ready | Review |
| 2618-fuel-brief | Ready | Review | Review |
| 2891-outsourcing-drill | Review | Blocked | Review |
| 2891-wind-credit | Conditional | Ready | Review |
| 1216-ingredient-audit | Conditional | Ready | Review |
| 1216-tray-water | Review | Blocked | Review |

### Reproduce the comparison

Run from a checkout with the cited Git history, project dependencies and built evaluator. This condensed check recovers the two registries, compares the earlier records and reproduces the ten rows. The [release scorer](../../tests/benchmark/portfolio.py) also checks evidence diagnostics and invalid requests.

```sh
sha256sum -c research/tw20/interface.sha256
python - <<'PY'
import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from wse.portfolio import assess

lock = json.loads(Path("research/tw20/benchmark-v1.json").read_text())
with TemporaryDirectory() as folder:
    base = Path(folder)
    def restore(name):
        path = base / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(check_output(["git", "show", "cead7bb:cases/tw20/" + name]))
        return path
    first = json.loads(restore("pins.json").read_text())["records"]
    for code, files in first.items():
        for key in files:
            restore(f"{key}/{code}.json")
    for package in lock["packages"]:
        row = {}
        for test in lock["controls"]:
            request = {"id": package["id"], **{k: test[k] for k in ("action", "knowledge", "challenge")}}
            result = assess(request)
            if package["code"] in first:
                assert result == assess(request, base)
            else:
                assert package["code"] in lock["transfer"]
                expected = package["results"][test["state"]]
                assert result["status"] == expected["status"]
                assert ("proposal" in result["recommendation"]["eligibleIds"]) == expected["eligible"]
                row[test["id"]] = result["status"]
        if row:
            print(package["id"], row["open"], row["change"], row["withdrawal"])
PY
```
