"""Regression tests loaded by check_docs.py --selftest."""

import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path


def tree(base, files):
    for name, body in files.items():
        f = base / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(body, encoding="utf-8")


def _test_coverage_labels(coverage):
    assert coverage("\nCouvre : RF-01, RNF-02\n") == {"RF-01", "RNF-02"}
    assert not coverage("\nNotes: RF-01\nSee RNF-02.\n")
    assert not coverage("\nText.\nCouvre : RF-01\n")
    for label in ("Excludes", "Excluye", "Depends"):
        assert not coverage("%s: RF-01" % label)


def clean_project():
    return {
        "docs/00-contexto.md": "> Estado: aprobado\n\n# Contexto\n\nDatos en `s3://bucket/`, `//`\n",
        "docs/features/pago/historias.md": "> Estado: aprobado\n\n## HU-01: pagar\n\n1. CA-01.1 se ve\n",
        "docs/referencias/reto.md": "# Reto\n\nVer `anexo.md`, RF-77\n",
        "docs/03-arquitectura.md": "> Estado: aprobado\n\nAD-01, ver `00-contexto.md`\n",
        "docs/features/reserva/requisitos.md": "> Estado: aprobado\n\n### RF-01: pedir\n",
        "docs/features/reserva/historias.md": "> Estado: aprobado\n\n## HU-01: pedir\n\nCubre: RF-01\n\n1. CA-01.1 se ve\n",
        "docs/features/reserva/decisiones.md": "> Estado: aprobado\n\n## AD-01: sqlite\n",
    }


def _test_decision_index_headings(check, clean):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        tree(base, clean)
        assert check(base / "docs") == [], check(base / "docs")
        arch = "docs/03-arquitectura.md"
        for rows in (
            "## Notas\n### Decisions\nAD-01\n",
            "## Decisiones\n### Notas\n#### Detalles\nAD-01\n",
            "## Índice de decisiones\n## Resumen\nAD-01\n",
        ):
            tree(base, {arch: "> Estado: aprobado\n\n" + rows})
            found = check(base / "docs")
            missing = "AD-01 is missing from the index in " + arch
            assert any(missing in m for m in found), found
        tree(base, {arch: "> draft\n## Décisions\nAD-01\n## Notes\n### Decisions\n"})
        assert not check(base / "docs")


