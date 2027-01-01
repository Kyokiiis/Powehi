"""Local tests for the name editor. They only write inside a temporary directory."""
import os,sys, tempfile, shutil, runpy, json, subprocess, re, time, base64
from pathlib import Path
from unittest import mock
from datetime import datetime, timezone
from hashlib import sha256
import tkinter as tk

HOME=Path(__file__).resolve().parent.parent
lib=runpy.run_path(str(HOME/"Studio/identity.py"))
ui=runpy.run_path(str(HOME/"Rename project.pyw"))
passed=[]
def expect(value,label):
    if not value:raise AssertionError(label)
    passed.append(label)
def native_literals(folder,name,toolchain,out):
    def text(n):return (folder/'Source'/n).read_text(encoding="utf-8")
    def capture(pat,body):
        s=re.search(pat,body)
        if not s:raise ValueError("Display line absent")
        return s.group(1)
    rust=lib["R"]
    page=text(rust+"gpui/page.rs")
    st=capture(r'const SECTION_TEXT: &CStr = c"([^"]+)";',text(rust+"settings.rs"))
    new_card=text(rust+"gpui/cloudz.rs")
    header=capture(r'const PRODUCT: &str = "([^"]+)";',new_card)
    credit=capture(r'const CREDIT: &str = "(Modified by [^"]+)";',new_card)
    label=header if 'Self::General => cloudz::PRODUCT,' in text(rust+'gpui.rs') else None
    expect('mod cloudz;' in text(rust+'gpui.rs') and 'super::cloudz::identity(b, &counts)' in page and 'b.text_line_weighted(PRODUCT,' in new_card, 'Native page calls private Settings header for '+name)
    expect('let total = all.len()' in page and 'plugin.state.is_on()' in page and 'No plugins installed yet' in page and 'Action::ReloadAll' in page and 'Action::OpenDevTools' in page,'Version, plugin count and header actions stay live for '+name)
    general=text(rust+'gpui/general.rs')
    order=[general.index('root = heading(b, root, "'+section+'")') for section in ["Appearance","Chat","Startup and updates","Developer tools","About "+name]]
    expect(order==sorted(order) and "cloudz::about(b, RELEASE)" in general,"General page order and About link for "+name)
    expect(all(t in new_card for t in ["Powehi.png","CloudzSoftworksIcon.png","mark(b, false)","mark(b, true)","OnceLock"]) and "http:" not in new_card and "https:" not in new_card,"Two offline product and credit icons for "+name)
    greeting=capture(r'title:\s+"(Welcome to [^"]+)"',text(rust+"onboarding.rs"))
    expect((st,header,credit,label,greeting)==(name+" Settings",name,lib["HEADER"],name,"Welcome to "+name),"Exact serialized header, credit and greeting for "+name)
    expect('const NAME: &[u8] = b"Sunbird";' in text(rust+"settings.rs"),"Fixed-size compatibility text intact for "+name)
    expect('format!("{CREDIT}\\n{counts}")' in new_card and 'b.text_block(PRODUCT, &details)' in new_card,"Fallback text intact for "+name)
    if not toolchain:return
    # Compile only independently validated literals in a fresh, data-only module.
    # No source module or macro from the third-party project is loaded.
    sample='#![no_std]\n#![forbid(unsafe_code)]\npub const CATEGORY: &core::ffi::CStr = c"'+st+'";\n'
    for key,val in (("NAME",header),("CREDIT",credit),("LABEL",label),("WELCOME",greeting)):
        sample+='pub const '+key+': &str = '+json.dumps(val,ensure_ascii=False)+';\n'
    probe=out/'probe.rs';probe.write_text(sample,encoding="utf-8")
    subprocess.run([toolchain,"--edition=2024","-Dwarnings","--crate-name","identity_literals","--crate-type=lib","--emit=metadata",str(probe),"-o",str(out/"identity_literals.rmeta")],check=True,timeout=30)
    passed.append("Isolated Rust string checks for "+name)
def hexdigest(target):return sha256(target.read_bytes()).hexdigest()

