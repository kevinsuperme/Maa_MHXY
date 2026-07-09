"""Project integrity checks for Maa_MHXY_MG.

The checker is intentionally stdlib-only so it can run in GitHub Actions and
inside released development environments without installing test frameworks.
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class Issue:
    code: str
    message: str
    path: str = ""

    def format(self) -> str:
        location = f"{self.path}: " if self.path else ""
        return f"[{self.code}] {location}{self.message}"


@dataclass
class ProjectData:
    interface: dict[str, Any]
    nodes: dict[str, dict[str, Any]]
    node_sources: dict[str, list[Path]]
    pipeline_files: list[Path]
    registered_recognitions: set[str]
    registered_actions: set[str]


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def strip_jump_prefix(node_name: str) -> str:
    return re.sub(r"^\[[^\]]+\]", "", node_name)


def iter_pipeline_files(root: Path) -> list[Path]:
    resource = root / "assets" / "resource"
    if not resource.exists():
        return []
    return sorted(resource.rglob("pipeline/*.json"))


def scan_registered_customs(root: Path) -> tuple[set[str], set[str]]:
    recognitions: set[str] = set()
    actions: set[str] = set()
    agent_dir = root / "agent"
    if not agent_dir.exists():
        return recognitions, actions
    for py_file in agent_dir.rglob("*.py"):
        text = py_file.read_text(encoding="utf-8-sig", errors="ignore")
        recognitions.update(re.findall(r"@AgentServer\.custom_recognition\([\"']([^\"']+)[\"']\)", text))
        actions.update(re.findall(r"@AgentServer\.custom_action\([\"']([^\"']+)[\"']\)", text))
    return recognitions, actions


def load_project(root: Path) -> tuple[ProjectData | None, list[Issue]]:
    issues: list[Issue] = []
    interface_path = root / "assets" / "interface.json"
    if not interface_path.exists():
        return None, [Issue("missing-interface", "assets/interface.json not found")]
    try:
        interface = read_json(interface_path)
    except Exception as exc:
        return None, [Issue("invalid-json", f"failed to parse interface: {exc}", str(interface_path))]

    nodes: dict[str, dict[str, Any]] = {}
    node_sources: dict[str, list[Path]] = {}
    pipeline_files = iter_pipeline_files(root)
    for pipeline_file in pipeline_files:
        try:
            data = read_json(pipeline_file)
        except Exception as exc:
            issues.append(Issue("invalid-json", f"failed to parse pipeline: {exc}", str(pipeline_file)))
            continue
        if not isinstance(data, dict):
            issues.append(Issue("invalid-pipeline", "pipeline root must be an object", str(pipeline_file)))
            continue
        for node_name, node_data in data.items():
            if isinstance(node_data, dict):
                nodes[node_name] = node_data
                node_sources.setdefault(node_name, []).append(pipeline_file)
            else:
                issues.append(Issue("invalid-node", f"node {node_name!r} must be an object", str(pipeline_file)))

    recos, actions = scan_registered_customs(root)
    return ProjectData(interface, nodes, node_sources, pipeline_files, recos, actions), issues


def iter_next_values(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, str):
                yield item


def collect_override_seeds(interface: dict[str, Any]) -> set[str]:
    seeds: set[str] = set()

    def walk(obj: Any) -> None:
        if isinstance(obj, dict):
            override = obj.get("pipeline_override")
            if isinstance(override, dict):
                for node_name, node_override in override.items():
                    seeds.add(node_name)
                    if isinstance(node_override, dict):
                        for target in iter_next_values(node_override.get("next")):
                            clean = strip_jump_prefix(target)
                            if clean:
                                seeds.add(clean)
            for child in obj.values():
                walk(child)
        elif isinstance(obj, list):
            for child in obj:
                walk(child)

    walk(interface.get("option", {}))
    walk(interface.get("preset", []))
    return seeds


def collect_reachable_nodes(interface: dict[str, Any], nodes: dict[str, dict[str, Any]]) -> set[str]:
    seeds = {task.get("entry") for task in interface.get("task", []) if isinstance(task, dict)}
    seeds.update(collect_override_seeds(interface))
    reachable: set[str] = set()
    stack = [seed for seed in seeds if isinstance(seed, str) and seed]
    while stack:
        node_name = strip_jump_prefix(stack.pop())
        if not node_name or node_name in reachable:
            continue
        reachable.add(node_name)
        node = nodes.get(node_name)
        if not isinstance(node, dict):
            continue
        for key in ("next", "on_error", "interrupt"):
            for target in iter_next_values(node.get(key)):
                clean = strip_jump_prefix(target)
                if clean and clean not in reachable:
                    stack.append(clean)
    return reachable


def option_names(interface: dict[str, Any]) -> set[str]:
    return set((interface.get("option") or {}).keys())


def image_candidates(root: Path, value: str) -> list[Path]:
    resource_roots = [root / "assets" / "resource" / name for name in ("base", "NeteaseServer", "9game", "mac")]
    p = Path(value)
    candidates: list[Path] = []
    if p.is_absolute():
        candidates.append(p)
    for resource_root in resource_roots:
        candidates.extend([resource_root / value, resource_root / "image" / value, resource_root / "template" / value])
        if not p.suffix:
            candidates.append(resource_root / "image" / f"{value}.png")
    return candidates


def check_project(root: Path) -> list[Issue]:
    project, issues = load_project(root)
    if project is None:
        return issues

    interface = project.interface
    nodes = project.nodes
    reachable = collect_reachable_nodes(interface, nodes)
    options = option_names(interface)
    task_names = {task.get("name") for task in interface.get("task", []) if isinstance(task, dict)}

    for task in interface.get("task", []):
        if not isinstance(task, dict):
            issues.append(Issue("invalid-task", "task item must be an object", "assets/interface.json"))
            continue
        name = task.get("name", "<unnamed>")
        entry = task.get("entry")
        if entry not in nodes:
            issues.append(Issue("missing-entry", f"task {name!r} entry {entry!r} is not a pipeline node", "assets/interface.json"))
        for opt in task.get("option", []) or []:
            if opt not in options:
                issues.append(Issue("missing-option", f"task {name!r} references option {opt!r}", "assets/interface.json"))

    def walk_options(parent: str, obj: Any) -> None:
        if isinstance(obj, dict):
            nested = obj.get("option")
            if isinstance(nested, list):
                for opt in nested:
                    if opt not in options:
                        issues.append(Issue("missing-nested-option", f"option {parent!r} references nested option {opt!r}", "assets/interface.json"))
            for child in obj.values():
                walk_options(parent, child)
        elif isinstance(obj, list):
            for child in obj:
                walk_options(parent, child)

    for opt_name, opt_data in (interface.get("option") or {}).items():
        walk_options(opt_name, opt_data)

    for preset in interface.get("preset", []) or []:
        if not isinstance(preset, dict):
            continue
        for task in preset.get("task", []) or []:
            if isinstance(task, dict) and task.get("name") not in task_names:
                issues.append(Issue("missing-preset-task", f"preset {preset.get('name')!r} references task {task.get('name')!r}", "assets/interface.json"))

    for node_name, node in nodes.items():
        for target in iter_next_values(node.get("next")):
            clean = strip_jump_prefix(target)
            if clean and clean not in nodes:
                issues.append(Issue("missing-next", f"node {node_name!r} next target {target!r} does not exist", str(project.node_sources.get(node_name, [''])[0])))
        for key in ("template", "image", "target", "mask"):
            value = node.get(key)
            values = value if isinstance(value, list) else [value]
            for item in values:
                if not isinstance(item, str) or item.startswith("#") or item.startswith("["):
                    continue
                if not any(candidate.exists() for candidate in image_candidates(root, item)):
                    issues.append(Issue("missing-image", f"node {node_name!r} references missing {key} {item!r}", str(project.node_sources.get(node_name, [''])[0])))

    for node_name in sorted(reachable):
        node = nodes.get(node_name)
        if not isinstance(node, dict):
            continue
        if node.get("recognition") == "Custom":
            custom_name = node.get("custom_recognition")
            if custom_name not in project.registered_recognitions:
                issues.append(Issue("missing-custom-recognition", f"reachable node {node_name!r} uses unimplemented recognition {custom_name!r}", str(project.node_sources.get(node_name, [''])[0])))
        if node.get("action") == "Custom":
            custom_name = node.get("custom_action")
            if custom_name not in project.registered_actions:
                issues.append(Issue("missing-custom-action", f"reachable node {node_name!r} uses unimplemented action {custom_name!r}", str(project.node_sources.get(node_name, [''])[0])))

    for task in interface.get("task", []) or []:
        if not isinstance(task, dict):
            continue
        description = task.get("description")
        if isinstance(description, str) and description.startswith("./docs/"):
            doc_path = root / description[2:]
            if not doc_path.exists():
                issues.append(Issue("missing-description-doc", f"task {task.get('name')!r} description file {description!r} is missing", "assets/interface.json"))

    return sorted(issues, key=lambda issue: (issue.code, issue.path, issue.message))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Maa_MHXY_MG project integrity")
    parser.add_argument("root", nargs="?", default=".", help="project root")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    issues = check_project(root)
    if issues:
        for issue in issues:
            print(issue.format())
        return 1
    print("Project integrity check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
