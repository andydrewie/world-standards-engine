"""Generate and check SRT and WebVTT from one editorial cue list in both languages."""
import json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
caps=here.parent/'captions'
caps.mkdir(exist_ok=True)
# Milliseconds on the 60-second edit. Preserve semantic phrases at phone widths.
cues=[
(300,2320,"In Taiwan, a small\nmanufacturing decision","在臺灣，一個小小的製造決策"),
(2320,4910,"can reach around the world.","也能影響全球。"),
(5260,8810,"Take this fictional order\nfor a phone box.","以這筆虛構的手機包裝盒訂單為例。"),
(9220,12510,"The new adhesive, A2,\npasses its tests.","新黏著劑 A2 通過了測試。"),
(12920,14840,"But the buyer’s written approval?","但買方的核准文件呢？"),
(14840,17750,"It still names the old adhesive, A1.","文件上寫的仍是舊黏著劑 A1。"),
(18170,20830,"World Standards Engine checks\nthe proposed change","World Standards Engine 核對擬議變更，"),
(20830,23200,"against dated evidence.","比對附有日期的佐證。"),
(23540,26210,"Fifteen of sixteen checks\nare supported.","十六項檢查中有十五項具備佐證。"),
(26210,28650,"One question remains open.","還有一項待確認。"),
(28920,30250,"Keep A1.","暫用 A1。"),
(30250,33840,"The account lead must ask\nfor written consent for A2.","客戶主管須向買方申請 A2 的書面同意。"),
(34100,36100,"Two possible replies.","買方可能有兩種回覆。"),
(36340,39750,"A refusal? Same count.\nHold the change.","若買方拒絕，仍有十五項具備佐證。\n暫緩變更。"),
(40030,43950,"Written consent? All sixteen\nsupport human review.","若書面同意，十六項都有佐證，\n可送人工審查。"),
(44230,46000,"Compare the two versions.","比較兩個版本。"),
(46000,48540,"The fiber calculation still holds.","纖維占比的計算依然成立。"),
(48920,51760,"The earlier review stays available.","先前的審查紀錄也能調閱。"),
(52000,54430,"An authorized person still decides.","最後仍由權責人員決定。"),
(54530,56290,"World Standards Engine.","World Standards Engine。"),
(56400,59880,"Know what supports a decision\nand what would change it.","掌握決策依據，也知道何時該重新評估。")]
def time(t,sep):
    return f"00:00:{t//1000:02d}{sep}{t%1000:03d}"
def normal(s):
    return " ".join(s.split())
def main():
    assert all(0<=a<b<=60000 and (not i or a>=cues[i-1][1]) for i,(a,b,*_) in enumerate(cues))
    script=json.loads((here/'lines.json').read_text())
    assert normal(' '.join(x[2] for x in cues))==normal(' '.join(x[2] for x in script))
    for pos,l in enumerate(['en','zh-Hant'],2):
        for ext,sep in [('vtt','.'),('srt',',')]:
            result='WEBVTT\n\n' if ext=='vtt' else ''
            for i,cue in enumerate(cues,1):
                result+=f"{i}\n{time(cue[0],sep)} --> {time(cue[1],sep)}\n{cue[pos]}\n\n"
            result=result.rstrip()+'\n'
            p=caps/f'{l}.{ext}'
            if '--check' in sys.argv:
                assert p.read_text()==result,p
            else:p.write_text(result)
if __name__=='__main__':main()
