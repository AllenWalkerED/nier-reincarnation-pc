"""Makes the Linux release archive, NieR-Reincarnation-PC-Linux-<version>.tar.gz.

Works on any OS (the Windows release is made on Windows, and so can this be):
the archive is written directly, with the modes Linux needs (the launcher and
the server executable, everything else read-only data), which a copy on a
Windows disk would lose.

  NieR-Reincarnation-PC-Linux/
    nier-launcher            the launcher (launcher/linux, Rust + egui), native, ./nier-launcher
    server/bin/nier-server   Lunar Tear with Bunker's changes, native (GOOS=linux)
    runtime/                 the win.apk runtime (the Windows build: bin, lib, jre, clang), run in Wine/Proton
    tools/                   the setup and the patchers; tools/pylib: their Python packages, unpacked
                             per CPython (scripts/bundle_pylib.py), so the player's own python3 needs nothing
    third_party/bunker, cursors/, licenses/, README.md, LICENSE, NOTICE.md
    data/, save/, logs/, launcher/ui/   empty: filled by the setup and the game

    python scripts/package_linux.py --version 1.3.1 --out <folder>
        --launcher <nier-launcher> --server <nier-server> --runtime <a release's runtime folder>
        --pylib <bundle_pylib.py's folder> [--runtime-exe <winapk-runtime.exe to use instead>]
"""
import argparse
import io
import tarfile
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
TOP = "NieR-Reincarnation-PC-Linux"
TOOLS = ["setup_game.py", "make_client_apk.py", "fps_patch.py", "hide_slidepad.py", "patch_content.py",
         "requirements-linux.txt"]


class Archive:
    def __init__(self, path: Path):
        self.tar = tarfile.open(path, "w:gz", compresslevel=6)
        self.dirs = set()
        self.files = 0

    def _dir(self, name: str):
        parts = name.split("/")
        for i in range(1, len(parts) + 1):
            d = "/".join(parts[:i])
            if d not in self.dirs:
                self.dirs.add(d)
                info = tarfile.TarInfo(f"{TOP}/{d}" if d else TOP)
                info.type, info.mode = tarfile.DIRTYPE, 0o755
                self.tar.addfile(info)

    def file(self, name: str, source: Path, executable: bool = False):
        if "/" in name:
            self._dir(name.rsplit("/", 1)[0])
        info = tarfile.TarInfo(f"{TOP}/{name}")
        info.size = source.stat().st_size
        info.mtime = int(source.stat().st_mtime)
        info.mode = 0o755 if executable else 0o644
        with open(source, "rb") as f:
            self.tar.addfile(info, f)
        self.files += 1

    def text(self, name: str, text: str):
        if "/" in name:
            self._dir(name.rsplit("/", 1)[0])
        data = text.encode("utf-8")
        info = tarfile.TarInfo(f"{TOP}/{name}")
        info.size, info.mode = len(data), 0o644
        self.tar.addfile(info, io.BytesIO(data))
        self.files += 1

    def tree(self, name: str, source: Path, skip=()):
        self._dir(name)
        for f in sorted(source.rglob("*")):
            rel = f.relative_to(source)
            if "__pycache__" in rel.parts or any(rel.as_posix() == s for s in skip):
                continue
            if f.is_dir():
                self._dir(f"{name}/{rel.as_posix()}")
            elif f.is_file():
                self.file(f"{name}/{rel.as_posix()}", f)

    def empty(self, name: str):
        self._dir(name)

    def close(self):
        self.tar.close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--version", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--launcher", type=Path, required=True)
    p.add_argument("--server", type=Path, required=True)
    p.add_argument("--runtime", type=Path, required=True)
    p.add_argument("--pylib", type=Path, required=True)
    p.add_argument("--runtime-exe", type=Path)
    a = p.parse_args()
    if (a.runtime / "runtime" / "bin").is_dir():
        a.runtime = a.runtime / "runtime"  # an extracted Windows release
    for need in (a.launcher, a.server, a.runtime / "bin" / "winapk-runtime.exe", a.pylib / "common"):
        if not need.exists():
            raise SystemExit(f"missing: {need}")
    a.out.mkdir(parents=True, exist_ok=True)
    path = a.out / f"{TOP}-v{a.version}.tar.gz"
    tmp = path.with_suffix(".tmp")
    ar = Archive(tmp)
    ar.file("nier-launcher", a.launcher, executable=True)
    ar.file("server/bin/nier-server", a.server, executable=True)
    ar.file("cursors/nier.cur", SRC / "launcher" / "cursors" / "nier.cur")
    for part in ("bin", "lib", "jre", "clang"):
        skip = ["winapk.png"] if part == "bin" else []
        if part == "bin" and a.runtime_exe:
            skip.append("winapk-runtime.exe")
        ar.tree(f"runtime/{part}", a.runtime / part, skip=skip)
    if a.runtime_exe:
        ar.file("runtime/bin/winapk-runtime.exe", a.runtime_exe)
    for name in TOOLS:
        ar.file(f"tools/{name}", SRC / "tools" / name)
    ar.tree("tools/masterdata_patcher", SRC / "tools" / "masterdata_patcher")
    ar.tree("tools/runtime-overlay", SRC / "tools" / "runtime-overlay")
    ar.tree("tools/pylib", a.pylib)
    ar.tree("third_party/bunker", SRC / "third_party" / "bunker")
    ar.tree("licenses", SRC / "licenses")
    for name in ("README.md", "LICENSE", "NOTICE.md"):
        ar.file(name, SRC / name)
    for name in ("data", "save", "logs", "launcher/ui"):
        ar.empty(name)
    ar.close()
    tmp.replace(path)
    print(f"{path} ({path.stat().st_size / 1e6:.0f} MB, {ar.files} files)")


if __name__ == "__main__":
    main()
