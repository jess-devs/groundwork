#!/usr/bin/env python3
"""Structural checker for a groundwork docs/ tree.

Checks the documents' structure and summarizes the verification log.
Whether the evidence supports a result is still read by hand.

    python check_docs.py docs/
    python check_docs.py --count docs/features/<slug>/historias.md
    python check_docs.py --status docs/
    python check_docs.py --selftest
"""

import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

# The closer repeats the opening fence and may add more of its character.
FENCE = re.compile(
    r"^ {0,3}(([`~])\2{2,})[^\n]*\n.*?(?:^ {0,3}\1\2*[ \t]*$|\Z)", re.M | re.S
)
ID = re.compile(r"\b(?:RF|RNF|HU|CA|AD)-\d+(?:\.\d+)?\b")
HEADING = re.compile(r"^#{1,6}\s+((?:RF|RNF|HU|AD)-\d+(?:\.\d+)?)\b", re.M)
PATHISH = re.compile(r"`([^`\s]+(?:\.md|/))`")
LINK = re.compile(r"\]\((<[^>\n]+>|[^)\s]+)\)")
COVERS = re.compile(
    r"^[ \t]*(?:\*\*)?(?:Covers|Cubre)(?:\*\*)?:(?:\*\*)?[ \t]*(.*)$", re.I | re.M
)
RESULTS = {"pass", "fail", "blocked", "pasa", "falla", "bloqueado"}
RESULT_COLUMNS = {"result", "resultado", "estado", "outcome", "veredicto"}

# Checklist headings and the examples in SKILL.md use Spanish names.
NAMES = {
    "00-contexto.md": "00-context.md",
    "01-alcance.md": "01-scope.md",
    "02-requisitos.md": "02-requirements.md",
    "03-arquitectura.md": "03-architecture.md",
    "04-calidad.md": "04-quality.md",
    "requisitos.md": "requirements.md",
    "historias.md": "stories.md",
    "decisiones.md": "decisions.md",
    "plan.md": "plan.md",
}
CANONICAL = {en: es for es, en in NAMES.items()}
STORY = re.compile(r"^(#{1,6})[ \t]+(HU-\d+)\b.*$", re.M)
DECLARATION = re.compile(
    r"^[ \t]*(?:\d+[.)]|[-+*])[ \t]+(?:\*\*|`)?(CA-\d+\.\d+)\b", re.M
)


def read_markdown(path):
    # Skip fenced examples without changing the log's source line numbers.
    text = path.read_text(encoding="utf-8-sig")
    return FENCE.sub(lambda match: "\n" * match[0].count("\n"), text)


def canonical(path, check_pair=True):
    name = CANONICAL.get(path.name, path.name)
    other = NAMES.get(name, name)
    if (
        check_pair
        and name != other
        and path.with_name(name).is_file()
        and path.with_name(other).is_file()
    ):
        raise ValueError(
            "%s: found both %s and %s. Reconcile their contents and keep one file."
            % (path.parent, name, other)
        )
    return name


def project(docs):
    md, artifacts = [], {}
    for p in sorted(docs.rglob("*.md")):
        parts = p.relative_to(docs).parts
        if parts[0] in ("referencias", "references"):
            continue
        md.append(p)
        feature = len(parts) == 3 and parts[0] == "features"
        if (len(parts) == 1 and p.name[0].isdigit()) or (
            feature and not p.name[0].isdigit()
        ):
            name = canonical(p)
            if name in NAMES:
                artifacts[p.with_name(name)] = p
    if not md:
        raise ValueError(
            "%s: no Markdown files. Pass the project documentation folder." % docs
        )
    if not artifacts:
        raise ValueError(
            "%s: no recognized Groundwork documents. "
            "Add a document such as 00-context.md or 00-contexto.md."
            % docs
        )
    folders = {p.parent for p in artifacts}
    for p in md:
        if p.parent.parent == docs / "features" and p.parent not in folders:
            raise ValueError(
                "%s: no recognized feature documents. "
                "Use a Groundwork name such as historias.md or stories.md."
                % p.parent
            )
    return md, artifacts


