"""Play both sixty-second edits through end at 1x. Capture their actual subtitles and viewing sizes."""
import argparse
from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright

def play(pw, base, folder, lang, width, height):
    browser = pw.chromium.launch(executable_path=os.environ.get("WSE_CHROMIUM_BIN"))
    page = browser.new_page(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600)
    page.set_default_timeout(100000)
    page.goto(base + "?lang=" + lang)
    page.locator("video").scroll_into_view_if_needed()
    page.wait_for_function("film.readyState>=1 && [...film.textTracks].some(t=>t.mode==='showing' && t.cues?.length===21)")
    page.evaluate("""() => {
      const v=document.querySelector('video'), track=[...v.textTracks].find(t=>t.mode==='showing');
      window.screening={language:track.language, rate:v.playbackRate, film:v.currentSrc, cues:[], frames:0, start:performance.now()};
      track.oncuechange=()=>{ for(const cue of track.activeCues)screening.cues.push(cue.id) };
      function show(){ screening.frames++; if (!v.ended) v.requestVideoFrameCallback(show) }
      v.requestVideoFrameCallback(show);
      v.onended=()=>{screening.wallSeconds=(performance.now()-screening.start)/1000;
        screening.duration=v.duration;screening.dropped=v.getVideoPlaybackQuality().droppedVideoFrames};
      v.muted=true;
      return v.play()
    }""")
    for t in (3,7,11,16,21,25,31,38,42,47,50,53,57):
        page.wait_for_function("t=>film.currentTime>=t",arg=t)
        page.locator('video').screenshot(path=folder/f'{lang}-{t}.png')
    page.wait_for_function("screening.wallSeconds>0")
    item=page.evaluate("screening")
    assert item["language"]==lang and item["rate"]==1 and item["duration"]==60
    assert item["cues"]==list(map(str,range(1,22))),item
    assert item["frames"]>1500 and 59<=item["wallSeconds"]<90,item
    print(item,flush=True)
    browser.close()
    return item

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        observed=[play(pw,args.base,args.out,*row) for row in (("en",1440,900),("zh-Hant",390,844))]
    (args.out/"playback.json").write_text(json.dumps(observed,indent=2)+"\n")