def _test_decision_numbering(check, clean):
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        a = "features/pago/decisiones.md"
        b = "features/reserva/decisions.md"
        es = "> Estado: aprobado\n> Numeración: local\n"
        en = "> Status: approved\n> Numbering: local\n"
        one = f"- [AD-01](./{a}#ad-01)\n"
        two = f"| `AD-01` | Store | `{b}` |\n"
        index = "03-architecture.md"

        def decisions(first, second, rows=one + two):
            tree(
                docs,
                {
                    a: first + "\n## AD-01\n",
                    b: second + "\n## AD-01\n",
                    index: "> draft\n\n" + rows,
                },
            )
            return check(docs)

        # Local decisions with global stories. Each row must match both ID and path.
        tree(
            docs,
            {
                "features/pago/historias.md": "> draft\n## HU-01\n1. CA-01.1\n",
                "features/reserva/stories.md": "> draft\n## HU-02\n1. CA-02.1\n",
            },
        )
        assert not decisions(es, en)
        bold = f"- **[AD-01]({a}#ad-01)** See `{b}`\n| **[AD-01]({b})** | Store |\n"
        assert not decisions(es, en, bold)
        for title in ("Decisions", "Decisiones", "Decision index", "Índice de decisiones"):
            section = f"## {title}\n### Payments\n" + one
            hidden = section + "### Notes\n#### Archive\n" + two
            found = decisions(es, en, hidden)
            expected = f"docs/{index}: link AD-01 to docs/{b}"
            assert len(found) == 1 and found[0].startswith(expected), found
            assert not decisions(es, en, hidden + "### Booking\n" + two)
        assert not decisions(
            "> **Numeración:** Local\n",
            "> **Numbering**: LOCAL\n",
            one.replace("./", "./../docs/") + two.lstrip("| "),
        )
        for file in (docs / a, docs / b, docs / index):
            crlf = file.read_text(encoding="utf-8").replace("\n", "\r\n")
            file.write_bytes(crlf.encode("utf-8"))
        assert not check(docs)
        descriptive = one.rstrip() + f" See `{b}`\n"
        assert not decisions(es, en, descriptive + two)
        for wrong in (
            one,
            one + "## Notes\n### Decisions\n" + two,
            "## Decisions\n" + one + "## Summary\n" + two,
            one + f"- **[AD-01]({a})** **[AD-01]({b})**\n",
            descriptive,
            one + f"AD-01 | `{a}` | `{b}`\n",
            one + f"- [AD-01]({a}) [AD-01]({b})\n",
            one + f"AD-01\n`{b}`\n",
            one + two.replace("AD-01", "AD-010 (see AD-01)"),
            one + f"- AD-01 see [AD-02]({b}#ad-02)\n",
            one + two.replace("reserva", "otra-reserva"),
        ):
            found = decisions(es, en, wrong)
            assert any(b in msg and "link AD-01" in msg for msg in found), found
        assert not decisions(es, en, one + two.replace("features/", "docs/features/"))
        for first in (
            "> draft\n",
            "> Numbering: global\n",
            "> draft\n\n> Numbering: local\n",
        ):
            found = decisions(first, en)
            assert len(found) == 1 and a in found[0] and b in found[0], found
        for invalid, error in (
            ("> Numbering: other\n", "Set Numbering"),
            ("> **Numeración:** local extra\n", "Set Numbering"),
            (es + "> Numbering: local\n", "Keep only one"),
        ):
            found = decisions(invalid, en)
            assert any(a in msg and error in msg for msg in found), found
        found = decisions(es + "\n## AD-01\n", en)
        assert len(found) == 1 and "unique ID" in found[0], found

        # Two branches with local stories can still collide on a global decision.
        tree(
            docs,
            {
                "features/pago/historias.md": clean["docs/features/pago/historias.md"],
                "features/reserva/stories.md": clean["docs/features/pago/historias.md"],
            },
        )
        for ad in ("AD-01", "AD-30"):
            tree(
                docs,
                {
                    a: f"> draft\n## {ad}\n",
                    b: f"> draft\n## {ad}\n",
                    index: "> draft\n" + (one + two).replace("AD-01", ad),
                },
            )
            found = check(docs)
            assert (
                len(found) == 1 and ad in found[0] and a in found[0] and b in found[0]
            ), found


def _test_structural_errors(check, clean):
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


def _test_checklist_and_status_summary(count, status):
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
        checklist = base / "validation.md"
        assert count(base / "docs/features/reserva/historias.md", checklist)[0] == 5
        assert count(base / "docs/02-requisitos.md", checklist)[0] == 3
        lines, issues = status(base / "docs")
        assert not issues, issues
        assert lines[0] == "reserva: HU-01 verified, HU-02 en progreso", lines
        assert lines[1] == "Stories: 2", lines
        assert lines[2] == "Criteria by current result: pass 2, blocked 1 (3 total)", (
            lines
        )
        assert lines[3].startswith("  HU-02 CA-02.1: blocked (2026-01-02)"), lines
        assert len(lines) == 4, lines


def _test_criterion_ranges(criteria):
    counts = Counter({"01": 3, "02": 3})
    ids = ["CA-02.1", "CA-02.2", "CA-02.3", "CA-01.١", "CA-01.6", "CA-01.8"]
    assert criteria("CA-02.1 a CA-02.3", counts, ids) == ids[:3]
    assert criteria("CA-01.١ to CA-01.١", counts, ids) == ["CA-01.١"]
    assert criteria("CA-01.6 y CA-01.8", counts, ids) == ids[-2:]