def without_notes(body):
    kept = []
    start = 0
    for note in re.finditer(
        r"^(#{1,6})[ \t]+(?:Notes|Notas)\b.*$", body, re.I | re.M
    ):
        if note.start() < start:
            continue
        kept.append(body[start : note.start()])
        heading = re.compile(r"^#{1,%d}[ \t]+" % len(note[1]), re.M)
        end = heading.search(body, note.end())
        start = end.start() if end else len(body)
    kept.append(body[start:])
    return "".join(kept)


def story_blocks(text):
    for match in STORY.finditer(text):
        marks, hu = match.groups()
        body = text[match.end() :]
        end = re.search(r"^#{1,%d}[ \t]+" % len(marks), body, re.M)
        if end:
            body = body[: end.start()]
        declared = [
            ca
            for ca in DECLARATION.findall(without_notes(body))
            if ca.startswith("CA-" + hu[3:] + ".")
        ]
        yield hu, body, declared


def coverage(body, reqs=None):
    def local_label(match):
        label, target = match.groups()
        path = unquote(re.split(r"[?#]", target.strip("<>"))[0])
        if reqs and (reqs.parent / path).resolve() == reqs.resolve():
            return label
        return ""

    fields = COVERS.findall(body)
    if not fields:
        first = body.strip().partition("\n")[0].replace("**", "")
        fields = re.findall(r"^Couvre\s*:\s*(.*)", first, re.I)
    return {
        ident
        for field in fields
        for ident in ID.findall(
            re.sub(r"\[([^\]]*)" + LINK.pattern, local_label, field)
        )
    }


def missing_paths(p, text, docs, feature_names):
    # A Markdown link is relative to the document. In code spans, only
    # directory names with a local anchor are reliable pointers.
    root = docs.parent
    links = {
        unquote(re.split(r"[?#]", target.strip("<>"))[0])
        for target in LINK.findall(text)
    }
    for ref in links | set(PATHISH.findall(text)):
        if "<" in ref or "*" in ref or not re.search(r"\w", ref):
            continue
        if ref.startswith(("/", "~", "\\")) or re.match(r"^[\w+.-]+:", ref):
            continue
        if ref in links:
            if not (p.parent / ref).exists():
                yield ref
            continue
        if p.parent in (root, docs) and ref in feature_names:
            continue
        if ref.endswith("/") and not ref.startswith(
            ("./", "../", "docs/", "features/", "references/", "referencias/")
        ):
            continue
        if not any((base / ref).exists() for base in (root, docs, p.parent)):
            yield ref


def check(docs):
    docs = docs.resolve()
    root = docs.parent
    md, artifacts = project(docs)
    entry = [p for p in (root / "AGENTS.md", root / "CLAUDE.md") if p.is_file()]
    text = {p: read_markdown(p) for p in md + entry}

    where, blocks = {}, {}
    for p in md:
        parts = p.relative_to(docs).parts
        scope = parts[1] if parts[0] == "features" and len(parts) > 2 else ""
        for m in HEADING.finditer(text[p]):
            where.setdefault(m.group(1), []).append(
                (p.relative_to(root).as_posix(), scope)
            )
        if p == artifacts.get(p.with_name("historias.md")):
            blocks[p] = list(story_blocks(text[p]))
            for _, _, declared in blocks[p]:
                for ca in declared:
                    where.setdefault(ca, []).append(
                        (p.relative_to(root).as_posix(), scope)
                    )
    defined = set(where)

    numbered_globally = len({s for _, s in where.get("HU-01", [])}) <= 1
    out = []
    for ident, locs in sorted(where.items()):
        scopes = [s for _, s in locs]
        clash = len(scopes) > len(set(scopes)) or "" in scopes or numbered_globally
        if len(locs) > 1 and clash:
            out.append(
                "%s is defined in more than one place: %s"
                % (ident, ", ".join(f for f, _ in locs))
            )
    feature_names = {p.name for p in artifacts.values() if p.parent != docs}
    for p in md + entry:
        rel = p.relative_to(root).as_posix()
        for missing in sorted(set(ID.findall(text[p])) - defined):
            out.append("%s: %s is referenced and defined nowhere" % (rel, missing))
        for ref in sorted(missing_paths(p, text[p], docs, feature_names)):
            out.append("%s: points at %s, which does not exist" % (rel, ref))
        if p in md and not text[p].lstrip().startswith(">"):
            out.append("%s: no header block (status, last updated, mode)" % rel)

    features = docs / "features"
    for d in (
        sorted(x for x in features.iterdir() if x.is_dir()) if features.is_dir() else []
    ):
        reqs = artifacts.get(d / "requisitos.md")
        hist = artifacts.get(d / "historias.md")
        covered = set()
        if hist and not blocks[hist]:
            out.append("%s: add a story heading with an HU ID, such as '## HU-01'." % hist)
        for hu, body, declared in blocks.get(hist, []):
            covered.update(coverage(without_notes(body), reqs))
            if not declared:
                out.append("%s: %s has no acceptance criterion" % (d.name, hu))
        required = {
            m.group(1)
            for m in HEADING.finditer(text.get(reqs, ""))
            if m.group(1).startswith(("RF-", "RNF-"))
        }
        for rid in sorted(required - covered):
            out.append("%s: %s is covered by no story" % (d.name, rid))

    # Decisions are matched by identifier alone, so two features numbering their
    # own AD-01 share one index entry. Prefix the slug if that ever bites.
    architecture = artifacts.get(
        docs / "03-arquitectura.md", docs / "03-arquitectura.md"
    )
    index = ID.findall(text.get(architecture, ""))
    for p in md:
        if p != artifacts.get(p.with_name("decisiones.md")):
            continue
        for ad in sorted(
            {
                m.group(1)
                for m in HEADING.finditer(text[p])
                if m.group(1).startswith("AD-")
            }
        ):
            if ad not in index:
                out.append(
                    "%s: %s is missing from the index in %s"
                    % (p.relative_to(root).as_posix(), ad, architecture.name)
                )
    return out


