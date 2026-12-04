#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Prepare the three pinned Nezha kernel projects from the Android top."""
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

DEVICE = Path("device/xiaomi/nezha")
DONOR = Path(__file__).resolve().parents[1]
KERNEL_PARENT = Path("kernel/xiaomi/nezha")
# Try the oldest migration first so all applicable changes reach older copies.
BASES = {"stock": "3c1100127df5bb014a8751bbee0c7b628f50e049",
         "shared": "14ccb4dfb450e13089cbf6d909a1394e25428ee6",
         "isolated": "c323dd150f615909d8a44c1d7387c7dc175ab9c1"}
BUILD_FILES = ("BoardConfig.mk", "device.mk", "evolution.dependencies",
               "configs/dtbo.cfg", "kernel/dtbimage.mk", "kernel/dtboimage.mk")
DOC_FILES = ("dependencies-lock.json", "README.md")
PORT_FILES = (*BUILD_FILES, "tools/sync-oss-kernel.py", *DOC_FILES)
MANIFEST = Path(".repo/local_manifests/zz-nezha-oss-kernel.xml")
REPO = shutil.which("repo") or str(Path(".repo/repo/repo").absolute())


def run(*args, cwd=None, data=None, check=True, quiet=False, env=None):
    return subprocess.run(args, cwd=cwd, env=env, input=data, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL if quiet else None, check=check)


def migration():
    if zipfile.is_zipfile(sys.argv[0]):
        with zipfile.ZipFile(sys.argv[0]) as archive:
            targets = json.loads(archive.read("migration/targets.json"))
            patches = {p: [archive.read(f"migration/{key}/{p}.patch") for key in BASES]
                       for p in PORT_FILES}
            return targets, patches, json.loads(archive.read("migration/evolution.dependencies"))
    if not (DONOR / ".git").exists():
        sys.exit("请用独立同步包，或从 nazha 设备仓的 Git checkout 运行本工具。")
    for base in BASES.values():
        if run("git", "cat-file", "-e", base + "^{commit}", cwd=DONOR, check=False, quiet=True).returncode:
            run("git", "fetch", "--depth=1", "origin", base, cwd=DONOR)
    targets, patches = {}, {}
    for path in PORT_FILES:
        content = run("git", "show", "HEAD:" + path, cwd=DONOR).stdout
        targets[path] = hashlib.sha256(content).hexdigest()
        patches[path] = [run("git", "diff", "--no-ext-diff", "--no-textconv", "--binary",
                             base, "HEAD", "--", path, cwd=DONOR).stdout for base in BASES.values()]
    return targets, patches, json.loads(run("git", "show", "HEAD:evolution.dependencies", cwd=DONOR).stdout)


def device_inputs():
    if (not zipfile.is_zipfile(sys.argv[0]) and DONOR == DEVICE.resolve()
            and all((DEVICE / path).is_file() for path in BUILD_FILES)
            and str(KERNEL_PARENT / "sm8850/android/nezha-native/BoardConfigKernel.mk")
            in (DEVICE / "BoardConfig.mk").read_text()
            and str(KERNEL_PARENT / "sm8850/android/nezha-native/device.mk")
            in (DEVICE / "device.mk").read_text()):
        return b"", json.loads((DEVICE / "evolution.dependencies").read_bytes())
    targets, patches, deps = migration()
    pending = []
    for path in PORT_FILES:
        actual = DEVICE / path
        if actual.is_file() and hashlib.sha256(actual.read_bytes()).hexdigest() == targets[path]:
            continue
        variants = patches[path]
        if actual.is_file() and (not any(variants) or any(
                apply_patch(diff, "--reverse", "--check", check=False, quiet=True).returncode == 0
                for diff in variants if diff)):
            continue
        patch = next((diff for diff in variants if diff and
                      apply_patch(diff, "--check", check=False, quiet=True).returncode == 0), None)
        if patch:
            pending.append(patch)
        elif (actual.is_file() and b"" in variants and all(
                b"\nnew file mode " in diff for diff in variants if diff)):
            # Existing local copy of a file only added by the oldest migration.
            continue
        elif path in DOC_FILES:
            print(f"保留本机说明文件状态：{actual}", flush=True)
        else:
            sys.exit(f"{actual} 与 407 和旧 OSS 接入版本均有冲突，请保留本地改动并核对该文件。")
    patch = b"".join(pending)
    if patch:
        apply_patch(patch, "--check")
    return patch, deps