def cli_expectations(main):
    def expect(code, message, *args):
        output = StringIO()
        with redirect_stdout(output):
            actual = main(["check_docs.py", *map(str, args)])
        assert actual == code and message in output.getvalue(), (
            actual,
            output.getvalue(),
        )
        return output.getvalue()

    return expect


def _test_count_paths(expect):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "plan.md"
        folder.mkdir()
        missing = str(Path(tmp) / "future")
        suffixes = ("/", "\\", "/.", "/..", "\\.", "\\..")
        for path in ("", ".", folder.anchor, folder, *(missing + s for s in suffixes)):
            output = expect(2, "plan.md", "--count", path)
            assert "N =" not in output and "Traceback" not in output, output
        expect(2, "plan.md", "--count")
        expect(
            0,
            "N = 14: Every artifact (8) + features/*/plan.md (6)",
            "--count",
            Path(tmp) / "features/search/plan.md",
        )
        expect(0, "N = 8", "--count", Path(tmp) / "notes.md")
        for name in ("historias.md", "stories.md"):
            expect(0, "N = 15", "--count", Path(tmp) / "features/search" / name)


def _test_documentation_root(expect):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for mode in ((), ("--status",)):
            expect(1, "documentation folder", *mode, root)
        tree(root, {"docs/manual.md": "# Generated", "docs/stories.md": "# Example"})
        for folder in (".git", "node_modules"):
            tree(root / folder, {"00-context.md": "> draft\n"})
            expect(0, "No stories yet", "--status", root / folder)
        for mode in ((), ("--status",)):
            output = expect(1, "docs/ or the agreed documentation root", *mode, root)
            assert "Possible documentation folder" not in output, output
        story = "> draft\n## HU-01\n1. CA-01.1: saved\n"
        tree(root, {"design/features/save/historias.md": story})
        for mode in ((), ("--status",)):
            output = expect(1, str(root.resolve() / "design"), *mode, root)
            assert output.rstrip().endswith(str(root.resolve() / "design")), output
        expect(0, "Structural errors", root / "design")
        expect(0, "HU-01", "--status", root / "design")
        tree(root, {"docs/00-context.md": "> draft\n"})
        for mode in ((), ("--status",)):
            output = expect(1, "no recognized Groundwork", *mode, root)
            assert "Possible documentation folder" not in output, output


def _test_document_discovery(expect):
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        expect(2, "not a directory", "--status", docs)
        tree(docs, {"notes.md": "> draft\n"})
        expect(1, "no recognized Groundwork", "--status", docs)
        tree(docs, {"00-context.md": "> draft\n"})
        for mode in ((), ("--status",)):
            expect(1, str(docs.resolve()), *mode, docs.parent)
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


