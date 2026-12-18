#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The architecture model held to the tree: a model that goes stale fails, in either direction.

    tools/check_model.py [--opensysml BIN]      # or PROCESSTAP_OPENSYSML; tools/fetch_opensysml.sh
    tools/check_model.py --write-requirements

The model is textual SysML v2 (`example/model/*.sysml`). A pinned validator, OpenSysML, parses
it and exports it in the SysML v2 API's JSON form; the checks read that export, not the text, so
they hold what a conforming tool understands the model to say.

1. The model is valid: the validator, in its strict mode, reports nothing.
2. Ownership. Every file git tracks under the owned roots belongs to exactly one part
   (`@Owns { paths = ...; }`). A path a part names exists, unless the part is `@Planned`; a
   planned part with a file that exists is no longer planned, and says so by failing.
3. Dependencies. A quoted `#include` from one part's file to another's needs a `dependency from`
   the first to the second. A dependency no include uses fails too, once both parts are written.
4. Requirements. Every requirement in the documents (each `.sdoc` of the folder, since a
   second file must not be a way round the model) is satisfied by a part, and the model's
   package of requirements is what `--write-requirements` writes from the document.
5. Reach. Every part that owns a file is used in the composition under the top part.

The model owns structure only: which part owns which file, which may use which, what passes
between them and which requirements each answers. It states no number a requirement states.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parent.parent
# Yours to change: where the model and the requirements are, the folders whose files need an owner,
# the folders an include is resolved against, the model's top part, and the name and banner of
# the package --write-requirements writes.
MODEL = "example/model"
DOCUMENTS = "example/requirements"
DOCUMENT = DOCUMENTS + "/*.sdoc"
GENERATED = "example/model/requirements.sysml"
OWNED_ROOTS = ("example/include/", "example/src/")
INCLUDE_ROOTS = ("example/include",)
TOP = "LevelMonitor"
PACKAGE = "MonitorRequirements"
BANNER = "Copyright 2026 Timothy Place"



def requirements_of(document: str) -> list[tuple[str, str]]:
    """(UID, title) of each requirement in a StrictDoc document's text."""
    return re.findall(r"^UID: (\S+)\nTITLE: (.+)$", document, flags=re.MULTILINE)


def required_of(root: pathlib.Path) -> list[tuple[str, str]]:
    """The requirements of every document of the folder, in the files' order."""
    return requirements_of("\n".join(
        path.read_text(encoding="utf-8") for path in sorted((root / DOCUMENTS).rglob("*.sdoc"))))


def requirements_sysml(requirements: list[tuple[str, str]]) -> str:
    lines = [f"// {BANNER}",
             f"// Written by tools/check_model.py --write-requirements from {DOCUMENT}.", "",
             f"package {PACKAGE} {{",
             "    doc /* The requirements, each by its UID and its title; the text is"
             " the document's. */", ""]
    lines += [f"    requirement <'{uid}'> '{title}';" for uid, title in requirements]
    return "\n".join(lines + ["}", ""])


def ident(x):
    return x.get("@id") if isinstance(x, dict) else x


