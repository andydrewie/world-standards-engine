# What would a permitted operator response add?

**Independent challenge · 17 December 2026 · private · [繁體中文](zh-Hant.md)**

A useful question can concern the hours when **nothing ran**. A device assigned to one customer today may have carried a second customer's valid, unused reservation yesterday. The same hardware, inventory, measured activity and known active principals fit both histories. A current statement alone can miss the difference. If the firm already has a complete, authoritative entitlement history, asking an operator again may add nothing.

This is a source audit and synthetic test. The empirical result concerns a published hardware table and dated product documentation. No device, account, private record or service was accessed. Nothing here identifies a real customer, model shipment, end use, violation or economic benefit. The test neither requires nor recommends collecting job, identity or location data.

## 1 · Even an unusually complete hardware description can be ambiguous

NVIDIA's [Multi-Instance GPU guide, release 620](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/latest/pdf/MIG_User_Guide.pdf#page=10), 4 November 2026, printed p. 6 table 1, and [HTML table](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/latest/supported-gpus.html) agree on all [eight Hopper rows](hopper.tsv). Excluding product names, group by architecture, microarchitecture, compute capability, memory size and maximum instances. Every row shares its values with another product. All have Hopper, GH100, 9.0 and a maximum of seven instances.

| Memory | Products still consistent with those fields |
|---|---|
| 80 GB | H100-SXM5 or H100-PCIE |
| 94 GB | H100-SXM5 or H100-PCIE |
| 96 GB | H100 on GH200 or H20 |
| 141 GB | H200-SXM5 or H200 NVL |