def apply_patch(data, *options, check=True, quiet=False):
    return run("git", "apply", "--whitespace=nowarn", "--directory=" + str(DEVICE),
               *options, "-", data=data, check=check, quiet=quiet,
               env=dict(os.environ, GIT_CEILING_DIRECTORIES=str(Path.cwd().parent)))


def kernel_projects(deps):
    selected = []
    for name in ("sm8850", "sm8850-modules", "sm8850-devicetrees"):
        path = str(KERNEL_PARENT / name)
        matches = [d for d in deps if d.get("target_path") == path]
        if len(matches) != 1:
            raise ValueError(f"设备依赖清单应包含一条 {path} 记录。")
        project = matches[0]
        if (project.get("repository") != "yuwenhua653/android_kernel_xiaomi_" + name
                or project.get("branch") != "nazha"
                or not re.fullmatch(r"[0-9a-f]{40}", project.get("revision", ""))):
            raise ValueError(f"请核对 {path} 的仓库、nazha 分支及固定提交。")
        selected.append(project)
    return selected


def manifest_projects():
    root = ET.fromstring(run(REPO, "manifest", "-o", "-").stdout)
    default = root.find("default")
    defaults = default.attrib if default is not None else {}
    remotes = {r.get("name"): r for r in root.findall("remote")}
    projects = {}
    def visit(parent, base=""):
        for p in parent.findall("project"):
            path = base + p.get("path", p.get("name"))
            remote = remotes[p.get("remote", defaults.get("remote"))]
            rev = p.get("revision") or remote.get("revision") or defaults.get("revision", "")
            projects[path] = (p.get("name"), rev, remote.get("fetch", ""), p.get("upstream", ""))
            visit(p, path + "/")
    visit(root)
    return projects, remotes


