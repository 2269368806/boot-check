#!/usr/bin/env python3
"""项目起不来时，先看缺什么。只报告，不安装，不改文件。"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def have(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def listening(port: str) -> str:
    script = (
        "Get-NetTCPConnection -State Listen -LocalPort "
        + port
        + " -ErrorAction SilentlyContinue | "
        "Select-Object -First 1 -ExpandProperty OwningProcess"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    pid = result.stdout.strip().splitlines()
    if not pid or not pid[0].isdigit():
        return ""
    name = subprocess.run(
        ["powershell", "-NoProfile", "-Command", f"(Get-Process -Id {pid[0]} -ErrorAction SilentlyContinue).ProcessName"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return f"{name.stdout.strip() or '未知进程'} pid {pid[0]}"


def env_keys(example: Path) -> list[str]:
    keys = []
    for raw in example.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key = line.split("=", 1)[0].strip()
        if key:
            keys.append(key)
    return keys


def filled_keys(path: Path) -> set[str]:
    found = set()
    if not path.is_file():
        return found
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if value.strip():
            found.add(key.strip())
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="项目启动前看缺什么。不安装，不改文件。")
    parser.add_argument("folder", type=Path, nargs="?", default=Path("."))
    parser.add_argument("--port", action="append", default=[], help="要确认没被占用的端口，可重复")
    args = parser.parse_args(argv)
    folder = args.folder.expanduser().resolve()
    if not folder.is_dir():
        print(f"目录不存在：{folder}", file=sys.stderr)
        return 2

    problems = []
    notes = []
    markers = {
        "package.json": "node",
        "requirements.txt": "python",
        "pyproject.toml": "python",
        "go.mod": "go",
        "Cargo.toml": "cargo",
        "composer.json": "php",
    }
    for filename, cmd in markers.items():
        if (folder / filename).is_file() and not have(cmd):
            problems.append(f"有 {filename}，但这台机器上没有 `{cmd}`")
        elif (folder / filename).is_file():
            notes.append(f"{filename} 需要的 `{cmd}` 找得到")

    example = next((folder / name for name in (".env.example", ".env.sample") if (folder / name).is_file()), None)
    env_file = folder / ".env"
    if example:
        missing = [key for key in env_keys(example) if key not in filled_keys(env_file)]
        if not env_file.is_file():
            problems.append("有示例环境文件，没有 .env")
        elif missing:
            problems.append("`.env` 里这几项是空的或不存在：" + "、".join(missing))
        else:
            notes.append(".env 把示例里的键都填了")

    for port in args.port:
        if not port.isdigit():
            problems.append(f"端口不是数字：{port}")
            continue
        owner = listening(port)
        if owner:
            problems.append(f"端口 {port} 已经被 {owner} 占着")
        else:
            notes.append(f"端口 {port} 没有人在听")

    sys.stdout.reconfigure(encoding="utf-8")
    print(f"看的是 {folder}")
    print()
    if notes:
        print("在的：")
        for note in notes:
            print(f"- {note}")
        print()
    if problems:
        print("缺的：")
        for problem in problems:
            print(f"- {problem}")
        print()
        print("只报告。没有安装软件，没有改文件。")
        return 1
    print("这几项没看到缺口。")
    print("这不代表项目一定能启动。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