This is a direct counterexample to recovering the exact product from those dimensions. A reliable, specific product or part field can distinguish the alternatives. [NVIDIA's H200 comparison](https://www.nvidia.com/en-us/data-center/h200/) also distinguishes form factors. A model does not establish a particular physical unit. The table is limited to selected supported products. NVIDIA's [driver 570.124.06 notes](https://docs.nvidia.com/datacenter/tesla/pdf/NVIDIA_Data_Center_GPU_Driver_Release_Notes_570_v2.0.pdf#page=14), printed pp. 2 and 12, distinguish HGX H20 and HGX H20-3e platforms and mention a fix for an H20 tensor metric. The retained PDF cover says August 2025. It cannot establish the exact wording before April 2025, a Fleet defect or a mapping from each platform to the support table.

The maximum is a capability. It gives no count of actual partitions, tenants or exclusive claims. [NVIDIA's 16 June 2022 technical article](https://developer.nvidia.com/blog/improving-gpu-utilization-in-kubernetes/) already explains that requesting more shared GPU resources need not produce proportionally more time. [GPU Operator 24.9.2](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/24.9.2/gpu-sharing.html) further limits DCGM-Exporter association of metrics to containers in the specified Kubernetes time-slicing configuration. That limitation cannot be generalized to every scheduler or configuration.

## 2 · Host releases and service versions follow separate schedules

The [release register](releases.json) pins GitHub release records, UTC publication and update times, tag objects, commits, file hashes and release-body hashes. The [source register](sources.json) pins NVIDIA documents and editions. A release record documents a release, with no proof of contemporaneous repository visibility, a customer's installation or activation. The hosted service, in-band agent and out-of-band collector have separate versions.

| Date, UTC | Evidence | Consequence |
|---|---|---|
| 24 August 2023, modified | [NVIDIA H100 confidential computing article](https://developer.nvidia.com/blog/confidential-computing-on-h100-gpus-for-secure-and-trustworthy-ai/) describes a signed set of measurements for that confidential-computing context. | Hopper can have hardware assurance outside Fleet. An article about H100 in that mode confers no corresponding Fleet result for H20 or H200. |
| 20 May 2024, 20:06:26 | NVIDIA [DCGM Exporter 3.3.6-3.4.2](https://github.com/NVIDIA/dcgm-exporter/releases/tag/3.3.6-3.4.2) release text line 1 and [README lines 95–104](https://github.com/NVIDIA/dcgm-exporter/blob/dd3001a700452c0340bdc1942eb600fd59acc296/README.md#L95-L104) describe operator-supplied job associations. The sampled April predecessor lacks this heading. | A documented alternative before April 2025. No inference of live use, Fleet operation or a legal beneficiary. |
| 22 → 26 May 2026 | Host [1.3.0-rc.3](https://github.com/dsx-ai-factory/fleet-intelligence-agent/blob/022201fc5badb9ae977215fbf7bc3ca7d5217df0/README.md#L31) lists Hopper, Blackwell and Rubin. [rc.4](https://github.com/dsx-ai-factory/fleet-intelligence-agent/blob/039c90896ec874b7894ac4622e62b01c10de43dc/README.md#L28) adds Ampere and Ada Lovelace. | A change in the sampled host matrix. The attestation prerequisite is unchanged across these files. |
| 4 June 2026 | [Stable 1.3.0](https://github.com/dsx-ai-factory/fleet-intelligence-agent/blob/db1b1b7bd400e0b1a2ecf96468251e072a351744/README.md#L28) was published at 18:56:12, updated at 22:57:41. Its inspected README matches rc.4. | A three-family article should not be treated as an exhaustive inventory of supported host generations. A service deployment date does not follow. |
| 6 and 23 October 2026 | [Host 1.6.0-rc.1](https://github.com/dsx-ai-factory/fleet-intelligence-agent/releases/tag/v1.6.0-rc.1) names opt-in workload attribution. The later [stable 1.5.1 README](https://github.com/dsx-ai-factory/fleet-intelligence-agent/blob/067b40ab3bfcc79c79fa34d8a268594513ef0580/README.md) lacks that description. | Candidate and stable branches coexist. A missing description is weak negative evidence. |
| 10 November, 21:11:27 and 2 December 2026 | [Host 1.6.0 README lines 59–92](https://github.com/dsx-ai-factory/fleet-intelligence-agent/blob/3f58dda2f36667ba9223a6f5e2eb7538c5c00db3/README.md#L59-L92), unchanged in 1.6.1, explains optional scheduler-derived active GPU or MIG-instance/job relationships. [Prerequisites lines 16–17](https://github.com/dsx-ai-factory/fleet-intelligence-agent/blob/3f58dda2f36667ba9223a6f5e2eb7538c5c00db3/docs/install-deb.md#L16-L17) specify Blackwell or newer in non-CC mode for this Fleet path, with Hopper supported without it. | A response repeating those same scheduler records is dependent. A successful attestation requires separate evidence. |

### Service evidence available for this audit on 17 December

No verified calendar release dates were visible for these [service entries](https://docs.nvidia.com/fleet-intel/release-notes/). Keep current wording out of earlier decisions.

* **Version and time.** 1.4 [2098] describes Ampere and Ada additions. 1.10 [3157] describes job attribution disabled by default. [3167] changes default in-band sampling from 60 seconds to 30. A cadence does not prove uninterrupted coverage. [Reports](https://docs.nvidia.com/fleet-intel/user-guide/reports/) allow filters. The current signed CSV bundle covers the payload and generation timestamp. 1.5 described a signed PDF. Neither a generation date nor agent liveness proves an event or a right at a different time.
* **Possession and control.** [Grouping](https://docs.nvidia.com/fleet-intel/groups-tags/) describes customer-defined groups, derived from the agent since service 1.4.2 and agent 1.3. A group label cannot establish physical custody. 1.7 says removed machines remain in inventory and error reports. 1.10 [3031] changes the removal default to enabled and the inactivity threshold from 30 days to seven. [Settings](https://docs.nvidia.com/fleet-intel/user-guide/settings/) separately gives 365 days as the default retention period. Confirm actual policy and coverage before interpreting either appearance or absence.
* **Asset and evidence quality.** [Collected inventory](https://docs.nvidia.com/fleet-intel/data-collection-rationale/) can describe product, board and device. 1.10 [2920] adds out-of-band per-slot information. [Collector documentation](https://docs.nvidia.com/fleet-intel/oob-collector/) allows partial inventory success. 1.11 adds distinct report tabs and full/partial attestation displays and records fixes to duplicate and misassociated machines. Never count two views as two devices or as independent evidence without reconciliation. Check any substitution and custody history separately.
* **User, right and purpose.** A job association can describe an allocation event. The operator, administrator, holder of an enforceable entitlement, active principal, ultimate beneficiary and purpose can differ. [Sharing](https://docs.nvidia.com/fleet-intel/cross-org-data/) uses organizational assignments. A technical ability to share conveys no authority to do so.

## 3 · Try to make the additional evidence unnecessary

[Fixed design](design.md) · [Replay](histories.py) · [Output](results.txt)

Assume an independently matched, unchanged asset and operator, two allocable contractual rights on each of 15 and 16 December 2026, and a retrospective review on 17 December. These are nominal contract units. No conversion from physical partitions or compute time is assumed. Each of four cells is a's active or idle reservation, b's active or idle reservation, or affirmatively unallocated. Both principals are legitimate. Only a holder uses its slot. There are no downstream users. These simplifying assumptions favor inference and give **625** possible histories.

Give the equipment path even a perfect activity indicator for every cell. No cited Fleet file promises this. **E** asks if a alone held every right throughout. **U** asks whether no service was provided to b. Inactivity satisfies U. Suppose a holds all four rights and leaves one first-day slot idle. In a second history, only that unused right belongs to b. The answers to E differ despite agreement on U and every visible active user.

For each instrument, group histories with identical observations. Answer yes or no only if every compatible history agrees. A separate worksheet rule was checked against every partition. The counts have no probability weights. Current rights cover both cells on day two, a stronger assumption than a single spot check.

| Equipment observation plus… | Distinct observable groups | E yes / no / open | U yes / no / open |
|---|---:|---:|---:|
| Nothing | 16 | 0 / 0 / 625 | 81 / 0 / 544 |
| Echo from the same source | 16 | 0 / 0 / 625 | 81 / 0 / 544 |
| Complete active-principal attribution | 81 | 1 / 369 / 255 | 256 / 369 / 0 |
| Current rights only | 100 | 0 / 525 / 100 | 144 / 225 / 256 |
| Both active attribution and current rights | 225 | 4 / 561 / 60 | 256 / 369 / 0 |
| Complete operator rights history | 625 | 16 / 609 / 0 | 256 / 369 / 0 |
| Same authoritative history already held internally | 625 | 16 / 609 / 0 | 256 / 369 / 0 |
| Confirmed answer to E alone | 32 | 16 / 609 / 0 | 96 / 15 / 514 |

A full rights record identifies U here only because active use is known and can belong solely to the holder. Drop either premise and the inference fails. Even a narrow answer to E can reveal something about U under those assumptions. Minimize what is combined as well as what is transmitted.

**Check on the residual 60.** Both current cells must be a's (four combinations). Neither earlier cell can show active b (four options apiece). Subtract the case where both earlier cells show active a. That leaves 4 × (16 − 1) = 60. Twelve are genuine exclusive allocations and 48 are not. In an exploratory follow-up, asking only whether **all earlier idle cells** were also held by a reproduced the full answer on these 60. No such request was needed on the other 565. A competent bilateral workflow could ask exactly the same question. The scoped answer is stipulated accurate. It requires an independent, complete, permitted underlying record.

**Failure conditions.** Lack of authority, incomplete coverage, a scope mismatch, a repeated source or late receipt adds no support. A visible dispute blocks reliance until a scoped resolution arrives. The script checks an on-time correction and the same correction after the cutoff, and shows a plausible but wrong idle-right statement can reverse either decision. If an unobserved beneficiary can use a holder's allocation, a's reservation alone no longer establishes who benefited. Pair each of the 625 complete histories with two different undisclosed purposes. All 625 pairs remain indistinguishable. No result is release authority.

**Decision.** Ask first which proposition is missing. Reliable active-principal evidence already answers U under the strong assumptions. An independent rights answer can resolve E where earlier idle allocations remain unknown. Neither result establishes actual end purpose. Any incremental WSE claim still needs evidence of more timely, reliable and permitted resolution than the incumbent with the same inputs.

### Reproduce

Use Python 3.10+ in this directory. No network access or product dependencies are needed.

```sh
python3 -B verify.py --links
python3 -B histories.py
python3 -B verify.py --raw /path/to/authorized-retained-bodies
```

The first command verifies local hashes, dates, table collisions and exact exercise output. The optional third command also checks 16 original documents, 16 Git file snapshots and nine release body strings, including the table in PDF and HTML. PDFs require Poppler pdftotext. Supply originals as source ID or ID.gz, Git files by document ID and release text by key-body (for example C1-body). Git files come from the pinned commits. Release text is the UTF-8 body field of each matching GitHub release. Terminal line endings matter. Public pages may change. Full source documents are excluded.