class Facts:
    """What the checks need, read from the API's JSON export through its own properties."""

    def __init__(self, elements: list[dict]):
        self.by_id = {e["@id"]: e for e in elements if isinstance(e, dict) and e.get("@id")}
        of = lambda kind: [e for e in self.by_id.values() if e.get("@type") == kind]  # noqa: E731
        self.parts = {e["@id"]: e.get("declaredName") for e in of("PartDefinition")}
        self.owns: dict[str, list[str]] = {name: [] for name in self.parts.values()}
        self.planned: set[str] = set()
        for usage in of("MetadataUsage"):
            kind = self.name_of(self.typing(usage))
            for target in usage.get("annotatedElement") or []:
                part = self.parts.get(ident(target))
                if part is None:
                    continue
                if kind == "Planned":
                    self.planned.add(part)
                if kind == "Owns":
                    self.owns[part] += [str(v) for v in self.values_under(usage["@id"])]
        self.dependencies = sorted({(self.parts.get(ident(c)), self.parts.get(ident(s)))
                                    for d in of("Dependency")
                                    for c in d.get("client") or [] for s in d.get("supplier") or []})
        # A part usage's type; the usages owned, at any depth, by a part definition.
        self.usage_type = {e["@id"]: self.parts.get(self.typing(e)) for e in of("PartUsage")}
        self.used = {t for t in self.usage_type.values() if t}
        self.satisfied: dict[str, set[str]] = {}
        for s in of("SatisfyRequirementUsage"):
            requirement = self.by_id.get(ident(s.get("satisfiedRequirement") or s.get("references")), {})
            subject = ident(s.get("satisfyingFeature") or s.get("subject"))
            self.satisfied.setdefault(requirement.get("declaredShortName") or "?", set()).add(
                self.usage_type.get(subject) or "?")

    def typing(self, e: dict) -> str | None:
        for r in e.get("ownedRelationship") or []:
            rel = self.by_id.get(ident(r), {})
            if rel.get("@type") == "FeatureTyping":
                return ident(rel.get("type"))
        return None

    def name_of(self, i: str | None) -> str | None:
        return self.by_id.get(i or "", {}).get("declaredName")

    def values_under(self, i: str) -> list:
        """Every literal's value owned, at any depth, by the element: a metadata's attributes."""
        found, e = [], self.by_id.get(i, {})
        if e.get("@type", "").startswith("Literal") and "value" in e:
            found.append(e["value"])
        for r in e.get("ownedRelationship") or []:
            for c in self.by_id.get(ident(r), {}).get("ownedRelatedElement") or []:
                found += self.values_under(ident(c))
        return found


def includes(text: str) -> list[str]:
    return re.findall(r'^\s*#\s*include\s*"([^"]+)"', text, flags=re.MULTILINE)


def check(facts: Facts, tracked: set[str], required: list[str], include_edges: set[tuple[str, str]],
          top: str = TOP) -> list[str]:
    """The failures of checks 2 to 5. `include_edges` are (file, file) pairs, each a tracked path."""
    failures = []
    owner: dict[str, str] = {}
    for part, paths in sorted(facts.owns.items()):
        existing = [p for p in paths if p in tracked]
        for path in paths:
            if path in owner:
                failures.append(f"{path}: owned by {owner[path]} and by {part}")
            owner[path] = part
            if path not in tracked and part not in facts.planned:
                failures.append(f"{part}: owns {path}, which is not a tracked file, and is not @Planned")
        if part in facts.planned and existing:
            failures.append(f"{part}: is @Planned, and {existing[0]} is written")
        if part in facts.planned and not paths:
            failures.append(f"{part}: is @Planned and names no file it will own")
        if paths and part != top and part not in facts.used:
            failures.append(f"{part}: owns files and is used nowhere under {top}")
    for path in sorted(tracked):
        if path.startswith(OWNED_ROOTS) and path not in owner:
            failures.append(f"{path}: no part owns it")
    declared = set(facts.dependencies)
    seen = set()
    for source, target in sorted(include_edges):
        a, b = owner.get(source), owner.get(target)
        if a and b and a != b:
            seen.add((a, b))
            if (a, b) not in declared:
                failures.append(f"{source} includes {target}: no dependency from {a} to {b}")
    for a, b in sorted(declared - seen):
        if a is None or b is None:
            failures.append("a dependency names something that is not a part")
        elif a not in facts.planned and b not in facts.planned:
            failures.append(f"dependency from {a} to {b}: no file of {a} includes one of {b}")
    for uid in required:
        if not facts.satisfied.get(uid):
            failures.append(f"{uid}: no part satisfies it")
    for uid, parts in sorted(facts.satisfied.items()):
        if uid not in required:
            failures.append(f"a satisfy names {uid}, which the document does not hold")
        if "?" in parts:
            failures.append(f"{uid}: a satisfy whose subject is not a part of the model")
    return failures


