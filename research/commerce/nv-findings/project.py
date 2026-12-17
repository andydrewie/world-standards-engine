"""Reproduce supplementary dated claims from the later source review."""
from __future__ import annotations
from pathlib import Path
from urllib.parse import urljoin
import json,sys

HERE=Path(__file__).resolve().parent
AUDIT=HERE.parent/"replay-audit"

# Never use the earlier date printed on a later-published letter.
def material():
    sources={}
    for f in ("fleet","senate"):
        for r in json.loads((AUDIT/(f+".json")).read_bytes())["sources"]:
            for name,entry in ((r["id"],r),(r["id"]+"-letter",r.get("pdf"))):
                if entry:
                    sources[name]={k:entry[k] for k in ("url","sha256")}
                    sources[name].update(url=urljoin(r["url"],entry["url"]),issuer=r["issuer"],known=r["known"])
    for r in json.loads((HERE.parent/"precursor"/"sources.json").read_bytes())["sources"]:
        if r["id"] in ("PR-ALLEN","PR-EPOCH"):
            sources[r["id"]]={k:r[k] for k in ("url","sha256","issuer","known")}
    return sources


def project():
    sources=material()
    a=[]
    def add(key,source,start,end,rel,ref,english,zh,limit,tc,root,period=None):
        v=sources[source]
        a.append({"id":f"FD-{key:03}","period":period or v["known"],"from":start,"to":end,
                  "relationship":rel,"status":"documented","en":english,"zh":zh,
                  "limit":limit,"limitZh":tc,"source":source,"locator":ref,"root":root,**v})

    add(1,"RA-A15","U.S. Senate","Commerce","request for review","Release, heading and opening. Paired with letter dated 15 April.",
        "A Senate release displays April 14 and cites reporting on a possible pause in plans for H20 controls.",
        "參議院新聞稿標示 4 月 14 日，提及 H20 管制計畫可能暫停的媒體報導。",
        "This paired reading uses the later letter date. A policy report cannot supersede a direct instruction.",
        "合併閱讀以較晚的信函日期為準。媒體報導不能取代直接指令。","H20-public-appeal","2025-04-14 to 2025-04-15")
    add(2,"RA-A15-letter","U.S. Senate","Commerce","request for review","Letter p. 1, opening and note 1. Signature p. 3.",
        "The letter dated April 15 asked for restrictions after reports of a pause. Check the issuer filing separately.",
        "4 月 15 日的信函因暫緩管制的報導而要求限制出口。須另查公司申報。",
        "A request supplies no license and establishes no knowledge of another party's private correspondence.",
        "請求不構成許可，也無法證明發函人知悉他方未公開的往來。","H20-public-appeal")
    add(3,"RA-B3","U.S. Senate","Commerce","opposition to possible H200 sales","Release heading and first substantive paragraph.",
        "A Senate release opposed possible H200 sales to China. The policy question warranted contingency planning.",
        "參議院新聞稿反對可能開放 H200 銷中。此政策議題可列入情境分析。",
        "Discussion alone cannot support a sale, demand forecast or authorized shipment.",
        "討論不足以支持銷售、需求預測或合法出貨。","H200-request")
    add(4,"RA-B3-letter","U.S. Senate","Commerce","policy request","Letter p. 1 opening, p. 3 signature block.",
        "In a letter dated December 3, two senators opposed the possibility raised by reports about sales of H200.",
        "兩位參議員在 12 月 3 日的信函中反對報導所提 H200 銷售的可能性。",
        "This is the letter behind the release. Neither item changes the rules.",
        "這是新聞稿所附信函，兩者都沒有變更規定。","H200-request")
    add(5,"RA-SF","U.S. Senate","NVIDIA","reaction to a reported decision","Heading, visible time and opening sentence.",
        "Senators on the Foreign Relations Committee reacted to a reported decision concerning H200 exports to China.",
        "參議院外交委員會議員回應有關 H200 對中國出口決定的消息。",
        "A political announcement does not confer a particular license. No precise time of posting is established.",
        "政治宣告不代表個案獲得許可。實際發布時間未明。","H200-political-announcement")
    add(6,"RA-B8","U.S. Senate","NVIDIA","reaction to a reported decision","Release heading and first substantive paragraph.",
        "A separate Senate statement described reports of plans to grant a request involving NVIDIA H200 sales to China.",
        "另一篇參議院聲明提及將批准輝達 H200 銷中申請的報導。",
        "The statements refer to one reported policy development. Seek the operative text and transaction conditions.",
        "這些聲明談的是同一項政策消息。須取得生效條文及個案條件。","H200-political-announcement")
    for n,k,locale in ((7,"RA-KR",("Korean","韓文")),(8,"RA-CN",("Chinese","中文"))):
        add(n,k,"NVIDIA","Fleet Intelligence","vendor scope",
            "NVIDIA Technical Blog, "+locale[0]+" revision. Paragraphs 4, 20, 23.",
            "The "+locale[0]+" article describes general availability for data center owners, operators and tenants. It lists Hopper monitoring, with attestation limited to Blackwell and Vera Rubin.",
            locale[1]+"版文章說明服務已開放給資料中心 GPU 擁有者、營運者及雲端租戶。可監測 Hopper，認證範圍僅限 Blackwell 與 Vera Rubin。",
            "Use the revision date. A vendor description cannot establish enrollment, identity, continuous custody or H20 coverage.",
            "以修訂日期為準。供應商說明無法證明設備已登錄、使用者身分、持續保管或 H20 適用性。","NV-FI-GA")
    add(9,"RA-B14","U.S. Senate","Commerce","records request","Release heading, opening and linked letter.",
        "A Senate release publicized a request for records concerning advanced AI chip licensing.",
        "參議院公開索取先進 AI 晶片出口許可相關紀錄的要求。",
        "The public posting does not establish that records were produced or conditions breached.",
        "公開請求無法證明對方已提供文件，也不代表有違規情事。","senate-records")
    add(10,"RA-B14-letter","U.S. Senate","Commerce","records request","Letter pp. 1–2, due date and items 1–4.",
        "The letter dated December 10 asked by December 14 for licenses, exceptions, individual notices and selected end-use checks. Its release falls on the stated deadline.",
        "12 月 10 日的信函要求於 12 月 14 日前提供許可、例外、個別通知及部分最終用途查核文件。公開日就是所列期限。",
        "The date on a letter supplies no four-day public lead. The response and its adequacy remain unknown.",
        "信函日期沒有給公眾提前四天的資訊。無法得知答覆內容或其充分性。","senate-records","2026-12-10 to 2026-12-14")
    add(11,"PR-ALLEN","CSIS","NVIDIA","published analyst discussion",
        "Gregory C. Allen, December 2024 report, p. 12. H20 discussion and link to Epoch AI. PDF modification and versioned server stamp on December 12.",
        "A CSIS analyst discussed a possible future prohibition on H20 exports to China while describing continued sales as permissible under the rules he reviewed.",
        "戰略暨國際研究中心分析師討論日後可能禁止 H20 出口至中國，同時認為按他檢視的規定仍可銷售。",
        "The analyst attributes a recommendation to another author. Treat this as a signal to test exposure. It supplies no official proposal, authority or evidence of a specific order.",
        "分析師將建議歸於另一位作者。可據此檢視曝險，仍無法證明官方已提案、已有許可或存在特定訂單。","H20-Epoch-CSIS","2024-12-12")
    add(12,"PR-EPOCH","Epoch AI","NVIDIA","publication date sensitivity",
        "Ege Erdil, Gradient Updates, December 6, 2024. HTML paragraphs 23–24 and 28, counted from one. Revision history unknown.",
        "The newsletter dated December 6, 2024 considers continued H20 exports and a chance of later restrictions. The author declines to predict confidently.",
        "標示 2024 年 12 月 6 日的電子報同時討論 H20 可繼續出口及日後受限的可能性。作者明言難以確切預測。",
        "Revision history is unknown. Use the displayed date only for sensitivity and admit this wording on the retrieval day. No clear call for a ban was located in these passages.",
        "無法核實修訂歷程。頁面日期僅供敏感度分析，現有文字以查閱日納入。所引段落未見明確呼籲禁止出口。","H20-Epoch-CSIS","2024-12-06")
    return a


if __name__=="__main__":
    assert sys.argv[1:] in (["--first"],[])
    for key,data in (("sources",material()),("ecosystem",project())):
        v=json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
        p=HERE/(key+".json")
        if sys.argv[1:]:
            p.open("x").write(v)
        elif v!=p.read_text():
            raise ValueError("projection drift "+key)
    print("Dated supplements",len(project()),"source addresses",len({r["url"] for r in project()}))