def count(artifact, checklist=None):
    checklist = (
        checklist
        or Path(__file__).resolve().parent.parent / "references" / "validation.md"
    )
    path = Path(artifact)
    name = canonical(
        path, path.name[0].isdigit() or path.parent.parent.name == "features"
    )
    total, used = 0, []
    for block in re.split(r"^## ", checklist.read_text(encoding="utf-8"), flags=re.M)[
        1:
    ]:
        title = block.splitlines()[0]
        words = title.split()
        if title == "Every artifact" or any(
            w == name or w.endswith("/" + name) for w in words
        ):
            n = len(re.findall(r"^- \[ \]", block, re.M))
            total += n
            used.append("%s (%d)" % (title, n))
    return total, used


def criteria(cell):
    # Only the leading list identifies updates. Later IDs can be references.
    cell = re.sub(r"\([^()]*\)", "", cell)
    found = []
    for item in re.split(r"\s*(?:,|\band\b|\by\b)\s*", cell):
        m = re.match(r"CA-(\d+)\.(\d+)\b", item)
        if not m:
            break
        story, first = m.groups()
        found.append(m[0])
        rest = item[m.end() :].strip()
        if not rest:
            continue
        end = re.match(r"(?:a\b|to\b|-|–)\s*CA-(\d+)\.(\d+)\b", rest)
        if not end:
            break
        last = int(end[2])
        if story != end[1] or last < int(first):
            return []
        found.extend("CA-%s.%d" % (story, n) for n in range(int(first) + 1, last + 1))
        if rest[end.end() :].strip():
            break
    return found


def log_rows(log):
    # Ignore other tables with an explicit measurement column while accepting
    # headerless logs and translated templates.
    lines = log.splitlines()
    column = "result"
    for number, line in enumerate(lines, 1):
        if "|" not in line:
            column = "result"
            continue
        row = line.strip().removeprefix("|").removesuffix("|")
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", row)]
        cells[:3] = [cell.replace("`", "").replace("**", "") for cell in cells[:3]]
        if number < len(lines) and re.fullmatch(
            r"[|: \t-]*---[|: \t-]*", lines[number]
        ):
            column = cells[2].casefold() if len(cells) >= 3 else ""
            continue
        if column in (
            "duration",
            "duración",
            "measurement",
            "medida",
            "value",
            "valor",
        ):
            continue
        if len(cells) >= 2 and (
            cells[0].startswith("HU-")
            or cells[1].startswith("CA-")
            or (
                column in RESULT_COLUMNS
                and not cells[0]
                and not cells[1]
                and len(cells) >= 3
                and cells[2]
            )
        ):
            yield number, cells, column


