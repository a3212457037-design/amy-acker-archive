"""Package versioned source and its verified build overlay, never a full site."""
from pathlib import Path
import base64
import hashlib
import json
import re
from zipfile import ZipFile, ZIP_DEFLATED
import blake3


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pack():
    deployed = json.loads(Path("deployed.json").read_text())
    version = deployed["version"]
    require(re.fullmatch(r"R[1-9][0-9]*", version), "Invalid version")
    manifest = json.loads(Path("batches/manifest.json").read_text())
    require(manifest == deployed["manifest"], "Build differs from deployed.json")
    required = {"/index.html", "/en/index.html", "/sitemap.xml", "/favicon.ico", "/favicon-96x96.png"}
    require(required <= manifest.keys(), "Build manifest is incomplete")
    site = Path("site")
    files = {"/" + f.relative_to(site).as_posix(): f for f in site.rglob("*") if f.is_file()}
    require(files.keys() == manifest.keys(), "Missing site/ files or stale output")
    for key, f in files.items():
        raw = base64.b64encode(f.read_bytes()) + f.suffix[1:].encode()
        require(blake3.blake3(raw).hexdigest()[:32] == manifest[key], f"Bad hash for {key}")

    sources = Path("release-files.txt").read_text().splitlines()
    require({"_worker.js", "orig/index.html", "recover.py", "release.py",
             "release-files.txt", "deployed.json"} <= set(sources), "Missing source entries")
    inputs = [Path(name) for name in sources] + list(files.values()) + [Path("batches/manifest.json")]
    for f in inputs:
        require(f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(Path.cwd()),
                f"Invalid or missing input {f}")
    name = Path(f"Amy-Archive-{version}-source-overlay.zip")
    # Exclusive creation also protects earlier exports if a release is run twice.
    with name.open("xb") as output:
        try:
            with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=6) as z:
                for f in inputs:
                    z.write(f, f.as_posix())
            output.flush()
            with ZipFile(name) as z:
                require(z.testzip() is None and len(z.namelist()) == len(inputs), "ZIP verification failed")
        except BaseException:
            output.close()
            name.unlink(missing_ok=True)
            raise
    print(name, hashlib.sha256(name.read_bytes()).hexdigest())
    print("Source and verified build overlay only. Media and site verification files are separate.")


if __name__ == "__main__":
    pack()
