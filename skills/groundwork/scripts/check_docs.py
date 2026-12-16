#!/usr/bin/env python3
"""Structural checker for a groundwork docs/ tree.

Checks the documents' structure and summarizes the verification log.
Whether the evidence supports a result is still read by hand.

    python check_docs.py docs/
    python check_docs.py --count docs/features/<slug>/historias.md
    python check_docs.py --status docs/
    python check_docs.py --selftest
"""

import posixpath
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
    r"^[ \t]*(?:\d+[.)]|[-+*])[ \t]+(?:\[[ xX]\][ \t]+)?"
    r"(?:\*\*|`)?(CA-\d+\.\d+)\b",
    re.M,
)


def read_markdown(path):
    # Skip fenced examples without changing the log's source line numbers.
    text = path.read_text(encoding="utf-8-sig")
    return FENCE.sub(lambda match: "\n" * match[0].count("\n"), text)


def display_id(ident):
    return re.sub(
        r"\d{25,}",
        lambda part: "%s... (%d digits)" % (part[0][:16], len(part[0])),
        ident,
    )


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


def recognized(parts):
    if not parts or CANONICAL.get(parts[-1], parts[-1]) not in NAMES:
        return False
    if parts[-1][0].isdigit():
        return len(parts) == 1
    return len(parts) == 3 and parts[0] == "features"


def project(docs):
    md, artifacts = [], {}
    for p in sorted(docs.rglob("*.md")):
        parts = p.relative_to(docs).parts
        if parts[0] in ("referencias", "references"):
            continue
        md.append(p)
        if recognized(parts):
            artifacts[p.with_name(canonical(p))] = p
    if not artifacts:
        reason = "no recognized Groundwork documents" if md else "no Markdown files"
        hint = "Pass the documentation folder (docs/ or the agreed documentation root)."
        candidates = set()
        for p in md:
            parts = p.relative_to(docs).parts
            if parts[0] in (".git", "node_modules"):
                continue
            if recognized(parts[1:]) and p.is_file():
                candidates.add(docs / parts[0])
        if len(candidates) == 1:
            hint += " Possible documentation folder: %s" % candidates.pop()
        else:
            hint += " Look for a document such as 00-context.md or 00-contexto.md."
        raise ValueError("%s: %s. %s" % (docs, reason, hint))
    folders = {p.parent for p in artifacts}
    for p in md:
        if p.parent.parent == docs / "features" and p.parent not in folders:
            raise ValueError(
                "%s: no recognized feature documents. "
                "Use a Groundwork name such as historias.md or stories.md." % p.parent
            )
    return md, artifacts


def without_notes(body):
    kept = []
    start = 0
    for note in re.finditer(r"^(#{1,6})[ \t]+(?:Notes|Notas)\b.*$", body, re.I | re.M):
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


def decision_numbering(text):
    values = []
    for line in text.lstrip().splitlines():
        if not line.lstrip().startswith(">"):
            break
        match = re.fullmatch(
            r"\s*>\s*(?:(?:Numbering|Numeración)\s*:"
            r"|\*\*(?:Numbering|Numeración)\s*(?:\*\*:|:\*\*))\s*(.*)",
            line,
            re.IGNORECASE,
        )
        if match:
            values.append(match[1].strip().lower())
    if len(values) > 1:
        raise ValueError("Keep only one Numbering or Numeración field in the header.")
    if values and values[0] not in ("global", "local"):
        raise ValueError("Set Numbering or Numeración to global or local.")
    return values[0] if values else "global"


def decision_index(text):
    # Older indexes and translated documents may have no recognizable heading.
    body = without_notes(text)
    sections = []
    for heading in re.finditer(
        r"^(#{1,6})[ \t]+(?:Decisions|Decisiones|Decision index|[ÍI]ndice de decisiones)"
        r"[ \t]*#*[ \t]*$",
        body,
        re.I | re.M,
    ):
        end = re.compile(r"^#{1,%d}[ \t]+" % len(heading[1]), re.M)
        next_heading = end.search(body, heading.end())
        stop = next_heading.start() if next_heading else None
        sections.append(body[heading.end() : stop])
    return "\n".join(sections) if sections else body