def run_validator(binary: str, root: pathlib.Path, files: list[str]) -> tuple[list[str], list[dict]]:
    """(failures of check 1, the export's elements)."""
    r = subprocess.run([binary, "-strict", "-format", "json", "-validate", *files], cwd=root,
                       capture_output=True, text=True, check=False)
    try:
        verdict = json.loads(r.stdout)
    except json.JSONDecodeError:
        return [f"the validator printed no verdict (exit {r.returncode}): {r.stderr.strip()[:300]}"], []
    failures = [f"{d.get('file', '?')}:{d.get('line', '?')}: {d.get('message', d)}"
                for d in (verdict.get("diagnostics") or []) + (verdict.get("errors") or [])
                if isinstance(d, dict)]
    failures += [str(d) for d in (verdict.get("diagnostics") or []) + (verdict.get("errors") or [])
                 if not isinstance(d, dict)]
    if r.returncode != 0 or verdict.get("status") != "holds":
        failures.append(f"the validator's status is {verdict.get('status')!r}, exit {r.returncode}")
    if failures:
        return failures, []
    with tempfile.TemporaryDirectory() as scratch:
        out = pathlib.Path(scratch) / "model.json"
        r = subprocess.run([binary, "-convert", "api-json", "-o", str(out), *files], cwd=root,
                           capture_output=True, text=True, check=False)
        if r.returncode != 0 or not out.is_file():
            return [f"the validator did not export the model (exit {r.returncode})"], []
        elements = json.loads(out.read_text(encoding="utf-8"))
    if not isinstance(elements, list) or not elements:
        return ["the export holds no element, so no check would read anything"], []
    return [], elements


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=pathlib.Path, default=REPO)
    ap.add_argument("--opensysml", metavar="BIN", default=os.environ.get("PROCESSTAP_OPENSYSML"))
    ap.add_argument("--write-requirements", action="store_true")
    args = ap.parse_args()
    root = args.root.resolve()
    required = required_of(root)
    if args.write_requirements:
        (root / GENERATED).write_text(requirements_sysml(required), encoding="utf-8")
        print(f"check_model: wrote {GENERATED}, {len(required)} requirements")
        return 0
    if not args.opensysml:
        print("check_model: no validator; give --opensysml or set PROCESSTAP_OPENSYSML", file=sys.stderr)
        return 2
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], check=True,
                            capture_output=True, text=True).stdout
    tracked = {name for name in listed.split("\0") if name and (root / name).is_file()}
    files = sorted(name for name in tracked if name.startswith(MODEL + "/") and name.endswith(".sysml"))
    failures, elements = run_validator(args.opensysml, root, files)
    if not failures:
        if (root / GENERATED).read_text(encoding="utf-8") != requirements_sysml(required):
            failures.append(f"{GENERATED} is not what --write-requirements writes from {DOCUMENT}")
        edges = set()
        for source in sorted(name for name in tracked if name.startswith(OWNED_ROOTS)):
            for quoted in includes((root / source).read_text(encoding="utf-8", errors="replace")):
                candidates = [str(pathlib.PurePosixPath(source).parent / quoted)]
                candidates += [f"{base}/{quoted}" for base in INCLUDE_ROOTS]
                target = next((c for c in candidates if c in tracked), None)
                if target is None:
                    failures.append(f"{source} includes {quoted}, which resolves to no tracked file")
                else:
                    edges.add((source, target))
        facts = Facts(elements)
        if not facts.parts:
            failures.append("the export holds no part definition")
        failures += check(facts, tracked, [uid for uid, _ in required], edges)
        print(f"check_model: {len(facts.parts)} parts ({len(facts.planned)} planned),"
              f" {sum(map(len, facts.owns.values()))} paths owned, {len(facts.dependencies)} dependencies,"
              f" {len(required)} requirements")
    for failure in failures:
        print(f"check_model: {failure}", file=sys.stderr)
    print(f"check_model: {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