def _test_verified_stories(expect):
    for filename, quality, field, closed, good, bad, blocked in (
        ("stories.md", "04-quality.md", "Status", "Verified", "pass", "fail", "blocked"),
        ("historias.md", "04-calidad.md", "Estado", "VERIFICADA", "pasa", "falla", "bloqueado"),
    ):
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp) / "docs"
            hist = f"features/search/{filename}"
            story = "> draft\n## HU-01\n1. CA-01.1: x\n2. CA-01.2: y\n"
            label = f"**{field}.** {closed}\n"
            tree(docs, {hist: story + label + "### Notas\n**Estado.** pendiente\n"})
            first = f"> draft\n| HU-01 | CA-01.1 | {good} | d1 | seen |\n"
            row = "| HU-01 | CA-01.2 | %s | d2 | seen |\n"
            passed = first + row % good
            warning = f"docs/{hist}: HU-01 is marked verified but CA-01.2"
            for log, reason in (
                (first, "has no valid result"),
                (first + row % blocked, f"is {blocked} at {quality}:3"),
                (first + row % bad, f"is {bad} at {quality}:3"),
                (passed + row % blocked, f"is {blocked} at {quality}:4"),
            ):
                tree(docs, {quality: log})
                expect(0, "Structural errors in %s: 0" % docs, docs)
                output = expect(1, f"{warning} {reason}", "--status", docs)
                assert output.count("is marked verified") == 1, output
                tree(docs, {quality: log + row % good})
                expect(0, f"{good} 2 (2 total)", "--status", docs)

            tree(docs, {quality: first + row % "unknown"})
            output = expect(1, "invalid result for CA-01.2", "--status", docs)
            assert warning not in output, output
            tree(docs, {quality: first + row % "unknown" + row % good})
            expect(0, f"{good} 2 (2 total)", "--status", docs)
            tree(docs, {quality: passed + row % ""})
            output = expect(1, "invalid verification row", "--status", docs)
            assert warning not in output and f"{good} 2 (2 total)" in output, output

            tree(docs, {quality: first + row % blocked})
            for prefix in (f"**{field}**:", f"**{field}:**", "**Statut**:"):
                tree(docs, {hist: story + f"{prefix} {closed}\n"})
                expect(1, f"{warning} is {blocked} at {quality}:3", "--status", docs)
                tree(docs, {hist: story + f"{prefix} verified locally\n"})
                expect(0, "HU-01 verified locally", "--status", docs)
            for state in ("pending", "en progreso", "verified locally"):
                tree(
                    docs,
                    {
                        hist: story
                        + label
                        + f"**{field}.** {state}\n### Notes\n"
                        + label
                    },
                )
                expect(0, f"HU-01 {state}", "--status", docs)

            # The same HU number in a second feature has its own criteria.
            other = f"features/save/{filename}"
            tree(docs, {other: "> draft\n## HU-01\n1. CA-01.3: z\n" + label})
            expect(
                1,
                f"docs/{other}: HU-01 is marked verified but CA-01.3",
                "--status",
                docs,
            )
            tree(docs, {other: "> draft\n## HU-01\n1. CA-01.2: z\n" + label})
            output = expect(1, "CA-01.2 declared in save, search", "--status", docs)
            assert "is marked verified" not in output, output


def _test_feature_coverage_links(check, expect):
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


