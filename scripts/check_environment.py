#!/usr/bin/env python3
"""Check whether the local environment can use the paper-figure-pptx skill."""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


REQUIRED_NODE_PACKAGES = ["pptxgenjs", "sharp", "pdfkit"]
SEMANTIC_ICON_PACKAGES = [
    "lucide-static",
    "@iconify-json/material-symbols",
    "@iconify-json/lucide",
    "@iconify-json/heroicons",
]


@dataclass
class Check:
    name: str
    status: str
    detail: str
    required: bool


def resolve_command(command: list[str]) -> list[str]:
    if not command:
        return command
    executable = command[0]
    if Path(executable).is_file():
        return command
    resolved = shutil.which(executable)
    return [resolved, *command[1:]] if resolved else command


def run_command(command: list[str], timeout: int = 20) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            resolve_command(command),
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError:
        return False, "command not found"
    except subprocess.TimeoutExpired:
        return False, "command timed out"
    except OSError as exc:
        return False, str(exc)

    output = "\n".join(
        part.strip()
        for part in [result.stdout, result.stderr]
        if part and part.strip()
    )
    if result.returncode == 0:
        return True, output.splitlines()[0] if output else "ok"
    return False, output.splitlines()[0] if output else f"exit code {result.returncode}"


def load_config(root: Path) -> dict:
    for name in ["config.local.json", "config.example.json"]:
        path = root / name
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {}
    return {}


def existing_file(path: str | None) -> str | None:
    if not path:
        return None
    expanded = os.path.expandvars(os.path.expanduser(path))
    return expanded if Path(expanded).is_file() else None


def find_executable(candidates: list[str], path_names: list[str]) -> str | None:
    for candidate in candidates:
        resolved = existing_file(candidate)
        if resolved:
            return resolved

    for name in path_names:
        resolved = shutil.which(name)
        if resolved:
            return resolved
    return None


def common_soffice_candidates(config: dict) -> list[str]:
    config_path = (
        config.get("renderers", {})
        .get("libreoffice", {})
        .get("soffice_path")
    )
    return [
        os.environ.get("SOFFICE_PATH", ""),
        config_path or "",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        "/usr/bin/soffice",
        "/usr/local/bin/soffice",
        "/usr/bin/libreoffice",
        "/usr/local/bin/libreoffice",
        "/snap/bin/libreoffice",
    ]


def common_pdftoppm_candidates(config: dict) -> list[str]:
    config_path = (
        config.get("renderers", {})
        .get("poppler", {})
        .get("pdftoppm_path")
    )
    return [
        os.environ.get("PDFTOPPM_PATH", ""),
        config_path or "",
        "pdftoppm",
    ]


def check_command(name: str, command: list[str], required: bool) -> Check:
    ok, detail = run_command(command)
    return Check(name, "PASS" if ok else "FAIL", detail, required)


def check_node_package(package_name: str, required: bool) -> Check:
    script = (
        "try {"
        f"const resolved=require.resolve('{package_name}');"
        "console.log(resolved);"
        "} catch (err) {"
        "console.error(err.message);"
        "process.exit(1);"
        "}"
    )
    ok, detail = run_command(["node", "-e", script])
    return Check(f"node package: {package_name}", "PASS" if ok else "FAIL", detail, required)


def check_soffice(config: dict) -> Check:
    path = find_executable(common_soffice_candidates(config), ["soffice", "libreoffice"])
    if not path:
        return Check("LibreOffice soffice", "FAIL", "not found", True)

    version_path = path
    path_obj = Path(path)
    if path_obj.name.lower() == "soffice.exe":
        soffice_com = path_obj.with_name("soffice.com")
        if soffice_com.is_file():
            version_path = str(soffice_com)

    ok, detail = run_command([version_path, "--version"], timeout=45)
    status = "PASS" if ok else "FAIL"
    if version_path != path:
        return Check("LibreOffice soffice", status, f"{path} | version via {version_path} | {detail}", True)
    return Check("LibreOffice soffice", status, f"{path} | {detail}", True)


def check_pdftoppm(config: dict) -> Check:
    path = find_executable(common_pdftoppm_candidates(config), ["pdftoppm"])
    if not path:
        return Check("Poppler pdftoppm", "WARN", "not found; PNG comparison may need another renderer", False)
    ok, detail = run_command([path, "-h"])
    if ok:
        return Check("Poppler pdftoppm", "PASS", f"{path} | {detail}", False)
    # pdftoppm often writes help to stderr and can return a nonzero code, but
    # a started process still proves the binary exists.
    if detail and detail != "command not found":
        return Check("Poppler pdftoppm", "PASS", f"{path} | executable", False)
    return Check("Poppler pdftoppm", "WARN", f"{path} | {detail}", False)


def print_report(checks: list[Check], strict: bool, as_json: bool) -> None:
    if as_json:
        print(json.dumps([check.__dict__ for check in checks], ensure_ascii=False, indent=2))
        return

    print("Paper Figure PPTX Skill Environment Check")
    print(f"Platform: {platform.platform()}")
    print("")
    for check in checks:
        label = "required" if check.required else "optional"
        print(f"[{check.status}] {check.name} ({label})")
        print(f"       {check.detail}")
    print("")

    failures = [check for check in checks if check.required and check.status == "FAIL"]
    warnings = [check for check in checks if check.status == "WARN"]
    if failures:
        print("Result: NOT READY")
        print("Fix the failed required checks before expecting full PPTX generation and validation.")
    elif strict and warnings:
        print("Result: READY WITH STRICT WARNINGS")
        print("Strict mode treats warnings as actionable before full validation.")
    else:
        print("Result: READY")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="Repository or skill root")
    parser.add_argument("--semantic-icons", action="store_true", help="Also check optional semantic icon packages")
    parser.add_argument("--skip-system-tools", action="store_true", help="Skip LibreOffice and pdftoppm checks")
    parser.add_argument("--strict", action="store_true", help="Exit nonzero when optional warnings are present")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    config = load_config(root)

    checks: list[Check] = [
        check_command("Node.js", ["node", "--version"], True),
        check_command("npm", ["npm", "--version"], True),
    ]

    checks.extend(check_node_package(package_name, True) for package_name in REQUIRED_NODE_PACKAGES)

    if args.semantic_icons:
        checks.extend(check_node_package(package_name, False) for package_name in SEMANTIC_ICON_PACKAGES)

    if not args.skip_system_tools:
        checks.append(check_soffice(config))
        checks.append(check_pdftoppm(config))

    print_report(checks, args.strict, args.json)

    required_failures = [check for check in checks if check.required and check.status == "FAIL"]
    warnings = [check for check in checks if check.status == "WARN"]
    if required_failures or (args.strict and warnings):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
