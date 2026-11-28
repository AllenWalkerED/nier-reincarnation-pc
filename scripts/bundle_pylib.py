"""Bundles the setup's Python packages for Linux, unpacked, one folder per CPython.

The Linux launcher runs the player's own python3 with tools/pylib/cp3XY and
tools/pylib/common (what every version shares) on PYTHONPATH (launcher/linux/src/main.rs, bundled_pylib), so the setup needs no
venv (a separate package on Debian and Ubuntu), no pip and no internet. The
versions are the Windows release's (its tools/python), which are tested.

    python scripts/bundle_pylib.py --out <release folder>/tools/pylib [--versions 3.10,3.11,3.12,3.13,3.14]

Needs pip (any OS: it downloads the manylinux wheels, it does not install them).
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PACKAGES = [
    "UnityPy==1.25.2",
    "texture2ddecoder==1.0.6",
    "Pillow==13.0.0",
    "pycryptodome==3.21.0",
    "lz4==4.4.5",
    "msgpack==1.1.1",
    "fonttools",
]
PLATFORMS = ["manylinux2014_x86_64", "manylinux_2_17_x86_64", "manylinux_2_28_x86_64"]


def unpack(wheel: Path, dest: Path):
    """A wheel is a zip: its files go to dest, its .data/purelib and platlib too."""
    with zipfile.ZipFile(wheel) as z:
        for info in z.infolist():
            name = info.filename
            parts = name.split("/")
            if parts[0].endswith(".data"):
                if len(parts) < 3 or parts[1] not in ("purelib", "platlib"):
                    continue  # scripts, headers: not needed to import
                name = "/".join(parts[2:])
            target = dest / name
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, open(target, "wb") as out:
                shutil.copyfileobj(src, out)


def bundle(version: str, out: Path) -> bool:
    tag = "cp" + version.replace(".", "")
    # The Windows release's versions first; a Python they do not support (3.10
    # for Pillow 13, 3.14 for msgpack 1.1.1) takes the newest that do.
    for packages in (PACKAGES, [p.split("==")[0] for p in PACKAGES]):
        if fetch(version, tag, packages, out):
            return True
    return False


def fetch(version: str, tag: str, packages, out: Path) -> bool:
    with tempfile.TemporaryDirectory() as work:
        cmd = [sys.executable, "-m", "pip", "download", "--quiet", "--dest", work, "--only-binary=:all:",
               "--python-version", version, "--implementation", "cp"]
        for p in PLATFORMS:
            cmd += ["--platform", p]
        r = subprocess.run(cmd + packages, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"{tag}: not bundled ({(r.stderr.strip().splitlines() or ['?'])[-1]})")
            return False
        dest = out / tag
        shutil.rmtree(dest, ignore_errors=True)
        dest.mkdir(parents=True)
        wheels = sorted(Path(work).glob("*.whl"))
        for w in wheels:
            unpack(w, dest)
        print(f"{tag}: {len(wheels)} wheels: " + ", ".join(w.name.split("-")[0] + "-" + w.name.split("-")[1] for w in wheels))
    return True


def tree(path: Path):
    """What a package folder or file holds: relative names and contents."""
    if path.is_file():
        return path.read_bytes()
    return sorted((str(f.relative_to(path)), f.read_bytes()) for f in path.rglob("*") if f.is_file())


def share(out: Path, tags):
    """Packages the same in every version's folder (pure Python) move to common/."""
    common = out / "common"
    shutil.rmtree(common, ignore_errors=True)
    common.mkdir()
    first = out / tags[0]
    moved = 0
    for entry in sorted(first.iterdir()):
        others = [out / t / entry.name for t in tags[1:]]
        if not all(o.exists() for o in others):
            continue
        ref = tree(entry)
        if all(tree(o) == ref for o in others):
            shutil.move(str(entry), str(common / entry.name))
            for o in others:
                shutil.rmtree(o) if o.is_dir() else o.unlink()
            moved += 1
    print(f"common: {moved} packages and files shared by {', '.join(tags)}")


def drop_fmod(out: Path):
    """UnityPy pulls in fmod_toolkit, which bundles FMOD (not ours to ship): the
    Windows release's stand-in replaces it (tools/fmod_toolkit_stub), as there."""
    for d in out.iterdir():
        for entry in list(d.glob("fmod_toolkit*")) + list(d.glob("pyfmodex*")):
            shutil.rmtree(entry) if entry.is_dir() else entry.unlink()
    stub = Path(__file__).resolve().parent.parent / "tools" / "fmod_toolkit_stub"
    shutil.copytree(stub, out / "common" / "fmod_toolkit", ignore=shutil.ignore_patterns("__pycache__"))
    print("fmod_toolkit: the stand-in (no FMOD)")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--versions", default="3.10,3.11,3.12,3.13,3.14")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    done = ["cp" + v.strip().replace(".", "") for v in a.versions.split(",") if bundle(v.strip(), a.out)]
    if not done:
        sys.exit("no Python version could be bundled")
    if len(done) > 1:
        share(a.out, done)
    else:
        (a.out / "common").mkdir(exist_ok=True)
    drop_fmod(a.out)


if __name__ == "__main__":
    main()