def _test_verification_log(expect, criteria):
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

        def criterion_declarations():
            for heading in ("Notas", "Notes"):
                notes = (
                    "### %s\n- [x] CA-01.1: see below\n"
                    "#### Details\n- CA-01.2: see below\n" % heading
                )
                tree(docs, {hist: intro + notes + "### Criteria\n" + declarations})
                expect(0, "Structural errors in %s: 0" % docs, docs)
                output = report(fail, 0, "HU-01 ?")
                assert "As a reader" not in output and "04-quality.md:2" in output
            tree(docs, {hist: story + "3. CA-01.1: duplicate\n"})
            expect(1, "CA-01.1 is defined in more than one place", docs)
            report(fail, 1, "04-quality.md:2: CA-01.1 has multiple declarations")
            tree(docs, {hist: story + "### Done\n- [x] CA-01.1: completed\n"})
            expect(1, "CA-01.1 is defined in more than one place", docs)
            report(fail, 1, "04-quality.md:2: CA-01.1 has multiple declarations")

        def verification_rows():
            tree(docs, {hist: story})
            for fence in ("~~~", "```"):
                report(
                    fence + "\n" + passed + fence * 2 + "\n" + fail, 0, "04-quality.md:5"
                )
            for row in (
                "| HU-01 | CA-01.1 | pass | d2 |   |",
                "| HU-01 | CA-01.1 | pass |   | orange notebook |",
                "| HU-01 | CA-01.1, CA-01.2 to CA-01.1 | pass | d2 | seen |",
                "| | | pass | d2 | seen |",
            ):
                output = report(fail + row, 1, "04-quality.md:3: invalid verification row")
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
                assert "Criteria by last valid result" in report(
                    passed + bad, 1, "invalid result"
                )
                assert "fail 1" in output and result not in output, output
                report(fail + bad + passed, 0, "pass 1 (1 total)")
            report(
                "| HU-01 | CA-01.1 — See CA-01.2 | pass | d | seen |", 0, "pass 1 (1 total)"
            )

        def criterion_lists():
            tree(docs, {hist: story + "3. CA-01.3: z\n"})
            for word in ("and", "y"):
                cell = f"CA-01.1, CA-01.2, {word} CA-01.3"
                report(passed.replace("CA-01.1", cell), 0, "pass 3 (3 total)")
            for cell in (
                "CA-01.1, boot store, disabled",
                "CA-01.1, C",
                "CA-01.1, 2 attempts",
                "CA-01.1, cached",
                "CA-01.1: CA-01.2",
                "CA-01.1 — CA-01.2",
                "CA-01.1: ca 3 veces",
                "CA-01.1 — ca 3 veces",
                "CA-01.1, and then fixed",
                "CA-01.1, y luego",
                "CA-01.1 (rechecked).",
                "CA-01.1 a revisar",
                "CA-01.1 to verify",
                "CA-01.1: see CA-01.2.3",
            ):
                report(passed.replace("CA-01.1", cell), 0, "pass 1 (1 total)")
            report(passed.replace("CA-01.1", "CA-01.1 to CA-01.2: CA-01.3"), 0, "pass 2")
            for fragment in ("ca 3 veces", "CA 01.2"):
                row = passed.replace("CA-01.1", f"CA-01.1, {fragment}")
                output = report(fail + row, 1, "04-quality.md:3: invalid verification row")
                assert "colon or em dash" in output and fragment not in output, output
                assert "CA-01.1: fail (d1) 04-quality.md:2" in output, output
            for cell in (
                "CA-01.1.3",
                "CA-01.12.3",
                "CA-01.1 CA-01.2",
                "CA-01.1 CA-01.2.3",
                "CA-01.1 a CA-01.2 CA-01.3",
                "CA-01.1; CA-01.2",
                "CA-01.1 / CA-01.2",
                "CA-01.1, CA",
                "CA-01.1, ca-01.2",
                "CA-01.1, CA 01.2",
                "CA-01.1 andCA-01.2",
                "CA-01.1 to CA",
                "CA-01.1 to 3",
                "CA-01.1-3",
                "CA-01.1 to CA-01.2-3",
                "CA-01.1, CA-01.",
                "CA-01.1, and CA-01.",
                "CA-01.1, y",
                "CA-01.1, and",
                "CA-01.1 and CA-",
                "CA-01.1 y CA-01.x, CA-01.2",
                "CA-01.1, , CA-01.2",
                "CA-01.1,",
                "CA-01.1 y",
                "CA-01.1 to",
                "CA-01.1 a CA-01.",
                "CA-01.1-CA-01.2.3",
                "CA-01.1 –",
                "CA-01.1 to CA-01.2.3",
                "CA-01.1 to CA-01.2 to CA-01.3",
            ):
                row = passed.replace("CA-01.1", cell)
                output = report(fail + row, 1, "04-quality.md:3: invalid verification row")
                assert "has no declaration" not in output, output
                assert "fail 1 (1 total)" in output and "CA-01.1: fail (d1)" in output, output
                report(passed + fail.replace("CA-01.1", cell), 1, "pass 1 (1 total)")
            both = passed.replace("CA-01.1", "CA-01.1, CA-01.2")
            bad = fail.replace("CA-01.1", "CA-01.1 a CA-01.2, CA-")
            report(both + bad, 1, "pass 2 (2 total)")
            # A later valid observation still applies. The bad row remains an error.
            output = report(both + bad + fail, 1, "04-quality.md:3: invalid verification row")
            assert "CA-01.1: fail (d1) 04-quality.md:4" in output and "pass 1" in output

        def localized_results():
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

        def sparse_and_large_ranges():
            sparse = (
                intro + "- CA-01.1: one\n- CA-01.3: three\n- CA-01.4: four\n"
                "## HU-010\n- CA-010.1: other story\n"
                "## HU-02\n- CA-02.999999999: high\n- CA-02.1000000000: higher\n"
            )
            tree(docs, {hist: sparse})
            for cell, problem in (
                ("CA-01.1 to CA-01.10000", "CA-01.1 to CA-01.10000 exceeds"),
                ("CA-01.1 to CA-01.4", "CA-01.1 to CA-01.4 exceeds"),
                ("CA-01.1 to CA-01.3", "CA-01.2 has no declaration"),
                ("CA-01.1, CA-01.01", "CA-01.01 has no declaration"),
                ("CA-01.1, CA-010.1", "CA-010.1 belongs to HU-010"),
                ("CA-01.02 to CA-01.3", "CA-01.02 to CA-01.3 has inconsistent padding."),
                ("CA-01.02 to CA-01.1", "CA-01.02 to CA-01.1 descends."),
                ("CA-01.٢ to CA-01.3", "requires digits 0-9"),
                ("CA-01.2 to CA-010.1", "spans different stories"),
                ("CA-01.2 to CA-01.3", "CA-01.2 has no declaration"),
            ):
                row = "| HU-01 | %s | pass | d2 | orange notebook |\n" % cell
                output = report(fail + row, 1, "04-quality.md:3:")
                assert problem in output and "fail 1 (1 total)" in output, output
                assert "CA-01.1: fail (d1) 04-quality.md:2" in output, output
            long_suffix = "9876543210123456" + "7" * 4984
            long_id = "CA-01." + long_suffix
            digit_limit = getattr(sys, "get_int_max_str_digits", lambda: 0)()
            for cell, problem in (
                ("%s to CA-01.3" % long_id, "descends"),
                ("CA-01.1 to %s" % long_id, "exceeds the number of criteria declared"),
            ):
                row = "| HU-01 | %s | pass | d2 | orange notebook |\n" % cell
                output = report(fail + row, 1, "04-quality.md:3: invalid verification row")
                line = next(
                    line
                    for line in output.splitlines()
                    if line.startswith("04-quality.md:3:")
                )
                if digit_limit and digit_limit < len(long_suffix):
                    problem = "exceeds the integer conversion limit"
                assert problem in line and len(line) < 200, line
                assert "CA-01.9876543210123456... (5000 digits)" in line, line
                assert long_suffix not in output, output
                assert "CA-01.1: fail (d1) 04-quality.md:2" in output, output
            long_story = sparse.replace(
                "## HU-010\n", "- %s: long suffix\n## HU-010\n" % long_id
            )
            tree(docs, {hist: long_story})
            report(
                fail + "| HU-01 | %s to %s | pass | d2 | seen |\n" % (long_id, long_id),
                0,
                "fail 1, pass 1 (2 total)",
            )
            tree(docs, {hist: sparse})
            mixed = "| HU-01 | CA-01.1, CA-01.2 | pass | d2 | orange notebook |\n"
            report(
                fail.replace("fail", "done") + mixed,
                1,
                "04-quality.md:2: invalid result for CA-01.1",
            )
            output = report(
                fail + mixed.replace("pass", "done"), 1, "CA-01.2 has no declaration"
            )
            assert "invalid result" not in output, output
            high = "CA-02.999999999 to CA-02.1000000000"
            ids = ["CA-02.999999999", "CA-02.1000000000"]
            assert criteria(high + ", " + high, Counter({"02": 2}), ids) == ids
            report(
                fail + "| HU-02 | %s | pass | d2 | seen |\n" % high,
                0,
                "pass 2, fail 1 (3 total)",
            )
            tree(docs, {hist: sparse + "## HU-01\n- CA-01.4: duplicate\n"})
            output = report(
                fail + mixed.replace("CA-01.2", "CA-01.4"),
                1,
                "04-quality.md:3: CA-01.4 has multiple declarations",
            )
            assert "fail 1 (1 total)" in output, output
            report(
                fail + "| HU-01 | CA-01.1 to CA-01.4 | pass | d2 | seen |\n",
                1,
                "CA-01.1 to CA-01.4 exceeds",
            )

        criterion_declarations()
        verification_rows()
        criterion_lists()
        localized_results()
        sparse_and_large_ranges()