def run():
    report=lib["verify"]()
    current=report['title']
    expect(report["originalFileCount"]==1032 and report["unchanged"]==1020,"Audit all original files, 1,020 unchanged")
    expect(report["copyChanges"]==45 and len(report["editedFiles"])==12 and len(report["nativeFiles"])==2,"Desktop UI edits and native header files")
    with tempfile.TemporaryDirectory(prefix="powehi-identity-") as temp:
        sandbox=Path(temp)
        png=lib["ICON"]
        spiral=lib["SPIRAL"]
        touched=report["editedFiles"]+report["nativeFiles"]+["LICENSE","PRIVATE-CHANGES.md",".private-identity/"+png,".private-identity/"+spiral]
        templates=["Studio/"+p for p in [png,spiral,"cover.html","identity.py","cloudz.rs.in","cloudz_ink.rs","hero.original.txt","favicon.original.txt"]]
        for rel in ["Identity.json","Preview.html"]+templates+["Source/"+p for p in touched]:
            src=HOME/rel;dst=sandbox/rel;dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dst)
        original_png=lib["icon_bytes"](sandbox)
        product_png=lib["product_bytes"](sandbox)
        expect(hexdigest(sandbox/"Source/.private-identity"/spiral)==report["productSHA256"]==sha256(product_png).hexdigest(),"Exact selected duotone spiral and source asset")
        expect(hexdigest(sandbox/"Source/.private-identity"/png)==report["iconSHA256"]==sha256(original_png).hexdigest(),"Exact Cloudz Softworks PNG in private source")
        expect(".private-identity/"+png in (sandbox/"Source/README.md").read_text(encoding="utf8"),"Private README references supplied PNG")
        def digest():return {p:hexdigest(sandbox/p) for p in ["Identity.json","Preview.html"]+["Source/"+r for r in touched]}
        def rust(n):native_literals(sandbox,n,os.getenv("SC_RUSTC"),sandbox)
        initial=digest()
        rust(current)
        invalid=[""," ","  ",".env","C:/other","..\\escape","Line\nBreak",'bad"','x<z>','hi{bad}',"x"*27,"Discord","Sunbird","a\u202eb","🚩","name."]
        for bad in invalid:
            try:lib["apply_name"](bad,sandbox)
            except ValueError:pass
            else:raise AssertionError("Bad name went through")
        expect(digest()==initial,"Invalid inputs cause no writes")
        page=sandbox/'Source'/lib["R"]/"gpui/page.rs"
        original=page.read_bytes()
        page.write_bytes(original+b'\n// local note\n')
        win=tk.Tk();win.withdraw()
        try:
            controls=ui["editor"](win,sandbox)
            expect((win.spiral.width(),win.spiral.height())==(128,128) and win.spiral.transparency_get(0,0),"Tk uses the transparent 128px product icon")
            expect((win.publisher.width(),win.publisher.height())==(512,512),"Tk decodes supplied full-resolution logo")
            expect(win.publisher.transparency_get(0,0) and not win.publisher.transparency_get(222,292) and win.publisher.get(222,292)==(255,255,255),"Publisher mark uses transparent canvas and white foreground")
            expect(win.state()=="withdrawn","No visible desktop window")
            expect(controls["save"].cget("state")=="disabled","No accidental save when unchanged")
            controls["value"].set("copper skies")
            controls["revert"].invoke()
            expect(controls["title"].cget("text")==current,"Revert preview")
            controls["value"].set("a{")
            expect(controls["save"].cget("state")=="disabled","Invalid name disabled")
            for name in ["copper skies","Brisé 2",current]:
                controls["value"].set(name);controls["save"].invoke()
                expect(lib["read_state"](sandbox)[0]==name,"Editor saves "+name)
                rendered=(sandbox/"Preview.html").read_text(encoding='utf8')
                expect("<h1>"+name+"</h1>" in rendered and "<b>"+name+" Settings</b>" in rendered,"Preview follows "+name)
                expect(rendered.count("data:image/png;base64,"+base64.b64encode(original_png).decode("ascii"))==1 and rendered.count("data:image/png;base64,"+base64.b64encode(product_png).decode("ascii"))==2,"Publisher, product and favicon match for "+name)
                expect("Saved to" in controls["hint"].cget("text"),"Save feedback for "+name)
                rust(name)
                expect(page.read_bytes().endswith(b'// local note\n'),"Unrelated hand edits kept for "+name)
        finally:win.destroy()
        page.write_bytes(original)
        final=digest()
        expect(all(final["Source/"+f]==initial["Source/"+f] for f in touched if f not in ["README.md","PRIVATE-CHANGES.md"]),"Names round trip without source drift")
        expect(lib["apply_name"](current,sandbox)==0,"Reapplying current name writes nothing")
        page.write_bytes(original.replace(b"super::cloudz::identity(",b"manual_title(",1))
        edited=digest()
        try:lib['apply_name']("Needs review",sandbox)
        except ValueError:pass
        else:raise AssertionError("Conflicting manual rename accepted")
        expect(digest()==edited,"Conflicting label edits fail before any file is changed")
        page.write_bytes(original)
        old=lib["put"];ticks=0
        def fail_one(path,data):
            nonlocal ticks
            ticks+=1
            if ticks==4:raise OSError("Simulated disk write failure")
            return old(path,data)
        with mock.patch.dict(lib['apply_name'].__globals__,{"put":fail_one}):
            try:lib['apply_name']("Recovery test",sandbox)
            except OSError:pass
            else:raise AssertionError("No failure simulated")
        expect(digest()==final,"Mid-save failure restores prior files")
        expect(len(list((sandbox/"History"/"Edits").glob("*/after.json")))==3,"Three verified rename snapshots")
        expect(hexdigest(sandbox/"Source"/"LICENSE")==lib["LICENCE"],"EUPL license hash preserved")
        (sandbox/"Studio"/png).write_bytes(b"changed")
        try:lib["apply_name"]("Wrong logo",sandbox)
        except ValueError:pass
        else:raise AssertionError("Missing logo validation")
        expect(digest()==final,"Unexpected publisher icon change cannot overwrite source")
    return {"date":datetime.now(timezone.utc).isoformat(),"scope":"Label edits, local editor and isolated literal checks only. No third-party source is executed. No live Phoenix test.","results":report,"checks":passed,"passed":len(passed),"invalidCases":len(invalid),"rustChecks":bool(os.getenv("SC_RUSTC"))}

if __name__=="__main__":
    results=run()
    print(json.dumps(results,indent=2,ensure_ascii=False))
