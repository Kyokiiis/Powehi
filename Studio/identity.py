"""Local-only presentation editor for the private Windows source tree."""
from __future__ import annotations
from pathlib import Path
from datetime import date,datetime,timezone
from hashlib import sha256
import sys, json, re, os, tempfile, html, unicodedata, base64

HOME=Path(__file__).resolve().parent.parent
ORIGINAL="b0b1c56af6d7c29420aead0377376f0e408c689f"
LICENCE="655cca4a63ddba8508d0657bdb035c76827e92958f0e87a51001616a977bb99b"
STATE="Identity.json"
HEADER="Modified by Cloudz Softworks"
ICON="CloudzSoftworksIcon.png"
ICON_SHA="c3a1f793de5d5425dba057106f5893cd471cc30ab97a4fc86e369ae7fd23524c"
MADE="Made by Cloudz Softworks"
APP="Pōwehi"
SPIRAL="Powehi.png"
SPIRAL_SHA="0e1db862f1988ce6ad7f907ba59c6f8d999d0f38cfc70756c39d6013d141b414"
FIRST="2027-01-01"
R="crates/runtime-desktop/src/"
U="crates/ui-desktop/src/"
HASH=lambda b:sha256(b).hexdigest()

def name_check(value):
    if not isinstance(value,str): raise ValueError("Enter a display name.")
    v=unicodedata.normalize("NFC",value.strip())
    if not 1<=len(v)<=26 or not v[0].isalnum() or any(not x.isalnum() and x not in " ._-" for x in v):
        raise ValueError("Use 1–26 letters, digits, spaces, dots, underscores or hyphens. Begin with a letter or digit.")
    if len(v.encode("utf-8"))>60 or v.endswith(".") or "  " in v:
        raise ValueError("Use single spaces and no final dot. Keep the name under 61 UTF-8 bytes.")
    if v.casefold() in {"discord","phoenix","discord phoenix","sunbird","endcord","vencord"}:
        raise ValueError("Choose a distinct name for your private fork.")
    return v

def metadata(name,modified):
    return (json.dumps({"displayName":name_check(name),"credit":HEADER,"upstream":"Sunbird",
                        "publisherIcon":ICON,"publisherIconSHA256":ICON_SHA,
                        "productIcon":SPIRAL,"productIconSHA256":SPIRAL_SHA,
                        "version":"0.9.0","sourceCommit":ORIGINAL,"firstModified":FIRST,
                        "lastModified":date.fromisoformat(modified).isoformat(),"scope":"local-source-only"},
                       ensure_ascii=False,indent=2)+"\n").encode()

def read_state(root=HOME):
    data=json.loads((root/STATE).read_text(encoding="utf-8-sig"))
    if data["sourceCommit"]!=ORIGINAL or data["credit"]!=HEADER:raise ValueError("Unexpected project identity.")
    return name_check(data["displayName"]),date.fromisoformat(data["lastModified"]).isoformat()