def _test_cross_feature_status(expect, count, NAMES):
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
        expect(
            1, "Excluded criterion IDs with multiple declarations: 1", "--status", docs
        )
        expect(1, "CA-01.1 declared in save, search", "--status", docs)
        expect(1, "Criteria without a result (2): CA-01.2, CA-02.1", "--status", docs)
        tree(docs, {second: save, quality: "| HU-01 | CA-02.1 | pass | d | ok |\n"})
        expect(
            1,
            "CA-02.1 belongs to HU-02. Use its story ID in the first cell.",
            "--status",
            docs,
        )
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
        assert count(docs / "example/stories.md")[0] == 15
        assert count(docs / "example/04-quality.md")[0] == 11


def _test_padded_criterion_ids(expect):
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        quality = "04-quality.md"
        tree(
            docs,
            {
                "features/search/stories.md": "> draft\n## HU-01\n"
                "- [ ] CA-01.01: search\n"
                "2. [x] **CA-01.02**: filter\n"
                "3) [X] `CA-01.03`: clear\n"
                "- CA-01.09: padded\n- CA-01.9: unpadded\n"
                "- CA-01.10: ten\n- CA-01.11: eleven\n"
                "- CA-01.1: one\n- CA-01.2: two\n- CA-01.3: three\n"
                "- [x] See CA-01.01\n- [!] CA-01.02\n- [x]CA-01.03\n"
                "> - [x] CA-01.01\n"
                "```md\n- [x] CA-01.01: example\n```\n"
                "- [x] CA-02.01: different story\n"
                "### Notes\n#### Details\n- [x] CA-01.02: reference\n"
                "## HU-02\n- [ ] CA-02.01: save\n",
            },
        )
        expect(0, "Structural errors in %s: 0" % docs, docs)
        expect(0, "Criteria without a result (11):", "--status", docs)

        log = (
            "> draft\n"
            "| HU-01 | CA-01.01 to CA-01.03 | pass | d1 | seen |\n"
            "| HU-01 | CA-01.09 a CA-01.11 | pass | d1 | seen |\n"
        )
        tree(docs, {quality: log})
        expect(0, "Structural errors in %s: 0" % docs, docs)
        expect(0, "pass 6 (6 total)", "--status", docs)
        expect(
            0,
            "Criteria without a result (5): CA-01.1, CA-01.2, CA-01.3, CA-01.9, CA-02.01",
            "--status",
            docs,
        )
        log += (
            "| HU-01 | CA-01.01 to CA-01.03 | blocked | d2 | changed |\n"
            "| HU-01 | CA-01.9 a CA-01.11 | blocked | d2 | changed |\n"
            "| HU-01 | CA-01.02 | pass | d3 | seen again |\n"
        )
        tree(docs, {quality: log})
        expect(0, "Structural errors in %s: 0" % docs, docs)
        output = expect(0, "blocked 5, pass 2 (7 total)", "--status", docs)
        for ca, line in (("01", 4), ("03", 4), ("9", 5), ("10", 5), ("11", 5)):
            entry = "HU-01 CA-01.%s: blocked (d2) 04-quality.md:%d" % (ca, line)
            assert entry in output, output

        for cell in (
            "CA-01.01, CA-01.02 to CA-01.3",
            "CA-01.1 to CA-01.03",
            "CA-01.01 to CA-01.1",
            "CA-01.03 to CA-01.01",
            "CA-01.01 to CA-02.01",
        ):
            row = "| HU-01 | %s | fail | d4 | wrong range |\n" % cell
            tree(docs, {quality: log + row})
            output = expect(
                1, "04-quality.md:7: invalid verification row", "--status", docs
            )
            assert "blocked 5, pass 2 (7 total)" in output, output
        row = "| HU-02 | CA-01.01 to CA-01.03 | fail | d4 | wrong story |\n"
        tree(docs, {quality: log + row})
        output = expect(1, "CA-01.02 belongs to HU-01", "--status", docs)
        assert "blocked 5, pass 2 (7 total)" in output, output


