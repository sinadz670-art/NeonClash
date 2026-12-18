"""Check Android archive contents and bundled media against the checkout."""

from pathlib import Path
from hashlib import sha256
from io import BytesIO
import zipfile
import tarfile


def verify():
    path = Path("dist/neonclash-1.1.0-arm64-v8a-debug.apk")
    with zipfile.ZipFile(path) as apk:
        assert apk.testzip() is None
        assert {k.split("/")[1] for k in apk.namelist() if k.startswith("lib/")} == {"arm64-v8a"}
        for lib in ("libSDL2", "libpython3.14", "libmain"):
            blob = apk.read("lib/arm64-v8a/" + lib + ".so")
            assert blob[:4] == b"\x7fELF" and int.from_bytes(blob[18:20], "little") == 183
        with tarfile.open(fileobj=BytesIO(apk.read("lib/arm64-v8a/libpybundle.so"))) as bundle:
            assert any("/unicodedata." in name for name in bundle.getnames())
            with zipfile.ZipFile(
                BytesIO(bundle.extractfile("_python_bundle/stdlib.zip").read())
            ) as stdlib:
                assert any("configparser." in name for name in stdlib.namelist())
        with tarfile.open(fileobj=BytesIO(apk.read("assets/private.tar"))) as content:
            names = content.getnames()
            for src in (Path("main.py"), *Path("neon_clash").glob("*.py")):
                assert src.as_posix() + "c" in names
            assets = [p for p in Path("assets").rglob("*") if p.is_file()]
            for asset in assets:
                assert content.extractfile(asset.as_posix()).read() == asset.read_bytes(), asset
    digest = sha256(path.read_bytes()).hexdigest()
    assert f"{digest}  {path.name}" in Path("dist/android.sha256").read_text().splitlines()
    print(path, path.stat().st_size, digest, len(assets), "assets verified")


if __name__ == "__main__":
    verify()