def status(docs):
    docs = docs.resolve()
    _, artifacts = project(docs)
    out, issues = [], []
    owners = {}
    total = 0
    for path, hist in artifacts.items():
        if path.name != "historias.md":
            continue
        labels = []
        for hu, body, declared in story_blocks(read_markdown(hist)):
            values = re.findall(
                r"^\*\*(?:Status|Estado|Statut)[.:]\*\*[ \t]*(\S.*)$", body, re.M | re.I
            )
            label = values[-1] if values else "?"
            labels.append("%s %s" % (hu, label.strip()))
            if not declared:
                issues.append("%s: %s has no acceptance criterion" % (hist, hu))
            for ca in declared:
                owners.setdefault(ca, []).append(hist.parent.name)
        if not labels:
            issues.append(
                "%s: add a story heading with an HU ID, such as '## HU-01'." % hist
            )
        else:
            out.append("%s: %s" % (hist.parent.name, ", ".join(labels)))
            total += len(labels)

    if not total and not issues:
        out.append("No stories yet. Add stories.md or historias.md in a feature folder.")
    if total:
        out.append("Stories: %d" % total)

    ambiguous = {ca for ca, scopes in owners.items() if len(scopes) > 1}
    if ambiguous:
        issues.append(
            "Excluded criterion IDs with multiple declarations: %d" % len(ambiguous)
        )
        for ca in sorted(ambiguous):
            issues.append("  %s declared in %s" % (ca, ", ".join(owners[ca])))

    latest, invalid = {}, {}
    quality = artifacts.get(docs / "04-calidad.md")
    log = read_markdown(quality) if quality else ""
    for number, cells, column in log_rows(log):
        ids = criteria(cells[1])
        location = "%s:%d" % (quality.name, number)
        if column not in RESULT_COLUMNS:
            issues.append(
                "%s: unrecognized result column. "
                "Use a result heading such as Result or Resultado in the third column."
                % location
            )
            continue
        if (
            len(cells) < 5
            or not ids
            or not all(cells[:5])
            or any(cell in ("-", "–", "—") for cell in cells[3:5])
        ):
            issues.append(
                "%s: invalid verification row. Check the story IDs, criterion IDs or ascending ranges, "
                "result, date, and evidence." % location
            )
            continue
        stories = re.findall(r"\bHU-\d+\b", cells[0])
        for ca in ids:
            hu = "HU-" + ca[3:].split(".")[0]
            if ca in ambiguous:
                issues.append(
                    "  %s: %s has multiple declarations. Check which feature this row verifies."
                    % (location, ca)
                )
            elif ca not in owners:
                issues.append(
                    "%s: %s has no declaration. Use a criterion ID declared in a story."
                    % (location, ca)
                )
            elif hu not in stories:
                issues.append(
                    "%s: %s belongs to %s. Use its story ID in the first cell."
                    % (location, ca, hu)
                )
            elif cells[2] not in RESULTS:
                invalid[ca] = location
            else:
                invalid.pop(ca, None)
                latest[ca] = cells[2], cells[3], location
    for ca, location in invalid.items():
        issues.append(
            "%s: invalid result for %s. Use pass, fail, blocked, pasa, falla, or bloqueado."
            % (location, ca)
        )
    if latest:
        tally = Counter(result for result, _, _ in latest.values())
        out.append(
            (
                "Criteria by last valid result (review errors before using these totals): "
                if issues
                else "Criteria by current result: "
            )
            + ", ".join("%s %d" % kv for kv in tally.most_common())
            + " (%d total)" % len(latest)
        )
        for ca, (result, date, location) in sorted(latest.items()):
            if result not in ("pass", "pasa"):
                hu = "HU-" + ca[3:].split(".")[0]
                out.append("  %s %s: %s (%s) %s" % (hu, ca, result, date, location))
    unlogged = sorted(owners.keys() - ambiguous - latest.keys())
    if unlogged:
        out.append(
            "Criteria without a result (%d): %s" % (len(unlogged), ", ".join(unlogged))
        )
    return out, issues