def decision_entries(index, docs):
    # The first ID names the decision. A mention in its description cannot
    # stand in for another decision's index entry.
    for line in index.splitlines():
        start = re.match(
            r"^\s*(?:\||[-*+]|\d+[.)])?\s*(?:\*\*)?\[?(?:\*\*|`)?(AD-\d+(?:\.\d+)?)\b",
            line,
        )
        if not start:
            continue
        direct, paths = set(), set()
        for label, target in re.findall(r"\[([^\]]*)" + LINK.pattern, line):
            if any(ad != start[1] for ad in ID.findall(label) if ad.startswith("AD-")):
                continue
            ref = unquote(re.split(r"[?#]", target.strip("<>"))[0])
            if label.strip(" `*") == start[1]:
                direct.add(ref)
            else:
                paths.add(ref)
        for ref in PATHISH.findall(line):
            if ref.startswith(docs.name + "/"):
                ref = ref[len(docs.name) + 1 :]
            paths.add(ref)
        # An explicit link on the ID takes precedence over a path in the description.
        targets = {
            posixpath.normpath(posixpath.join(docs.name, ref))
            for ref in direct or paths
            if not re.match(r"^[\w+.-]+:", ref)
            and Path(ref).name in ("decisiones.md", "decisions.md")
        }
        if len(targets) == 1:
            yield start[1], targets.pop()


def check(docs):
    docs = docs.resolve()
    root = docs.parent
    md, artifacts = project(docs)
    entry = [p for p in (root / "AGENTS.md", root / "CLAUDE.md") if p.is_file()]
    text = {p: read_markdown(p) for p in md + entry}

    where, blocks = {}, {}
    out = []
    decisions, local = set(), set()
    for p in md:
        parts = p.relative_to(docs).parts
        scope = parts[1] if parts[0] == "features" and len(parts) > 2 else ""
        rel = p.relative_to(root).as_posix()
        if p == artifacts.get(p.with_name("decisiones.md")):
            decisions.add(rel)
            try:
                if decision_numbering(text[p]) == "local":
                    local.add(rel)
            except ValueError as error:
                out.append(f"{rel}: {error}")
        for m in HEADING.finditer(text[p]):
            where.setdefault(m.group(1), []).append((rel, scope))
        if p == artifacts.get(p.with_name("historias.md")):
            blocks[p] = list(story_blocks(text[p]))
            for _, _, declared in blocks[p]:
                for ca in declared:
                    where.setdefault(ca, []).append((rel, scope))
    defined = set(where)

    numbered_globally = len({s for _, s in where.get("HU-01", [])}) <= 1
    repeated_local = set()
    for ident, locs in sorted(where.items()):
        if len(locs) < 2:
            continue
        scopes = [s for _, s in locs]
        same_scope = len(scopes) > len(set(scopes)) or "" in scopes
        hint = ""
        if ident.startswith("AD-"):
            if not same_scope and all(f in local for f, _ in locs):
                repeated_local.add(ident)
                continue
            if same_scope:
                hint = ". Give each decision a unique ID."
            else:
                hint = (
                    ". Renumber the decisions or set '> Numbering: local' in each "
                    "decision file if each feature has its own sequence."
                )
        elif not same_scope and not numbered_globally:
            continue
        out.append(
            "%s is defined in more than one place: %s%s"
            % (display_id(ident), ", ".join(f for f, _ in locs), hint)
        )
    feature_names = {p.name for p in artifacts.values() if p.parent != docs}
    for p in md + entry:
        rel = p.relative_to(root).as_posix()
        for missing in sorted(set(ID.findall(text[p])) - defined):
            out.append(
                "%s: %s is referenced and defined nowhere" % (rel, display_id(missing))
            )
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
            out.append(
                "%s: add a story heading with an HU ID, such as '## HU-01'." % hist
            )
        for hu, body, declared in blocks.get(hist, []):
            covered.update(coverage(without_notes(body), reqs))
            if not declared:
                out.append(
                    "%s: %s has no acceptance criterion" % (d.name, display_id(hu))
                )
        required = {
            m.group(1)
            for m in HEADING.finditer(text.get(reqs, ""))
            if m.group(1).startswith(("RF-", "RNF-"))
        }
        for rid in sorted(required - covered):
            out.append("%s: %s is covered by no story" % (d.name, display_id(rid)))

    architecture = artifacts.get(
        docs / "03-arquitectura.md", docs / "03-arquitectura.md"
    )
    index = decision_index(text.get(architecture, ""))
    index_path = architecture.relative_to(root).as_posix()
    indexed = set(ID.findall(index))
    entries = set(decision_entries(index, docs)) if repeated_local else set()
    for ad, locs in sorted(where.items()):
        if not ad.startswith("AD-"):
            continue
        for f in sorted({f for f, _ in locs} & decisions):
            if ad not in indexed:
                out.append(
                    "%s: %s is missing from the index in %s"
                    % (f, display_id(ad), index_path)
                )
            elif ad in repeated_local and (ad, f) not in entries:
                out.append(
                    f"{index_path}: link {display_id(ad)} to {f} in the same index entry."
                )
    return out


