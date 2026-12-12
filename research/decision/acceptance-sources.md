# Could the fab release this tool on 3 August 2018?

**Hold this tool for verification.** At the close of 2 August in Taiwan, the public record supplied no passing test for the proposed configuration. That leaves acceptance open. The decision and the proposed review below are hypothetical. No actual request to TSMC on 2 August is established.

## What the reviewer could have used

* [19 April · TSMC FY2017 Form 20-F, Item 3, p. 7](https://www.sec.gov/Archives/edgar/data/1046179/000119312518121866/d459142d20f.htm) described possible disruption, delayed orders and remedial expense. [19 July · Q3 guidance](https://www.sec.gov/Archives/edgar/data/1046179/000119312518220934/d560280d6k.htm) gave a business outlook. Neither identified the proposed tool or forecast a specific incident.
* [NIST SP 800-53 Rev. 4, updated 22 January 2015](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r4.pdf#page=225) described testing, validation and documentation before operational implementation in CM-3(2), p. F-67. CM-4(1), p. F-68, described assessing security impacts in a physically or logically separate test environment.
* [NIST CSF 1.1, 16 April 2018](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.04162018.pdf#page=40) covered integrity checks for software, firmware and information in PR.DS-6 and configuration change control in PR.IP-3.

**Proposed review.** Ask the equipment engineer to check the actual software and firmware against the approved configuration outside production. Record the tool identifier, versions, test conditions, result, date and reviewer. Reconsider this release only after a documented pass for the same configuration. A missing public record cannot establish that the company skipped a test.

These are voluntary references for the exercise. As industrial context, [NIST SP 800-82 Rev. 2, p. G-27](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-82r2.pdf#page=207) selected CM-3(2) for moderate and high impact and CM-4(1) for high impact only. The [NIST catalog](https://csrc.nist.gov/pubs/sp/800/82/r3/final) dates that May 2015 edition to 3 June. No impact classification, adoption by TSMC or binding local duty is assumed.

## What became public later

[5 August](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238914/d590392d6k.htm) and [6 August, item 1](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238975/d588173d6k.htm) establish the issuer's account. TSMC said a new tool installed on 3 August was connected without first being isolated and confirmed virus-free. The proposed review addresses that point in the process. Whether it would have detected the problem, prevented disruption or saved money remains unknown.

[13 November · reviewed consolidated statements, Notes 2 and 38](https://investor.tsmc.com/sites/ir/financial-report/2018/2018Q3-E-consolidated.pdf#page=64) reported **NT$2,596,046 thousand** in Q3 cost of revenue. The [16 November filing](https://www.sec.gov/Archives/edgar/data/1046179/000119312518328409/d640016d6k.htm) repeats that amount. [17 April 2019 · audited FY2018 Note 41](https://www.sec.gov/Archives/edgar/data/1046179/000119312519108390/d665387d20f.htm) rounds the same expense to NT$2,596.0 million. Count it once.

## Separate references for a current review

[NIST SP 800-53 Rev. 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf#page=126), with updates through 10 December 2020, uses **before finalizing implementation** in CM-3(2). CM-4(1) still puts separate testing before operational implementation and adds privacy impacts. SI-7 leaves the items to verify and responses to unauthorized changes to the organization. [CSF 2.0, ID.RA-09](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf#page=24) covers authenticity and integrity before both acquisition and use.

The [source register](acceptance-sources.json) separates historical evidence, current references and date checks. It records the original URLs, page or statement locators and retrieved hashes. The selected current statements were checked against NIST's [22 October 2026 OSCAL publication](https://github.com/usnistgov/oscal-content/releases/tag/v1.6.0), including SP 800-53 catalog 5.2.0 and CSF 2.0 electronic catalog 1.2.1. Practitioner review remains open.