def rules(name,modified,root=HOME):
    """Map the original desktop UI to the private display edition, keeping all actions intact."""
    name=name_check(name)
    banner=('<div align="center">\n\n<img src=".private-identity/'+SPIRAL+'" alt="'+name+'" width="64">\n\n'
            '# '+name+'\n\n<img src=".private-identity/'+ICON+'" width="18" alt=""> **'+HEADER+'**  \nPrivate desktop edition based on Sunbird 0.9.0  \n'
            'First modified '+FIRST+' · Latest identity change '+modified+' · [Notices](PRIVATE-CHANGES.md) · [EUPL 1.2](LICENSE)\n\n'
            '</div>\n\n---\n\n## Original Sunbird documentation\n\n')
    old_hero=safe_path(root,'Studio/hero.original.txt').read_text(encoding='utf8')
    old_fav=safe_path(root,'Studio/favicon.original.txt').read_text(encoding='utf8')
    spiral='data:image/png;base64,'+base64.b64encode(product_bytes(root)).decode('ascii')
    return {
       'README.md': [('<div align="center">\n\n<picture>',banner+'<div align="center">\n\n<picture>')],
       R+'settings.rs': [('c"Sunbird Settings"', 'c"'+name+' Settings"')],
       R+'gpui.rs': [('mod chrome;','mod chrome;\nmod cloudz;'),
                     ('Self::General => "Sunbird",','Self::General => cloudz::PRODUCT,')],
       R+'gpui/page.rs': [(old_hero,
          '   let mut hero = b.card(8.0, 12.0, 12.0, 0.24);\n'
          '   let mut top = b.h_row(12.0, true);\n'
          '   top = b.push_div(top, super::cloudz::identity(b, &counts));')],
       R+'gpui/plugins.rs': [
          ('"Open Plugin Catalog to install plugins."','"No plugins installed in '+name+'. Browse the catalog when you are ready."')],
       R+'gpui/themes.rs': [
          ('"One theme shows at a time. Turning it off brings back Discord\'s colors."','"Choose one theme for '+name+'. Turn it off to restore Discord’s colors."')],
       R+'app_icon.rs': [
          ('"Choose an App Icon (.png)"','"'+name+' · Choose an app icon (.png)"'),
          ('"A PNG you choose shows on the shortcuts that start Sunbird at once, and on the taskbar once \\\n       Discord starts again."',
           '"Your '+name+' shortcut icon changes immediately. The taskbar updates the next time Discord opens."'),
          ('"Sunbird cannot draw that PNG: {err}"','"'+name+' cannot display this PNG. {err}"')],
       R+'gpui/general.rs': [
          ('   root = heading(b, root, "Developer");\n   root = b.push_div(root, developer_card(b));',
           '   root = heading(b, root, "Appearance");\n   root = b.push_div(root, appearance_card(b));'),
          ('   root = heading(b, root, "Startup");','   root = heading(b, root, "Startup and updates");'),
          ('   root = heading(b, root, "Appearance");\n   root = b.push_div(root, appearance_card(b));\n   root\n}',
           '   root = heading(b, root, "Developer tools");\n   root = b.push_div(root, developer_card(b));\n'
           '   root = heading(b, root, "About '+name+'");\n   b.push_div(root, super::cloudz::about(b, RELEASE))\n}'),
          ('"Auto-update Sunbird on launch"','"Automatic updates from Sunbird"'),
          ('"Download the newest Sunbird loader and update plugins each time the launcher starts Discord."',
           '"Upstream updates can replace your private '+name+' changes. Plugin updates are included."'),
          ('"Sunbird Updates"','"Sunbird upstream releases"'),
          ('"Sunbird Discord Server"','"Sunbird community"'),
          ('"Get help, report bugs, and follow new releases."','"Support for the original Sunbird project. Cloudz Softworks maintains this private edition."'),
          ('"Enable Sunbird Developer Mode?"','"Enable developer mode in '+name+'?"'),
          ('of Sunbird works."','of '+name+' works."'),
          ('"Show Sunbird\'s menu in the {place}.','"Show the '+name+' menu in the {place}.'),
          ('"Start Sunbird on login",','"Start '+name+' on login",'),
          ('"Open Discord with Sunbird when you sign in to your computer."','"Open Discord with '+name+' when you sign in to your computer."'),
          ('"Open Discord in the system tray when Sunbird starts at Windows sign-in."','"Open Discord in the system tray when '+name+' starts at Windows sign-in."')],
       R+'onboarding.rs': [
          ('"Welcome to Sunbird"', '"Welcome to '+name+'"'),
          ('"Sunbird is running inside Discord. Choose how it starts; you can change this \\\n                    any time in User Settings -> Sunbird -> General."',
           '"'+HEADER+' · Based on Sunbird.\\n\\n\\\n                    Choose how '+name+' starts. Change this later in \\\n                    User Settings → '+name+' → Startup and updates."'),
          ('"Auto-update Sunbird on launch"','"Automatic updates from Sunbird"'),
          ('"Download the newest Sunbird loader each time the launcher starts Discord."','"An upstream update can replace the private '+name+' interface."'),
          ('"Start Sunbird on login",','"Start '+name+' on login",'),
          ('"Open Discord with Sunbird when you sign in to your computer."','"Open Discord with '+name+' when you sign in to your computer."')],
       U+'dashboard.html': [
          ('<title>Sunbird DevTools</title>','<title>'+name+' DevTools</title>'),
          (old_fav,'<link rel="icon" type="image/png" href="'+spiral+'">'),
          ('  .brand { font-weight: 600; letter-spacing: 0.01em; }',
           '  .brand { display:flex; align-items:center; gap:9px; font-weight:600; white-space:nowrap; }\n'
           '  .brand img { height:26px; width:26px; flex:none; }\n'
           '  .brand small { display:block; color:var(--soft); font-size:10px; font-weight:400; line-height:1.25; }\n'
           '  @media (max-width:1050px) { header { height:auto; min-height:52px; flex-wrap:wrap; padding-block:8px; } }'),
          ('<div class="brand">Sunbird DevTools</div>','<div class="brand" title="Based on Sunbird 0.9.0"><img alt="" src="'+spiral+'"><span>'+name+' DevTools<small>'+HEADER+'</small></span></div>')],
       U+'lib.rs': [
          ('Self::OpenDevtools => "Open DevTools",','Self::OpenDevtools => "Open '+name+' DevTools",'),
          ('"Import Theme (.css, .json, .zip) or Icon Pack (.json)"','"'+name+' · Import a theme or icon pack"'),
          ('"Choose a File for the Command"','"'+name+' · Choose a file for this command"'),
          ('"Sunbird Plugins"','"Compatible plugins"'),
          ('Os::notify("Sunbird", "Copied DevTools URL")','Os::notify("'+name+'", "Copied DevTools URL")'),
          ('Os::notify("Sunbird", message);','Os::notify("'+name+'", message);'),
          ('Os::notify("Sunbird", title);','Os::notify("'+name+'", title);'),
          ('"Install Sunbird Plugin (.js, .wasm)"','"'+name+' · Install plugin (.js, .wasm)"'),
          ('"Import Sunbird Plugin List (.json)"','"'+name+' · Import plugin list (.json)"'),
          ('DASHBOARD_HTML.contains("<title>Sunbird")','DASHBOARD_HTML.contains("<title>'+name+' DevTools</title>")')],
       U+'windows.rs':[('"Sunbird — Click for DevTools"','"'+name+' · Cloudz Softworks — Open DevTools"')]
    }