def _test_unicode_and_mixed_width_ranges(expect):
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "docs"
        quality = "04-quality.md"
        tree(
            docs,
            {
                "features/search/stories.md": "> draft\n## HU-01\n"
                "- CA-01.١: Arabic-Indic one\n- CA-01.٢: Arabic-Indic two\n"
                "- CA-01.1: one\n- CA-01.2: two\n- CA-01.3: three\n"
                "- CA-01.３: fullwidth three\n"
                "- CA-01.098: ninety-eight\n- CA-01.099: ninety-nine\n"
                "- CA-01.100: one hundred\n",
            },
        )
        log = (
            "> draft\n"
            "| HU-01 | CA-01.2 | blocked | d1 | seen |\n"
            "| HU-01 | CA-01.١, CA-01.٢ | pass | d1 | seen |\n"
            "| HU-01 | CA-01.098 a CA-01.100 | pass | d1 | seen |\n"
        )
        tree(docs, {quality: log})
        expect(0, "pass 5, blocked 1 (6 total)", "--status", docs)
        for cell in (
            "CA-01.١ to CA-01.٢",
            "CA-01.1 to CA-01.３",
            "CA-01.2, CA-01.098 to CA-01.99",
        ):
            row = "| HU-01 | %s | fail | d2 | wrong range |\n" % cell
            tree(docs, {quality: log + row})
            output = expect(
                1, "04-quality.md:5: invalid verification row", "--status", docs
            )
            assert "pass 5, blocked 1 (6 total)" in output, output
            assert "HU-01 CA-01.2: blocked (d1) 04-quality.md:2" in output, output


