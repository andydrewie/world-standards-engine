"""Short numerical and identity checks in the selected source windows.

These are locator controls. The issuer attribution, qualifications, translation
and relevance of the passage still require reading the source in context.
"""
import re


WITNESSES = """
001 Taiwan | 8,544 | 26,914 | billed
002 billing location | No customer | 10% | 2023
003 Customer A | 13% | indirect | 19%
004 Direct Customer B | 11 % | 13 % | product specifications
005 Singapore | 23,684 | 130,497 | less than 2 %
006 transfer of control | consideration
007 Singapore | 20 % | Over 99 % | U.S.-based
008 Singapore | 22 % | 21 % | Over 99 % | 3A090.a
009 headquarters | recast | 86 % | Taiwan
010 77,482 | 130,497 | 76 % | Taiwan
011 22% | 14% | AI research | cloud services
012 restricted parent | 91 % | direct Taiwan
013 14% | 11% | 13% | 12% | indirect
014 21 % | 17 % | 16 % | 25,685
015 32,897 | 16 % | 15 % | 13 %
016 Foxconn Industrial Internet | 2023
017 QCT | ASUS | GIGABYTE | Supermicro
018 Supermicro | H100
019 PowerEdge | 15 | Dell
020 H100 | GIGABYTE
021 H100 | Supermicro
022 ESC N8-E11 | HGX H100 | ASUS
023 Hon Hai | Foxconn | inspection
024 Wistron | Pegatron | Wiwynn
025 Oracle Cloud Infrastructure | Google Cloud
026 GB200 | Wistron | Wiwynn | Intel
027 LITEON | GB200 | manufactured
028 Omniverse | Mexico | Foxconn
029 QCT | Wistron | Ultra | 2025
030 Foxconn | Houston | 12-15
031 Wistron | Dallas
032 Foxconn | Big Innovation Company | 10,000
033 TSMC | researchers | Technology Council
034 QCT AI POD | NVIDIA
035 QCT | Vera | Rubin
036 Fort Worth | D1 | GB300 | Rubin
037 W775-V10 | GB300 | DGX Spark
038 DSX POD | validation | shipment
039 subsidiary | GIGABYTE | Vera | RTX PRO
040 parent | Quanta Computer | QCT
041 Affiliates | QCT | Quanta
042 Nvidia | suppliers
043 H100 | NVIDIA | suppliers
044 direct sales force | resellers | technical staff
045 Blackwell | suppliers | NVIDIA
046 A100 | H100 | headquarters | ultimate parent
047 alleged | not named | cooperating
048 review | did not find | not named | ongoing
049 compliance | implementing | recommendations
050 subpoena | internal controls | cooperating
051 Arrow Electronics | Distribution Partner
052 TD SYNNEX | Distribution Partner
053 TD SYNNEX | second consecutive
054 NVIDIA | suppliers | reseller
055 NVIDIA | price protection | return rights
056 Super Micro Computer | vendors
057 ND A100 | general availability
058 NC A100 | 80GB PCIe
059 general availability | H100 | PCIe
060 Anlatan | NovelAI | H100
061 private preview | A3 | H100
062 P5 | H100 | Oregon | N. Virginia
063 privately owned | Equinix | operates
064 GB200 NVL72 | generally available
065 CoreWeave | generally available
066 all of the GPUs | NVIDIA | contracts
067 Microsoft | 35% | 62% | reserved capacity
068 Microsoft | United States | hardware | resell | 2023
069 6.3 billion | residual | April 13, 2032 | termination
070 NVIDIA | End Users | owned and operated | 10 April 2023
071 OFAC | Processed Customer Data
072 OpenAI OpCo | 6.5 billion | May 31, 2031
073 OpenAI OpCo | like-kind | consent
074 Meta Platforms | 14.2 billion | 2031 | option
075 Meta Platforms | ownership | hardware
076 2 billion | 87.20 | 5 gigawatts
077 Microsoft | 67% | 2025
078 23% | 20% | 17% | contractually specified
079 OEM | security interest | 1.5 billion
080 NVIDIA | contractually specified
081 Dell Technologies | co-engineering
082 CoreWeave | 200 | NVIDIA | 12-year
083 CoreWeave | 300 million | 50%
084 100 MW | 70 MW | NVIDIA
085 112 | first half of 2026 | NVIDIA
086 February 29 | 16 MW | Austin
087 July 7 | agreement | Merger Sub
088 did not approve | terminated
089 did not approve | terminated
090 1,426 | 920 | 590 | 120
091 590 | 225 | billing
092 Dalton 1 | Denton North | primary obligor
093 395 | 590 | 195
094 485 | 590 | 105 | primary obligor
095 serial numbers | quantity | purchase orders | fourteen | five
096 UCC | serial numbers | leasehold
097 reasonable prior notice | Confidentiality
098 serial numbers | purchase orders | cash flows
099 NVIDIA supplies | stockholder
100 Taiwan | 4,037 | insignificant
101 Singapore | 9,659 | insignificant
102 11,574 | 17,356 | 5,416
103 MUFG | sixty | racks | individual GPU | commercially reasonable
104 JPMorgan | racks | sixty | individual graphics processing unit
105 Morgan Stanley | Withdrawal | sixty | individual GPU
106 generally available | CoreWeave | H100
107 Anlatan | CoreWeave | H100
108 Oracle Cloud Infrastructure | limited availability | private preview
"""


def normalized(s):
    return re.sub(r"\s+", "", s).casefold()


def controls():
    result = {}
    for line in WITNESSES.strip().splitlines():
        code, phrases = line.split(" ", 1)
        key = "DN-" + code
        if key in result:
            raise ValueError("duplicate locator control")
        result[key] = phrases.split(" | ")
    return result


def missing_terms(key, snippets):
    # A phrase has to occur inside one of the windows. No joining across gaps.
    blocks = [normalized(t) for t in snippets]
    return [s for s in controls()[key] if not any(normalized(s) in t for t in blocks)]
