"""Build and export from only the public guidance files into a clean temporary HOME."""
from pathlib import Path
import os, subprocess, tempfile, shutil, json
ROOT=Path(__file__).resolve().parent
BIN=ROOT/"node_modules"/".bin"
with tempfile.TemporaryDirectory(prefix="knolo-ux-build-") as d:
    home=Path(d);managed=home/"managed"; managed.mkdir()
    cfg=home/"box.json";out=home/"export"
    env=dict(os.environ,HOME=d)
    def run(*cmd):
        subprocess.run([str(x) for x in cmd],env=env,check=True,timeout=60)
    run(BIN/"knolo-box","init","--config",cfg,"--skills",ROOT/"skills","--managed-skills",managed,"--agent","publisher")
    run(BIN/"knolo-box","build","--config",cfg)
    run(BIN/"knolo-box","export","--config",cfg,"--out",out,"--license","Apache-2.0")
    e=ROOT/"evidence";e.mkdir(exist_ok=True)
    shutil.copyfile(out/"skills.v5",e/"skills.v5")
    box=home/".knolo"/"box"
    for name in ["pins.json","policy.json"]:shutil.copyfile(box/name,e/name)