def selftest():
    import tempfile

    def tree(base, files):
        for name, body in files.items():
            f = base / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(body, encoding="utf-8")

    assert coverage("\nCouvre : RF-01, RNF-02\n") == {"RF-01", "RNF-02"}
    assert not coverage("\nNotes: RF-01\nSee RNF-02.\n")
    assert not coverage("\nText.\nCouvre : RF-01\n")
    for label in ("Excludes", "Excluye", "Depends"):
        assert not coverage("%s: RF-01" % label)

    clean = {
        "docs/00-contexto.md": "> Estado: aprobado\n\n# Contexto\n\nDatos en `s3://bucket/`, `//`\n",
        "docs/features/pago/historias.md": "> Estado: aprobado\n\n## HU-01: pagar\n\n1. CA-01.1 se ve\n",
        "docs/referencias/reto.md": "# Reto\n\nVer `anexo.md`, RF-77\n",
        "docs/03-arquitectura.md": "> Estado: aprobado\n\nAD-01, ver `00-contexto.md`\n",
        "docs/features/reserva/requisitos.md": "> Estado: aprobado\n\n### RF-01: pedir\n",
        "docs/features/reserva/historias.md": "> Estado: aprobado\n\n## HU-01: pedir\n\nCubre: RF-01\n\n1. CA-01.1 se ve\n",
        "docs/features/reserva/decisiones.md": "> Estado: aprobado\n\n## AD-01: sqlite\n",
    }
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        tree(base, clean)
        assert check(base / "docs") == [], check(base / "docs")

    broken = dict(clean)
    broken["docs/features/reserva/requisitos.md"] += "\n### RF-02: cancelar\n"
    broken["docs/features/reserva/historias.md"] += "\n## HU-02: cancelar\n"
    broken["docs/features/reserva/decisiones.md"] += "\n## AD-02: cola\n"
    broken["docs/04-calidad.md"] = "# Calidad\n\n| HU-09 | CA-09.9 | pasa |\n"
    broken["docs/00-contexto.md"] += "\nVer `05-nada.md`\n"
    broken["docs/features/pago/historias.md"] = (
        "> Estado: borrador\n\n## HU-02: pagar\n\n1. CA-02.1 se ve\n"
    )
    broken["AGENTS.md"] = "Docs in `docs/no-existe.md`\n"
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        tree(base, broken)
        found = check(base / "docs")
        for expected in (
            "RF-02 is covered by no story",
            "HU-02 has no acceptance criterion",
            "CA-09.9 is referenced and defined nowhere",
            "HU-09 is referenced and defined nowhere",
            "AD-02 is missing from the index",
            "points at 05-nada.md",
            "04-calidad.md: no header block",
            "HU-02 is defined in more than one place",
            "AGENTS.md: points at docs/no-existe.md",
        ):
            assert any(expected in line for line in found), (expected, found)
        assert len(found) == 9, found
        import os

        cwd = os.getcwd()
        os.chdir(base / "docs")
        try:
            assert check(Path(".")) == found, check(Path("."))
        finally:
            os.chdir(cwd)

    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        tree(
            base,
            {
                "validation.md": "## Every artifact\n\n- [ ] a\n- [ ] b\n\n"
                "## 02-requisitos.md and features/*/requisitos.md\n\n- [ ] c\n\n"
                "## features/*/historias.md\n\n- [ ] d\n- [ ] e\n- [ ] f\n",
                "docs/features/reserva/historias.md": "## HU-01: pedir\n\n**Story.** As a user\n\n1. CA-01.1: x\n2. CA-01.2: z\n\n**Status.** verified\n**Notes.** local\n\n"
                "## HU-02: cancelar\n\n1. CA-02.1: y\n\n**Estado.** en progreso\n",
                "docs/04-calidad.md": "| Story | Criterion | Result | Date | Evidence |\n| --- | --- | --- | --- | --- |\n"
                "| HU-01 | CA-01.1: x | pass | 2026-01-01 | seen |\n"
                "| HU-02 | CA-02.1: y | pass | 2026-01-01 | seen |\n"
                "| HU-01 | CA-01.2: z | pass | 2026-01-01 | seen |\n"
                "| HU-02 | CA-02.1: y | blocked | 2026-01-02 | code changed |\n",
            },
        )
        assert count("features/reserva/historias.md", base / "validation.md")[0] == 5
        assert count("docs/02-requisitos.md", base / "validation.md")[0] == 3
        lines, issues = status(base / "docs")
        assert not issues, issues
        assert lines[0] == "reserva: HU-01 verified, HU-02 en progreso", lines
        assert lines[1] == "Stories: 2", lines
        assert lines[2] == "Criteria by current result: pass 2, blocked 1 (3 total)", (
            lines
        )
        assert lines[3].startswith("  HU-02 CA-02.1: blocked (2026-01-02)"), lines
        assert len(lines) == 4, lines
        assert criteria("CA-02.1 a CA-02.3") == ["CA-02.1", "CA-02.2", "CA-02.3"]
        assert criteria("CA-01.6 y CA-01.8") == ["CA-01.6", "CA-01.8"]

    from contextlib import redirect_stdout
    from io import StringIO

    def expect(code, message, *args):
        output = StringIO()
        with redirect_stdout(output):
            actual = main(["check_docs.py", *map(str, args)])
        assert actual == code and message in output.getvalue(), (
            actual,
            output.getvalue(),
        )
        return output.getvalue()

    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        expect(2, "not a directory", "--status", docs)
        tree(docs, {"notes.md": "> draft\n"})
        expect(1, "no recognized Groundwork", "--status", docs)
        tree(docs, {"00-context.md": "> draft\n"})
        tree(docs, {"notes/historias.md": "> draft\n", "notes/stories.md": "> draft\n"})
        expect(0, "Structural errors in %s: 0" % docs, docs)
        expect(0, "N = 15", "--count", docs / "notes/stories.md")
        expect(0, "No stories yet", "--status", docs)
        tree(docs, {"features/a/notes.md": "> draft\n"})
        expect(1, "no recognized feature documents", "--status", docs)
        tree(docs, {"features/a/plan.md": "> draft\n"})
        expect(0, "No stories yet", "--status", docs)
        hist = "features/search/stories.md"
        tree(docs, {hist: "> draft\n## No ID\n"})
        expect(1, "add a story heading with an HU ID", "--status", docs)
        tree(docs, {"features/search/historias.md": "> draft\n"})
        for args in [(docs,), ("--status", docs), ("--count", docs / hist)]:
            expect(1, "both historias.md and stories.md", *args)

    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        hist = "features/guide/stories.md"
        req = "> draft\n## RF-01.1\n"
        story = "> draft\n## HU-01\nCovers: [RF-01.1](%srequirements.md#rf-011-search-records)\n1. CA-01.1: x\n"
        tree(
            docs,
            {
                "features/search/requirements.md": req,
                "features/search/stories.md": "> draft\n## HU-01\nCovers: RF-01.1\n1. CA-01.2: y\n",
                "features/guide/requirements.md": req,
                hist: story % "../search/",
            },
        )
        assert check(docs) == ["guide: RF-01.1 is covered by no story"]
        tree(docs, {hist: story % "./"})
        expect(0, "Structural errors in %s: 0" % docs, docs)

    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        hist = "features/search/stories.md"
        intro = "> draft\n## HU-01\n**Story.** As a reader\n"
        declarations = "1. CA-01.1: x\n2. CA-01.2: y\n"
        story = intro + declarations
        quality = "04-quality.md"
        marker = "orange notebook"
        fail = "| HU-01 | CA-01.1 | fail | d1 | orange notebook |\n"
        passed = "| HU-01 | CA-01.1 | pass | d2 | seen |\n"

        def report(log, code, message):
            tree(docs, {quality: "> draft\n" + log})
            output = expect(code, message, "--status", docs)
            assert marker not in output, output
            return output

        for heading in ("Notas", "Notes"):
            notes = (
                "### %s\n- CA-01.1: see below\n"
                "#### Details\n- CA-01.2: see below\n" % heading
            )
            tree(docs, {hist: intro + notes + "### Criteria\n" + declarations})
            expect(0, "Structural errors in %s: 0" % docs, docs)
            output = report(fail, 0, "HU-01 ?")
            assert "As a reader" not in output and "04-quality.md:2" in output
        tree(docs, {hist: story + "3. CA-01.1: duplicate\n"})
        expect(1, "CA-01.1 is defined in more than one place", docs)
        report(fail, 1, "04-quality.md:2: CA-01.1 has multiple declarations")
        tree(docs, {hist: story})
        for fence in ("~~~", "```"):
            report(fence + "\n" + passed + fence * 2 + "\n" + fail, 0, "04-quality.md:5")
        for row in (
            "| HU-01 | CA-01.1 | pass | d2 |   |",
            "| HU-01 | CA-01.1 | pass |   | orange notebook |",
            "| HU-01 | CA-01.1, CA-01.2 to CA-01.1 | pass | d2 | seen |",
            "| | | pass | d2 | seen |",
        ):
            output = report(
                fail + row, 1, "04-quality.md:3: invalid verification row"
            )
            assert "fail 1" in output and "pass 1" not in output, output
        for placeholder in ("-", "–", "—"):
            for date, evidence in ((placeholder, "seen"), ("d2", placeholder)):
                row = "| HU-01 | CA-01.1 | pass | %s | %s |\n" % (date, evidence)
                output = report(
                    fail + row, 1, "04-quality.md:3: invalid verification row"
                )
                assert "fail 1" in output and "pass 1" not in output, output
        report(
            fail + "\n| Aspect | Target | Approach |\n|---|---|---|\n| | | improve |\n",
            0,
            "fail 1 (1 total)",
        )
        report(
            "| Story | Criterion | Result | Date | Evidence |\n|---|---|---|---|---|\n"
            + fail
            + "| | | blocked | d | reason |\n",
            1,
            "04-quality.md:5: invalid verification row",
        )
        for result in ("done", "arbitrary"):
            bad = "| HU-01 | CA-01.1 | %s | d2 | orange notebook |\n" % result
            output = report(fail + bad, 1, "04-quality.md:3: invalid result")
            assert "Criteria by last valid result" in report(passed + bad, 1, "invalid result")
            assert "fail 1" in output and result not in output, output
            report(fail + bad + passed, 0, "pass 1 (1 total)")
        report(
            "| HU-01 | CA-01.1 — See CA-01.2 | pass | d | seen |", 0, "pass 1 (1 total)"
        )
        for column in ("Estado", "Outcome", "Veredicto", "Resultado"):
            header = (
                "| HU | CA | %s | Fecha | Evidencia |\n|---|---|---|---|---|\n" % column
            )
            report(header + fail, 0, "fail 1 (1 total)")
        report(
            header.replace("Resultado", "Other") + fail,
            1,
            "unrecognized result column. "
            "Use a result heading such as Result or Resultado in the third column.",
        )
        for result in ("pasa", "falla", "bloqueado"):
            report(fail.replace("fail", result), 0, result + " 1 (1 total)")

    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        hist = "features/search/stories.md"
        second = "features/save/historias.md"
        quality = "04-quality.md"
        log = "> draft\n| HU-01, HU-02 | CA-01.1 to CA-01.2, CA-02.1 | blocked | d1 | offline |\n"
        search = (
            "> draft\n## HU-01\n1. CA-01.1: x\n2. CA-01.2: y\n**Statut.** en cours\n"
        )
        save = "> draft\n## HU-02\n1. CA-02.1: see CA-01.1\n"
        tree(
            docs,
            {
                "03-architecture.md": "> draft\nAD-01\n",
                "features/search/decisions.md": "> draft\n## AD-01\n",
                "references/brief.md": "RF-99\n",
                hist: search,
                second: save,
                quality: log,
            },
        )
        expect(0, "Structural errors in %s: 0" % docs, docs)
        expect(0, "HU-01 en cours", "--status", docs)
        expect(0, "HU-02 CA-02.1: blocked", "--status", docs)
        log += "| HU-01 | CA-01.1: see CA-01.2 | pass | d2 | ok |\n"
        tree(docs, {quality: log})
        expect(0, "blocked 2, pass 1 (3 total)", "--status", docs)
        log += "| HU-01, HU-02 | CA-01.1, CA-02.1 | fail | d3 | broken |\n"
        tree(docs, {quality: log})
        expect(0, "fail 2, blocked 1 (3 total)", "--status", docs)
        expect(0, "HU-01 CA-01.1: fail (d3)", "--status", docs)
        tree(docs, {second: save + "## HU-01\n1. CA-01.1: duplicate\n"})
        expect(1, "Excluded criterion IDs with multiple declarations: 1", "--status", docs)
        expect(1, "CA-01.1 declared in save, search", "--status", docs)
        expect(1, "(2 total)", "--status", docs)
        tree(docs, {second: save, quality: "| HU-01 | CA-02.1 | pass | d | ok |\n"})
        expect(1, "CA-02.1 belongs to HU-02. Use its story ID in the first cell.", "--status", docs)
        annotated = (
            "| HU-01 | CA-01.1 (x), CA-01.2 (y): see CA-02.1 | pass | d | ok |\n"
        )
        tree(docs, {quality: annotated})
        expect(0, "pass 2 (2 total)", "--status", docs)
        expect(0, "Criteria without a result (1): CA-02.1", "--status", docs)
        reopened = (
            "| HU-01 | CA-01.1, CA-01.2 | pass | d1 | ok |\n"
            "| `HU-01` | `CA-01.1`, `CA-01.2` | blocked | d2 | changed |\n"
            "~~~md\n| HU-01 | CA-01.1 | pass | d3 | example |\n~~~\n"
            "| Story | Criterion | Duration | Date | Evidence |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| HU-01 | CA-01.1 | 25 ms | d4 | measured |\n"
        )
        tree(docs, {quality: reopened})
        expect(0, "blocked 2 (2 total)", "--status", docs)
        tree(docs, {quality: "| HU-01 | CA-01.2 | pasa | d | ok |\n"})
        expect(0, "Criteria without a result (2): CA-01.1, CA-02.1", "--status", docs)
        tree(docs, {quality: "| HU-01 | CA-01.2 | pasa |\n"})
        expect(1, "invalid verification row", "--status", docs)
        tree(docs, {"04-calidad.md": "> draft\n"})
        expect(1, "both 04-calidad.md and 04-quality.md", "--status", docs)

        for es, en in NAMES.items():
            assert count(docs / "example" / es) == count(docs / "example" / en)
        assert count("stories.md")[0] == 15
        assert count("04-quality.md")[0] == 11

    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        tree(
            docs,
            {
                "item one.md": "> draft\n",
                "features/x/requirements.md": "> draft\n## RF-01\n## RNF-02\n## RF-03\n",
                "features/x/historias.md": "> draft\nCovers: RF-01\n## HU-01\n"
                "### Notes\nCovers: RF-03\n#### Details\nCovers: RF-01\n"
                "### Coverage\n**Cubre:** RNF-02\n1. CA-01.2: also see CA-01.1 and RF-01\n"
                "```md\n1. CA-01.1: example\nCovers: RF-01\n```\n"
                "## HU-02\nSee CA-02.1\n## Notes\nCovers: RF-03\n",
                "00-context.md": "> draft\nExamples: `out/`, `device/123/`, `historias.md`.\n"
                "[Remote](https://example.org/guide.md) [Broken](guide.md#part)\n"
                "[OK](item%20one.md) [Missing](<item missing.md>)\n"
                "`docs/features/gone/` `features/x/missing.md`\n",
            },
        )
        found = check(docs)
        for expected in (
            "RF-01 is covered by no story",
            "RF-03 is covered by no story",
            "CA-01.1 is referenced and defined nowhere",
            "CA-02.1 is referenced and defined nowhere",
            "HU-02 has no acceptance criterion",
            "points at guide.md",
            "points at item missing.md",
            "points at docs/features/gone/",
            "points at features/x/missing.md",
        ):
            assert any(expected in line for line in found), (expected, found)
        assert len(found) == 9, found

    skill = Path(__file__).resolve().parent.parent / "SKILL.md"
    body = skill.read_text(encoding="utf-8").split("---", 2)[2]
    for eol in ("\n", "\r\n"):
        size = len(body.replace("\n", eol))
        assert size <= 19000, "SKILL.md body is %d chars with %r" % (size, eol)


def main(argv):
    try:
        return run(argv)
    except (OSError, UnicodeError) as error:
        print(error)
        return 2
    except ValueError as error:
        print(error)
        return 1


def run(argv):
    if "--selftest" in argv:
        selftest()
        print("selftest ok")
        return 0
    if "--count" in argv:
        if argv[-1] == "--count":
            print("--count needs an artifact name")
            return 2
        n, used = count(argv[argv.index("--count") + 1])
        print("N = %d: %s" % (n, " + ".join(used)))
        return 0
    rest = [a for a in argv[1:] if a != "--status"]
    docs = Path(rest[0] if rest else "docs")
    if not docs.is_dir():
        print("not a directory: %s" % docs)
        return 2
    if "--status" in argv:
        lines, issues = status(docs)
        for line in lines + issues:
            print(line)
        return 1 if issues else 0
    problems = check(docs)
    for line in problems:
        print(line)
    print("Structural errors in %s: %d" % (docs, len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