def add_projects(entries, remotes):
    before = MANIFEST.read_bytes() if MANIFEST.exists() else None
    root = ET.fromstring(before) if before is not None else ET.Element("manifest")
    remote = "github"
    if remote not in remotes:
        remote = "nezha-oss-github"
        if remote not in remotes:
            ET.SubElement(root, "remote", name=remote, fetch="https://github.com/")
        elif remotes[remote].get("fetch", "").rstrip("/") != "https://github.com":
            sys.exit(f"已有名为 {remote} 的其他 remote，请检查 local manifest。")
    for tag, d, name in entries:
        attrs = dict(name=name, path=d["target_path"], revision=d["revision"],
                     upstream="refs/heads/" + d["branch"])
        if tag == "project":
            attrs["remote"] = remote
        own = next((p for p in root if p.tag in ("project", "extend-project")
                    and p.get("path") == attrs["path"] and p.get("name") == name), None)
        if own is None:
            ET.SubElement(root, tag, attrs)
        else:
            own.set("revision", attrs["revision"])
            own.set("upstream", attrs["upstream"])
    ET.indent(root)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=MANIFEST.parent, delete=False) as f:
        f.write(ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n")
    os.replace(f.name, MANIFEST)
    try:
        effective, _ = manifest_projects()
        for _, d, _ in entries:
            if effective[d["target_path"]][1] != d["revision"]:
                raise ValueError("合并后的 revision 与设备清单不符：" + d["target_path"])
    except (Exception, KeyboardInterrupt):
        if before is None:
            MANIFEST.unlink()
        else:
            MANIFEST.write_bytes(before)
        raise


def checkout_action(path, d, managed):
    pin, branch, name = d["revision"], d["branch"], d["repository"]
    if path.is_dir() and any(path.iterdir()):
        top = run("git", "rev-parse", "--show-toplevel", cwd=path, check=False, quiet=True)
        if top.returncode or Path(os.fsdecode(top.stdout).strip()).resolve() != path.resolve():
            sys.exit(f"路径冲突：{path} 包含现有文件且不是独立 Git 工作树。")
        commit = run("git", "rev-parse", "--verify", "HEAD", cwd=path, check=False, quiet=True)
        if commit.returncode and managed and {p.name for p in path.iterdir()} == {".git"}:
            return "sync"
        if commit.returncode:
            sys.exit(f"路径冲突：{path} 有未提交的初始工作树。")
        head = commit.stdout.decode().strip()
        if head == pin:
            print(f"复用 {path} @ {head[:12]}", flush=True)
            return "ready"
        active = run("git", "symbolic-ref", "-q", "--short", "HEAD", cwd=path, check=False).stdout.decode().strip()
        dirty = run("git", "status", "--porcelain", cwd=path).stdout
        if dirty or active not in ("", branch):
            sys.exit(f"路径冲突：{path} 当前为 {active or 'detached'} @ {head[:12]}，目标为 {pin[:12]}。保留原工作树。")
        if run("git", "cat-file", "-e", pin + "^{commit}", cwd=path, check=False, quiet=True).returncode:
            run("git", "fetch", "--no-tags", "https://github.com/" + name + ".git", pin, cwd=path)
        if run("git", "merge-base", "--is-ancestor", head, pin, cwd=path, check=False).returncode:
            sys.exit(f"路径冲突：{path} 的 {head[:12]} 无法快进到 {pin[:12]}。保留原工作树。")
        if not managed:
            return "fast-forward"
    elif path.is_symlink() or (path.exists() and not path.is_dir()):
        sys.exit(f"路径冲突：{path} 不能作为内核目录。")
    return "sync"


def main():
    patch, deps = device_inputs()
    deps = kernel_projects(deps)
    projects, remotes = manifest_projects()
    print(f"17U 内核目录：{KERNEL_PARENT}/", flush=True)
    entries, sync, plain = [], [], []
    for d in deps:
        path = Path(d["target_path"])
        shared = KERNEL_PARENT.parent / path.name
        if path.resolve() == shared.resolve():
            sys.exit(f"{path} 和公共路径 {shared} 指向同一目录。请核对 17U 独立目录的符号链接。")
        pin, name, branch = d["revision"], d["repository"], d["branch"]
        project = projects.get(str(path))
        if project:
            registered, rev, fetch, upstream = project
            same_repo = (registered == name or (registered == name.split("/")[-1]
                         and fetch.rstrip("/").endswith("/" + name.split("/")[0])))
            refs = (branch, "refs/heads/" + branch)
            same_line = rev in (pin, *refs) or (len(rev) == 40 and upstream in refs)
            if not same_repo or not same_line:
                sys.exit(f"路径冲突：{path} 已登记为 {registered} @ {rev}。请在 nezha 工作区运行，或先调整这条 manifest 映射。")
            if rev != pin:
                entries.append(("extend-project", d, registered))
        action = checkout_action(path, d, project is not None)
        if action == "ready":
            continue
        if action == "fast-forward":
            plain.append((path, pin))
            continue
        if not project:
            entries.append(("project", d, name))
        sync.append(str(path))
    if entries:
        add_projects(entries, remotes)
    if sync:
        run_sync = [REPO, "sync", "--fail-fast", "-c", "-j3", *sync]
        print(" ".join(run_sync), flush=True)
        subprocess.run(run_sync, check=True)
    for path, pin in plain:
        subprocess.run(["git", "merge", "--ff-only", pin], cwd=path, check=True)
    for d in deps:
        actual = run("git", "rev-parse", "HEAD", cwd=d["target_path"]).stdout.decode().strip()
        if actual != d["revision"]:
            sys.exit(f'{d["target_path"]} 实际为 {actual}，目标为 {d["revision"]}。')
    if patch:
        apply_patch(patch)
        print("407 设备树已接入 17U 独立内核目录。")
    print("nezha OSS 就绪：三个仓库的 HEAD 均与设备清单一致。")


if __name__ == "__main__":
    try:
        if not (Path(".repo").is_dir() and (DEVICE / "lineage_nezha.mk").is_file()):
            sys.exit(f"当前目录 {Path.cwd()} 中找不到 .repo 或 {DEVICE}/lineage_nezha.mk，请进入编过 407 的 ROM 根目录。")
        with Path(".repo/nezha-oss-sync.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