def notice(name,modified):
    return ('# '+name+'\n\n**'+HEADER+'**\n\nPrivate desktop edition of Sunbird 0.9.0. '
        'First modified '+FIRST+'. Latest identity change '+modified+'.\n\n'
        'Cloudz Softworks is credited for the local modifications, visual identity, editor and presentation copy. '
        'The [product icon](.private-identity/'+SPIRAL+') is the supplied duotone spiral. '
        'The white two-cloud mark is the supplied [Cloudz Softworks icon](.private-identity/'+ICON+'). '
        'The original platform and its artwork remain credited to the Sunbird contributors. '
        'This private edition has no affiliation with Discord or upstream maintainers.\n\n'
        'The original [licence](LICENSE), legal notices, technical identifiers, security warnings, '
        'updater attribution, compatibility labels, and links to original services are retained. '
        'The changes cover the shared Settings header, section order, About card, first launch, menus, file pickers, notifications, developer dashboard, desktop presentation and documentation. '
        'The name editor makes no changes to running clients, applications, account data, '
        'autostart, plugins or themes. The upstream source contains its original features. '
        'This is a source tree. It has not been installed or verified in Discord.\n\n'
        'Upstream revision [b0b1c56](https://github.com/sunbird-tools/sunbird/tree/'+ORIGINAL+'). '
        'The modifications in this copy follow the EUPL 1.2. Read sections 2, 3 and 5 before sharing.\n').encode()

def safe_path(root,relative):
    path=root/relative
    if not path.resolve().is_relative_to(root.resolve()):raise ValueError("Outside the private workspace.")
    for part in (path,*path.parents):
        if part==root:break
        if part.is_symlink() or (hasattr(part,"is_junction") and part.is_junction()):
            raise ValueError("Linked paths are not editable.")
    if path.exists() and path.stat().st_nlink>1:raise ValueError("Hard-linked files are not editable.")
    return path