def _test_notes_examples_and_paths(check):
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


def _test_skill_size():
    skill = Path(__file__).resolve().parent.parent / "SKILL.md"
    body = skill.read_text(encoding="utf-8").split("---", 2)[2]
    for eol in ("\n", "\r\n"):
        size = len(body.replace("\n", eol))
        assert size <= 19000, "SKILL.md body is %d chars with %r" % (size, eol)


def selftest(check, count, coverage, criteria, main, status, NAMES):
    _test_coverage_labels(coverage)
    clean = clean_project()
    _test_decision_index_headings(check, clean)
    _test_decision_numbering(check, clean)
    _test_structural_errors(check, clean)
    _test_checklist_and_status_summary(count, status)
    _test_criterion_ranges(criteria)

    expect = cli_expectations(main)
    _test_count_paths(expect)
    _test_documentation_root(expect)
    _test_document_discovery(expect)
    _test_verified_stories(expect)
    _test_feature_coverage_links(check, expect)
    _test_verification_log(expect, criteria)
    _test_cross_feature_status(expect, count, NAMES)
    _test_padded_criterion_ids(expect)
    _test_unicode_and_mixed_width_ranges(expect)
    _test_notes_examples_and_paths(check)
    _test_skill_size()


def test_selftest_cli():
    checker = Path(__file__).resolve().with_name("check_docs.py")
    subprocess.run([sys.executable, "-I", "-B", checker, "--selftest"], check=True)