def count(artifact, checklist=None):
    checklist = (
        checklist
        or Path(__file__).resolve().parent.parent / "references" / "validation.md"
    )
    path = Path(artifact)
    leaf = posixpath.basename(str(artifact).replace("\\", "/"))
    if leaf in ("", ".", "..") or not path.name or path.is_dir():
        raise IsADirectoryError("--count needs a file name or path, for example plan.md")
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


def criteria(cell, story_counts, owners):
    # Only the leading list identifies updates. Later IDs can be references.
    cell = re.sub(r"\([^()]*\)", "", cell)
    found = {}

    def add(ca):
        if ca not in owners:
            raise ValueError(
                "%s has no declaration. Use a criterion ID declared in a story"
                % display_id(ca)
            )
        found[ca] = None

    # A period can end a sentence, but CA-01.2.3 must never update CA-01.2.
    criterion = re.compile(r"CA-(\d+)\.(\d+)\b(?!\.\w)")
    # Look for attempts at another ID only at the boundary with the description.
    # A colon or an em dash starts prose, even if the next word is another ID.
    fragment = re.compile(r"(?:and|y|to|a|[;/])?\s*CA(?=\s*[-\d]|$)", re.I)
    connector = re.compile(r"(?:a\b|to\b|-|–)\s*")

    def range_start(text):
        match = connector.match(text)
        if match:
            tail = text[match.end() :]
            if not tail or fragment.match(tail) or re.fullmatch(r"\d+(?:\.\d+)?", tail):
                return match
        return None

    # A comma followed by "and" or "y" is a single list separator.
    for item in re.split(r"\s*(?:(?:,\s*)?\b(?:and|y)\b|,)\s*", cell.strip()):
        m = criterion.match(item)
        if not m:
            if not item or fragment.match(item):
                message = "Use a complete criterion ID in each list item"
                if found and item:
                    message += ". Use a colon or em dash before a description"
                raise ValueError(message)
            break
        story, first = m.groups()
        rest = item[m.end() :].strip()
        separator = range_start(rest)
        end = criterion.match(rest, separator.end()) if separator else None
        suffix = rest[end.end() :].strip() if end else rest
        if separator and (not end or range_start(suffix)):
            raise ValueError("Use exactly two complete criterion IDs in a range")
        if fragment.match(suffix):
            raise ValueError("Separate criterion IDs with commas")
        if not end:
            add(m[0])
            if suffix:
                break
            continue
        last_story, last_suffix = end.groups()
        span = "%s to %s" % (display_id(m[0]), display_id(end[0]))
        if story != last_story:
            raise ValueError("%s spans different stories" % span)
        if first == last_suffix:
            add(m[0])
        else:
            if not (first.isascii() and last_suffix.isascii()):
                raise ValueError("%s requires digits 0-9" % span)
            try:
                start, last = int(first), int(last_suffix)
            except ValueError:
                raise ValueError(
                    "%s exceeds the integer conversion limit" % span
                ) from None
            width = len(first)
            end_width = max(width, len(str(last)))
            if last < start:
                raise ValueError("%s descends" % span)
            if len(last_suffix) != end_width:
                raise ValueError("%s has inconsistent padding" % span)
            add(m[0])
            if last - start + 1 > story_counts[story]:
                raise ValueError(
                    "%s exceeds the number of criteria declared for %s"
                    % (span, display_id("HU-" + story))
                )
            for n in range(start + 1, last + 1):
                add("CA-%s.%0*d" % (story, width, n))
        if suffix:
            break
    return list(found)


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
    verified = []
    total = 0
    for path, hist in artifacts.items():
        if path.name != "historias.md":
            continue
        labels = []
        for hu, body, declared in story_blocks(read_markdown(hist)):
            values = re.findall(
                r"^\*\*(?:Status|Estado|Statut)(?:[.:]\*\*|\*\*:)[ \t]*(\S.*)$",
                without_notes(body),
                re.M | re.I,
            )
            label = values[-1].strip() if values else "?"
            labels.append("%s %s" % (display_id(hu), label))
            if label.casefold() in ("verified", "verificada"):
                verified.append(
                    (hist.relative_to(docs.parent).as_posix(), hu, declared)
                )
            if not declared:
                issues.append(
                    "%s: %s has no acceptance criterion" % (hist, display_id(hu))
                )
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
        out.append(
            "No stories yet. Add stories.md or historias.md in a feature folder."
        )
    if total:
        out.append("Stories: %d" % total)

    ambiguous = {ca for ca, scopes in owners.items() if len(scopes) > 1}
    if ambiguous:
        issues.append(
            "Excluded criterion IDs with multiple declarations: %d" % len(ambiguous)
        )
        for ca in sorted(ambiguous):
            issues.append(
                "  %s declared in %s" % (display_id(ca), ", ".join(owners[ca]))
            )

    story_counts = Counter(ca[3:].split(".")[0] for ca in owners)
    latest, invalid = {}, {}
    quality = artifacts.get(docs / "04-calidad.md")
    log = read_markdown(quality) if quality else ""
    for number, cells, column in log_rows(log):
        location = "%s:%d" % (quality.name, number)
        if column not in RESULT_COLUMNS:
            issues.append(
                "%s: unrecognized result column. "
                "Use a result heading such as Result or Resultado in the third column."
                % location
            )
            continue
        try:
            ids = criteria(cells[1], story_counts, owners)
        except ValueError as error:
            issues.append("%s: invalid verification row. %s." % (location, error))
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
        stories = set(re.findall(r"\bHU-\d+\b", cells[0]))
        before = len(issues)
        for ca in ids:
            hu = "HU-" + ca[3:].split(".")[0]
            if ca in ambiguous:
                issues.append(
                    "  %s: %s has multiple declarations. Check which feature this row verifies."
                    % (location, display_id(ca))
                )
            elif hu not in stories:
                issues.append(
                    "%s: %s belongs to %s. Use its story ID in the first cell."
                    % (location, display_id(ca), display_id(hu))
                )
        if len(issues) != before:
            continue
        for ca in ids:
            if cells[2] not in RESULTS:
                invalid[ca] = location
            else:
                invalid.pop(ca, None)
                latest[ca] = cells[2], cells[3], location
    for ca, location in invalid.items():
        issues.append(
            "%s: invalid result for %s. Use pass, fail, blocked, pasa, falla, or bloqueado."
            % (location, display_id(ca))
        )
    # Use each story's own declarations. Feature folders may reuse a story ID.
    for path, hu, declared in verified:
        for ca in declared:
            if ca in ambiguous or ca in invalid:
                continue
            reason = "has no valid result"
            if ca in latest:
                result, _, location = latest[ca]
                if result in ("pass", "pasa"):
                    continue
                reason = f"is {result} at {location}"
            issues.append(
                f"{path}: {display_id(hu)} is marked verified but {display_id(ca)} "
                f"{reason}. Reopen the story or record a passing observation."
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
                out.append(
                    "  %s %s: %s (%s) %s"
                    % (display_id(hu), display_id(ca), result, date, location)
                )
    unlogged = sorted(owners.keys() - ambiguous - latest.keys())
    if unlogged:
        out.append(
            "Criteria without a result (%d): %s"
            % (len(unlogged), ", ".join(map(display_id, unlogged)))
        )
    return out, issues


def selftest():
    from importlib.util import module_from_spec, spec_from_file_location

    path = Path(__file__).resolve().with_name("selftest_docs.py")
    spec = spec_from_file_location("selftest_docs", path)
    suite = module_from_spec(spec)
    spec.loader.exec_module(suite)
    suite.selftest(check, count, coverage, criteria, main, status, NAMES)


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
        artifact = "" if argv[-1] == "--count" else argv[argv.index("--count") + 1]
        n, used = count(artifact)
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