def render_text(data,relative,old_rules,new_rules):
    if len(old_rules)!=len(new_rules):raise ValueError("Label mapping changed.")
    saved=data.decode("utf-8")
    changes=[]
    for old,new in zip(old_rules,new_rules):
        if saved.count(old)!=1:raise ValueError("A label in "+relative+" has been edited. Your work was left intact.")
        begin=saved.index(old);changes.append((begin,begin+len(old),new))
    last=len(saved)
    for start,end,sub in sorted(changes,reverse=True):
        if end>last:raise ValueError("Some label ranges overlap.")
        saved=saved[:start]+sub+saved[end:];last=start
    return saved.encode()

def icon_bytes(root):
    mark=safe_path(root,"Studio/"+ICON).read_bytes()
    if HASH(mark)!=ICON_SHA:raise ValueError("The supplied Cloudz Softworks icon has changed.")
    return mark

def product_bytes(root):
    image=safe_path(root,"Studio/"+SPIRAL).read_bytes()
    if HASH(image)!=SPIRAL_SHA:raise ValueError("Unexpected Pōwehi spiral. Your project was left intact.")
    return image

def native_files(root,name):
    return {R+"gpui/cloudz.rs":safe_path(root,"Studio/cloudz.rs.in").read_bytes().replace(b"@@NAME@@",name_check(name).encode()),
            R+"gpui/cloudz_ink.rs":safe_path(root,"Studio/cloudz_ink.rs").read_bytes()}

def cover(root,name):
    html_template=safe_path(root,"Studio/cover.html").read_text(encoding="utf-8")
    mark="data:image/png;base64,"+base64.b64encode(icon_bytes(root)).decode("ascii")
    spiral="data:image/png;base64,"+base64.b64encode(product_bytes(root)).decode("ascii")
    return html_template.replace("@@NAME@@",html.escape(name_check(name))).replace("@@MARK@@",mark).replace("@@SPIRAL@@",spiral).encode()

def plan(root,new_name,modified,first=False):
    if HASH(safe_path(root,'Source/LICENSE').read_bytes())!=LICENCE:raise ValueError("Original license missing or modified.")
    new_name=name_check(new_name)
    new_rules=rules(new_name,modified,root)
    if first:
        if (root/STATE).exists():raise ValueError("Project is already initialized.")
        old_rules=new_rules
    else:
        previous,prior_date=read_state(root)
        old_rules=rules(previous,prior_date,root)
    edits={}
    for key,items in new_rules.items():
        path=safe_path(root,'Source/'+key)
        data=path.read_bytes()
        before=[pair[0 if first else 1] for pair in old_rules[key]]
        changed=render_text(data,key,before,[b for a,b in items])
        if data!=changed: edits[path]=(data,changed)
    extras=[("Preview.html",cover(root,new_name)),
            ("Source/PRIVATE-CHANGES.md",notice(new_name,modified)),
            ("Source/.private-identity/"+ICON,icon_bytes(root)),
            ("Source/.private-identity/"+SPIRAL,product_bytes(root)),
            (STATE,metadata(new_name,modified))]
    generated=native_files(root,new_name)
    old_native={} if first else native_files(root,previous)
    for key,value in generated.items():
        path=safe_path(root,"Source/"+key)
        if not first and path.read_bytes()!=old_native[key]:
            raise ValueError("The custom Settings source has manual edits. They were preserved.")
        extras.append(("Source/"+key,value))
    for key,after in extras:
        path=safe_path(root,key)
        data=path.read_bytes() if path.exists() else None
        if first and data is not None:raise ValueError("A generated file already exists.")
        if not first and key=="Preview.html" and data is not None and data!=cover(root,previous):
            raise ValueError("The preview has manual edits. Save a copy before renaming.")
        if not first and key=="Source/PRIVATE-CHANGES.md" and data!=notice(previous,prior_date):
            raise ValueError("The change notice has custom edits. No files changed.")
        if not first and key.startswith("Source/.private-identity/") and data!=after:
            raise ValueError("The project mark has changed. No files changed.")
        if data!=after:edits[path]=(data,after)
    return edits

