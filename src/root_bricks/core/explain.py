"""Pure read-only dependency graph and wiring explainer for root_bricks v3.

Powers ``root-bricks explain`` (and ``graph`` alias) with three outputs:
- ASCII (strictly 7-bit safe for Windows ``cp1252`` consoles);
- Mermaid ``flowchart TD`` (hyphens sanitized in node IDs);
- JSON dict (ready for AI coding agents, MCP servers, and future GUIs).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from .expressions import evaluate
from .plan import build_plan
from .variables import INTERNAL_CONTEXT_KEYS

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ..registry.registry import Registry
    from .model import Brick, ProjectSpec

__all__ = [
    "ExplainReport",
    "build_registry_graph",
    "explain_selection",
    "render_ascii",
    "render_mermaid",
]

_ENV_KEY_RE = re.compile(r"^([A-Z][A-Z0-9_]*)=", re.MULTILINE)
_COMPOSE_SVC_RE = re.compile(r"^  ([a-z][a-z0-9_-]*):$", re.MULTILINE)


@dataclass(frozen=True)
class ExplainReport:
    """Structured graph + wiring explanation."""

    mode: str  # "registry" | "selection"
    project_name: str | None
    preset: str | None
    nodes: tuple[dict[str, Any], ...]
    edges: tuple[dict[str, str], ...]
    exclusive_groups: dict[str, tuple[str, ...]]
    wiring: dict[str, Any]
    variables: tuple[dict[str, Any], ...]
    conditionals: tuple[dict[str, Any], ...]
    notes: tuple[str, ...] = ()

    def to_mermaid(self) -> str:
        return render_mermaid(self)

    def to_ascii(self) -> str:
        return render_ascii(self)

    def to_dict(self) -> dict[str, Any]:
        return {
            "command": "explain",
            "mode": self.mode,
            "project_name": self.project_name,
            "preset": self.preset,
            "nodes": list(self.nodes),
            "edges": list(self.edges),
            "exclusive_groups": {k: list(v) for k, v in self.exclusive_groups.items()},
            "wiring": self.wiring,
            "variables": list(self.variables),
            "conditionals": list(self.conditionals),
            "mermaid": self.to_mermaid(),
            "notes": list(self.notes),
        }


def _mermaid_id(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]", "_", name)


def _node_dict(brick: Brick, origin: str) -> dict[str, Any]:
    return {
        "name": brick.name,
        "version": brick.version,
        "category": brick.category,
        "origin": origin,
        "provides": list(brick.provides),
        "exclusive": list(brick.exclusive),
        "source": brick.source,
    }


def _collect_edges(bricks: Sequence[Brick]) -> tuple[dict[str, str], ...]:
    names = {b.name for b in bricks}
    edges: list[dict[str, str]] = []
    seen: set[tuple[str, str, str]] = set()
    for brick in bricks:
        for req in brick.requires:
            if req in names:
                key = (brick.name, req, "requires")
                if key not in seen:
                    seen.add(key)
                    edges.append({"from": brick.name, "to": req, "kind": "requires"})
        for conflict in brick.conflicts:
            if conflict in names:
                pair = tuple(sorted((brick.name, conflict)))
                key = (pair[0], pair[1], "conflicts")
                if key not in seen:
                    seen.add(key)
                    edges.append(
                        {"from": pair[0], "to": pair[1], "kind": "conflicts"}
                    )
    return tuple(edges)


def _exclusive_groups(bricks: Sequence[Brick]) -> dict[str, tuple[str, ...]]:
    groups: dict[str, list[str]] = {}
    for brick in bricks:
        for cap in brick.exclusive:
            groups.setdefault(cap, []).append(brick.name)
    return {k: tuple(sorted(v)) for k, v in sorted(groups.items())}


def _extract_env_vars(actions: Sequence[Any]) -> list[str]:
    for action in actions:
        if action.path == ".env.example":
            text = action.content.decode("utf-8", errors="replace")
            return sorted(set(_ENV_KEY_RE.findall(text)))
    return []


def _extract_compose_services(actions: Sequence[Any]) -> list[str]:
    for action in actions:
        if action.path == "docker-compose.yml":
            text = action.content.decode("utf-8", errors="replace")
            in_services = False
            services: list[str] = []
            for line in text.splitlines():
                if line == "services:":
                    in_services = True
                    continue
                if in_services and line and not line.startswith(" "):
                    break
                if in_services:
                    match = _COMPOSE_SVC_RE.match(line)
                    if match:
                        services.append(match.group(1))
            return services
    return []


def build_registry_graph(registry: Registry) -> ExplainReport:
    """Explain the full brick dependency/conflict/exclusive graph."""
    bricks = registry.all()
    nodes = tuple(_node_dict(b, "registry") for b in bricks)
    return ExplainReport(
        mode="registry",
        project_name=None,
        preset=None,
        nodes=nodes,
        edges=_collect_edges(bricks),
        exclusive_groups=_exclusive_groups(bricks),
        wiring={"ports": {}, "urls": {}, "env_vars": [], "services": []},
        variables=(),
        conditionals=(),
        notes=(),
    )


def explain_selection(spec: ProjectSpec, registry: Registry) -> ExplainReport:
    """Explain resolved bricks, variables, wiring, and conditionals for ``spec``."""
    plan = build_plan(spec, registry)
    preset_bricks: set[str] = set()
    if spec.preset is not None:
        preset_bricks.update(registry.get_preset(spec.preset).bricks)
    explicit_bricks = set(spec.bricks)

    nodes: list[dict[str, Any]] = []
    for brick in plan.resolution.bricks:
        if brick.name in explicit_bricks:
            origin = "explicit"
        elif brick.name in preset_bricks:
            origin = "preset"
        else:
            origin = "dependency"
        nodes.append(_node_dict(brick, origin))

    context = plan.context
    ports: dict[str, Any] = {}
    urls: dict[str, Any] = {}
    variables: list[dict[str, Any]] = []
    secret_names = plan.secret_variables
    for key in sorted(context):
        if key in INTERNAL_CONTEXT_KEYS:
            continue
        value = context[key]
        is_secret = key in secret_names
        display = "***" if is_secret else value
        variables.append({"name": key, "value": display, "secret": is_secret})
        if key.endswith("_port") and not is_secret:
            ports[key] = value
        if (key.endswith("_url") or key == "cors_origins") and not is_secret:
            urls[key] = value

    conditionals: list[dict[str, Any]] = []
    for brick in plan.resolution.bricks:
        for cond in brick.conditionals:
            try:
                included = bool(evaluate(cond.when, dict(context)))
            except Exception:
                included = False
            conditionals.append(
                {
                    "brick": brick.name,
                    "path": cond.path,
                    "when": cond.when,
                    "included": included,
                }
            )

    wiring: dict[str, Any] = {
        "ports": ports,
        "urls": urls,
        "env_vars": _extract_env_vars(plan.actions),
        "services": _extract_compose_services(plan.actions),
    }

    return ExplainReport(
        mode="selection",
        project_name=spec.name,
        preset=spec.preset,
        nodes=tuple(nodes),
        edges=_collect_edges(plan.resolution.bricks),
        exclusive_groups=_exclusive_groups(plan.resolution.bricks),
        wiring=wiring,
        variables=tuple(variables),
        conditionals=tuple(conditionals),
        notes=plan.notes,
    )


def render_mermaid(report: ExplainReport) -> str:
    """Render a clean Mermaid ``flowchart TD`` diagram."""
    lines = ["flowchart TD"]
    for node in report.nodes:
        nid = _mermaid_id(node["name"])
        label = f"{node['name']} ({node['category']})".replace('"', "&quot;")
        lines.append(f'  {nid}["{label}"]')
    for edge in report.edges:
        src = _mermaid_id(edge["from"])
        dst = _mermaid_id(edge["to"])
        if edge["kind"] == "requires":
            lines.append(f"  {src} --> {dst}")
        else:
            lines.append(f"  {src} -. conflict .- {dst}")
    return "\n".join(lines) + "\n"


def render_ascii(report: ExplainReport) -> str:
    """Render an ASCII-only human-readable explanation (safe on cp1252)."""
    lines: list[str] = []
    if report.mode == "registry":
        lines.append(f"Registry brick graph ({len(report.nodes)} bricks)")
    else:
        header = f"Project: {report.project_name}"
        if report.preset:
            header += f" (preset: {report.preset})"
        lines.append(header)
    lines.append("")
    lines.append("Bricks:")
    for node in report.nodes:
        lines.append(
            f"  - {node['name']} [{node['category']}] v{node['version']} "
            f"({node['origin']})"
        )
    if report.edges:
        lines.append("")
        lines.append("Edges:")
        for edge in report.edges:
            arrow = "-->" if edge["kind"] == "requires" else "x-x"
            lines.append(f"  {edge['from']} {arrow} {edge['to']} ({edge['kind']})")
    if report.exclusive_groups:
        lines.append("")
        lines.append("Exclusive groups:")
        for cap, members in report.exclusive_groups.items():
            lines.append(f"  {cap}: {', '.join(members)}")
    if report.mode == "selection":
        ports = report.wiring.get("ports", {})
        urls = report.wiring.get("urls", {})
        env_vars = report.wiring.get("env_vars", [])
        services = report.wiring.get("services", [])
        if ports or urls or env_vars or services:
            lines.append("")
            lines.append("Wiring:")
            if ports:
                lines.append(
                    "  ports: " + ", ".join(f"{k}={v}" for k, v in ports.items())
                )
            if urls:
                lines.append(
                    "  urls:  " + ", ".join(f"{k}={v}" for k, v in urls.items())
                )
            if services:
                lines.append("  services: " + ", ".join(services))
            if env_vars:
                lines.append("  env_vars: " + ", ".join(env_vars))
        if report.conditionals:
            lines.append("")
            lines.append("Conditionals:")
            for cond in report.conditionals:
                mark = "include" if cond["included"] else "exclude"
                lines.append(
                    f"  [{mark}] {cond['brick']}:{cond['path']}  when: {cond['when']}"
                )
    if report.notes:
        lines.append("")
        lines.append("Notes:")
        for note in report.notes:
            lines.append(f"  - {note}")
    return "\n".join(lines) + "\n"
