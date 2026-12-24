"""Capture actual Chromium state from the two offline fixtures; no network access."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from qa import evaluate
ROOT=Path(__file__).resolve().parent

def capture(page, mode):
    page.goto((ROOT/"interactions.html").as_uri()+"?mode="+mode)
    focus=lambda: page.evaluate("document.activeElement.id || document.activeElement.tagName.toLowerCase()")
    page.locator("#edit").click()
    first=focus(); tabs=[]
    for _ in range(3):
        page.keyboard.press("Tab"); tabs.append(focus())
    reverse=[]
    for _ in range(3):
        page.keyboard.press("Shift+Tab"); reverse.append(focus())
    page.keyboard.press("Escape"); restored=focus()
    dialog=dict(id=mode+"-modal",kind="dialog",opener="edit",first=first,inside=["title","save","cancel"],tabs=tabs,reverse=reverse,expected=["save","cancel","title"],expected_reverse=["cancel","save","title"],restored=restored,expected_restore="edit")
    note=page.locator("#note").input_value()
    page.locator("#validate").click()
    invalid=["postal","email"]
    visible=[i for i in invalid if page.locator("#"+i+"-error").is_visible()]
    associated=[i for i in invalid if page.locator("#"+i).get_attribute("aria-describedby")==i+"-error"]
    error_focus=focus()
    preserved=page.locator("#note").input_value()==note
    page.locator("#postal").fill("12345");page.locator("#email").fill("demo@example.invalid");page.locator("#validate").click()
    cleared=all(not page.locator("#"+i+"-error").is_visible() and page.locator("#"+i).get_attribute("aria-invalid") is None for i in invalid)
    form=dict(id=mode+"-form",kind="form",invalid=invalid,visible=visible,associated=associated,focus=error_focus,expected_focus="summary",preserved=preserved,cleared=cleared)
    value=page.locator("#draft").input_value()
    page.locator("#submit").click(); initial=page.evaluate("readDispatches()")
    page.locator("#submit").evaluate("(button)=>button.click()");duplicate=page.evaluate("readDispatches()")
    page.locator("#simulate").click();feedback="Retry" in page.locator("#status").inner_text()
    retry=page.locator("#submit").is_enabled(); kept=page.locator("#draft").input_value()==value
    page.locator("#submit").evaluate("(button)=>button.click()");after=page.evaluate("readDispatches()")
    page.locator("#simulate").click(); resolved=page.locator("#status").inner_text()=="Saved"
    pending=dict(id=mode+"-retry",kind="retry",initial_dispatches=initial,duplicate_dispatches=duplicate,failed_feedback=feedback,retry_enabled=retry,preserved=kept,after_retry_dispatches=after,resolved=resolved)
    return [dialog,form,pending]

def main():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None,headless=True,args=["--no-sandbox"])
        page=browser.new_page(viewport={"width":800,"height":900})
        remote=[]
        def route(r):
            if r.request.url.startswith(("http:","https:")):
                remote.append(r.request.url);r.abort()
            else:r.continue_()
        page.route("**/*",route)
        good=capture(page,"fixed");bad=capture(page,"broken")
        browser.close()
        report=[evaluate(x) for x in good+bad]
        assert all(x["status"]=="pass" for x in report[:3]),report
        assert all(x["status"]=="fail" for x in report[3:]),report
        assert not remote,remote
        (ROOT/"evidence"/"browser-traces.json").write_text(json.dumps(good+bad,indent=2)+"\n")
        (ROOT/"evidence"/"browser-report.json").write_text(json.dumps(report,indent=2)+"\n")
        print("Chromium: three fixed contracts passed; three intentionally broken contracts failed; no HTTP(S) requests.")
if __name__=="__main__":main()