def put(path,payload):
    path.parent.mkdir(parents=True,exist_ok=True)
    tag=None
    if os.name=="nt" and path.is_file():
        try:tag=Path(str(path)+":Zone.Identifier").read_bytes()
        except FileNotFoundError:pass
    fd,tmp=tempfile.mkstemp(prefix=".identity-",suffix=".tmp",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(payload);f.flush();os.fsync(f.fileno())
        if tag is not None:Path(tmp+":Zone.Identifier").write_bytes(tag)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.remove(tmp)

def apply_name(new_name,root=HOME,first=False):
    new_name=name_check(new_name)
    stamp=datetime.now(timezone.utc)
    edits=plan(root,new_name,stamp.date().isoformat(),first)
    if not edits:return 0
    backup=safe_path(root,'History/Edits/'+stamp.strftime("%Y%m%dT%H%M%S-%fZ"))
    backup.mkdir(parents=True,exist_ok=False)
    for path,(prev,after) in edits.items():
        if prev is not None:
            snapshot=backup/(str(path.relative_to(root))+".original")
            snapshot.parent.mkdir(parents=True,exist_ok=True);snapshot.write_bytes(prev)
    done=[]
    try:
        for path,(prev,next_data) in edits.items():
            if (path.read_bytes() if path.exists() else None)!=prev:raise ValueError("A file changed while saving.")
            put(path,next_data);done.append(path)
        if any(p.read_bytes()!=data for p,(_,data) in edits.items()):raise ValueError("Read-back verification failed.")
        if plan(root,new_name,stamp.date().isoformat()):raise ValueError("The label update was incomplete.")
        record={str(k.relative_to(root)):HASH(after) for k,(_,after) in edits.items()}
        (backup/'after.json').write_text(json.dumps(record,indent=2),encoding="utf8")
    except BaseException:
        for path in reversed(done):
            prev,changed=edits[path]
            if not path.exists() or path.read_bytes()!=changed:continue
            if prev is None:path.unlink()
            else:put(path,prev)
        raise
    return len(edits)

def verify(root=HOME):
    active,modified=read_state(root)
    baseline_path=safe_path(root,"History/Sunbird 0.9.0")
    manifest=json.loads((baseline_path/"inventory.json").read_text(encoding="utf8"))
    if manifest["commit"]!=ORIGINAL:raise ValueError("Unexpected revision.")
    updated=rules(active,modified,root);changed=[];preserved=0
    for key,digest in manifest['files'].items():
        path=safe_path(root,'Source/'+key)
        raw=path.read_bytes()
        if key in updated:
            original=(baseline_path/(key+'.original')).read_bytes()
            if HASH(original)!=digest:raise ValueError("Damaged snapshot "+key)
            spec=updated[key]
            if render_text(original,key,[a for a,b in spec],[b for a,b in spec])!=raw:raise ValueError("Unexpected additional edits in "+key)
            changed.append(key)
        elif HASH(raw)!=digest:raise ValueError("Other source changes in "+key)
        else:preserved+=1
    if plan(root,active,modified):raise ValueError("Source and identity differ.")
    return {"title":active,"credit":HEADER,"upstream":"Sunbird 0.9.0","sha256":manifest["source"],
       "unchanged":preserved,"originalFileCount":len(manifest["files"]),"editedFiles":changed,
       "copyChanges":sum(len(v) for v in updated.values()),"iconSHA256":ICON_SHA,"productSHA256":SPIRAL_SHA,
       "nativeFiles":list(native_files(root,active)),"license":LICENCE,"deployed":False}

if __name__=="__main__":
    if sys.argv[1:]==["--initialize"]:print(apply_name(APP,first=True))
    elif sys.argv[1:]==["--verify"]:print(json.dumps(verify(),indent=2,ensure_ascii=False))
    elif len(sys.argv)==3 and sys.argv[1]=="--name":print(apply_name(sys.argv[2]))
    else:raise SystemExit("Open Rename project.pyw or use --name followed by a display name.")
