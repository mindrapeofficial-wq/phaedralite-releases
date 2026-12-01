from pathlib import Path
import hashlib,json,sys,zipfile,shutil,urllib.request
root=Path("C:/pd")
stage=root/"files"
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
if "--verify-install" in sys.argv:
    installed=Path("C:/TestPhaedra")
    for f in stage.rglob("*"):
        if f.is_file(): assert sha(f)==sha(installed/f.relative_to(stage)),f
    print("Verified complete installed payload", sum(f.is_file() for f in stage.rglob("*")))
    sys.exit(0)
stage.mkdir(parents=True)
base="0.1.0-preview.15"
version=base+".1"
def package(ver,kind,digest):
    name=f"phaedralite-{ver}-windows-x64-{kind}.zip"
    target=root/name
    urllib.request.urlretrieve(f"https://github.com/mindrapeofficial-wq/phaedralite-releases/releases/download/v{ver}/{name}",target)
    assert sha(target)==digest,name
    return zipfile.ZipFile(target)
with package(base,"portable","9ee1b765c4a37c412cdccf5442f595dfc7acc10e871030774dcff13df8958bf3") as z:
    for entry in z.infolist():
        parts=Path(entry.filename).parts
        if entry.is_dir() or len(parts)<2 or parts[1] in ("portable.txt","README.md"):continue
        dst=stage.joinpath(*parts[1:]);assert dst.resolve().is_relative_to(stage)
        dst.parent.mkdir(parents=True,exist_ok=True)
        with z.open(entry) as src,dst.open("wb") as out:shutil.copyfileobj(src,out)
with package(version,"patch","687ff07f56c5c931f17c71d0f9e2e2e42e653d3c72b82414d818919aef6b2453") as z:
    patch=json.loads(z.read("patch.json"));assert patch["base"]==base and patch["version"]==version
    for entry in patch["files"]:
        dst=stage/entry["path"];assert dst.resolve().is_relative_to(stage)
        dst.parent.mkdir(parents=True,exist_ok=True)
        with z.open("files/"+entry["path"]) as src,dst.open("wb") as out:shutil.copyfileobj(src,out)
        assert sha(dst)==entry["sha256"]
(stage/"installed-version.json").write_text(json.dumps(dict(base=base,version=version)),encoding="utf-8")
print("Stage", sorted(f.name for f in stage.iterdir()))
