"""End-to-end check of the built Mac app against a fake Discord (used by CI).

    python3 smoke_mac.py dist/PrismRPC.app
"""
import json
import os
import shlex
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

app = Path(sys.argv[1]).resolve()
root = Path(tempfile.mkdtemp(dir="/tmp"))  # short: socket paths have a length limit
home, tmp, bin_dir = root / "h", root / "t", root / "b"
prism = home / "Library" / "Application Support" / "PrismLauncher"
inst = prism / "instances" / "Smoke Pack"
for d in (tmp, bin_dir, inst / "minecraft" / "logs"):
    d.mkdir(parents=True)
(prism / "prismlauncher.cfg").write_text("[General]\n")
(inst / "instance.cfg").write_text("name=Smoke Pack\n")
(inst / "mmc-pack.json").write_text(
    json.dumps({"components": [{"uid": "net.minecraft", "version": "1.21.1"}]}))
# Stand-in for the popup, which would otherwise wait for a click.
(bin_dir / "osascript").write_text("#!/bin/sh\nexit 0\n")
(bin_dir / "osascript").chmod(0o755)
env = dict(os.environ, HOME=str(home), TMPDIR=str(tmp),
           PATH=f"{bin_dir}:{os.environ['PATH']}")
env.pop("XDG_RUNTIME_DIR", None)

received = []


def client(conn):
    with conn, conn.makefile("rb") as f:
        while True:
            header = f.read(8)
            if len(header) < 8:
                return
            op, size = struct.unpack("<II", header)
            msg = json.loads(f.read(size))
            if op == 1:
                received.append(msg)
            reply = json.dumps({"cmd": msg.get("cmd", "DISPATCH"), "data": {},
                                "evt": "READY" if op == 0 else None,
                                "nonce": msg.get("nonce")}).encode()
            conn.sendall(struct.pack("<II", 1, len(reply)) + reply)


server = socket.socket(socket.AF_UNIX)
server.bind(str(tmp / "discord-ipc-0"))
server.listen()


def serve():
    while True:
        threading.Thread(target=client, args=(server.accept()[0],), daemon=True).start()


threading.Thread(target=serve, daemon=True).start()


def wait_for(what, cond):
    for _ in range(60):
        if cond():
            return print("ok:", what)
        time.sleep(1)
    raise SystemExit(f"FAILED: {what}\n{received}")


try:
    subprocess.run([str(app / "Contents/MacOS/PrismRPC"), "--install"],
                   env=env, check=True, timeout=120)
    cfg = (prism / "prismlauncher.cfg").read_text()
    commands = dict(line.split("=", 1) for line in cfg.splitlines() if "=" in line)
    # Undo Qt's quoting, then split the command the way a launcher would.
    pre, post = (shlex.split(commands[k][1:-1].replace('\\"', '"'))
                 for k in ("PreLaunchCommand", "PostExitCommand"))
    installed = home / "Library/Application Support/PrismRPC/app/PrismRPC.app"
    assert Path(pre[0]).is_file() and installed.is_dir(), cfg
    subprocess.run(["codesign", "--verify", "--deep", "--strict", str(installed)], check=True)
    print("ok: install")

    # The settings window must open and stay open.
    window = subprocess.Popen([pre[0], "--settings"], env=env)
    time.sleep(10)
    assert window.poll() is None, "settings window exited"
    window.kill()
    print("ok: settings window")

    game_env = dict(env, INST_NAME="Smoke Pack", INST_DIR=str(inst))
    subprocess.run(pre, env=game_env, check=True, timeout=30)  # must return at once
    activities = lambda: [m["args"].get("activity") for m in received if m.get("cmd") == "SET_ACTIVITY"]
    wait_for("status sent", lambda: any(a and a.get("details") == "Main Menu" for a in activities()))
    pid = int((inst / "prism_rpc.pid").read_text())
    os.kill(pid, 0)  # still running, so the menu bar icon didn't crash it
    subprocess.run(post, env=game_env, check=True, timeout=30)
    wait_for("status cleared", lambda: activities()[-1] is None)
finally:
    subprocess.run(["pkill", "-f", str(root)])
