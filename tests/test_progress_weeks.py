"""tools/progress.py's `Progress by week` table: one row per project week (Monday to Sunday,
week 1 the week of the first commit's day), each EXE's strict figure and the combined figures
at the end of the week, re-derived from the same history walk as the progress-over-days charts,
plus the hand-written note of progress/weeks.csv. No game bytes: the tables are made up."""

from __future__ import annotations

import re

from test_progress import SHA, U_MATCHED, synthetic_config
from test_progress_timeline import (
    TACP,
    UFO,
    commit,
    history_repo,
    row,
    snapshot,
    status_text,
    tables,
    timeline_module,
)

_SECTION = re.compile(r'<section class="weeks" aria-labelledby="weeks">(.*?)</section>', re.S)
_BODY_ROW = re.compile(r"<tr><th scope=\"row\">(.*?)</th>(.*?)</tr>")
HEADERS = ["Project week", "Dates", "UFO2P", "TACP", "Combined (by bytes)",
           "Points gained vs previous week", "Matched bytes", "Bytes added", "Functions matched",
           "Added", "Share of functions", "Fuzzy", "Why"]  # fmt: skip


def weeks_module():
    progress = timeline_module()
    for name in ("Week", "read_weeks"):
        assert hasattr(progress, name), f"progress.py has no {name}"
    return progress


def week_rows(page: str) -> list[list[str]]:
    """Each body row's cells, the row header first."""
    found = _SECTION.findall(page)
    assert len(found) == 1, "the page has no weeks section, or two"
    return [[head, *re.findall(r"<td>(.*?)</td>", cells)]
            for head, cells in _BODY_ROW.findall(found[0])]  # fmt: skip


def four_weeks(progress, tmp_path):
    """A commit on Thu 8 Oct (no tables yet), the tables on Thu 15 Oct, a match on Tue 20 Oct,
    then only a commit on Tue 27 Oct: four weeks, the last one cut at 27 Oct."""
    (uf, uu), (tf, tu) = tables(tmp_path).values()
    snaps = [snapshot(progress, "w1", "2026-10-15", {UFO: (uf, uu, None), TACP: (tf, tu, None)}),
             snapshot(progress, "w2", "2026-10-20", {UFO: (uf, uu, status_text(row(U_MATCHED))),
                                                     TACP: (tf, tu, None)})]  # fmt: skip
    commits = [commit(progress, "w0", "2026-10-08", "docs: the plan"),
               commit(progress, "w3", "2026-10-27", "docs: another plan")]
    return progress.build_timeline(snaps, commits, (), (), ())


def test_weeks_run_monday_to_sunday_from_the_first_day(tmp_path):
    progress = weeks_module()
    weeks = four_weeks(progress, tmp_path).weeks
    assert [(w.number, w.start, w.end, w.last) for w in weeks] == [
        (1, "2026-10-05", "2026-10-11", "2026-10-11"),
        (2, "2026-10-12", "2026-10-18", "2026-10-18"),
        (3, "2026-10-19", "2026-10-25", "2026-10-25"),
        (4, "2026-10-26", "2026-11-01", "2026-10-27")]
    assert all(w.why == "" for w in weeks)


def test_a_week_holds_the_figures_at_its_end_carried_over(tmp_path):
    """Week 1 has no tables yet; week 2 the tables with nothing matched; week 3 the match;
    week 4 has no snapshot and carries week 3's figures."""
    progress = weeks_module()
    timeline = four_weeks(progress, tmp_path)
    first, second, third, fourth = timeline.weeks
    assert first.totals == (None, None) and first.combined is None
    assert [t.matched_bytes for t in second.totals] == [0, 0]
    assert third.totals[0].percent == 6.5574 and third.totals[0].matched_functions == 1
    assert fourth.totals == third.totals
    assert third.combined == third.totals[0] + third.totals[1]
    # The same figures as the day at the week's end.
    day = next(d for d in timeline.days if d.date == third.last)
    assert tuple(t.percent for t in third.totals) == day.percents


def test_the_rendered_rows(tmp_path):
    progress = weeks_module()
    timeline = four_weeks(progress, tmp_path)
    page = progress.render_html(progress.derive(synthetic_config(tmp_path / "c")), SHA,
                                timeline=timeline)  # fmt: skip
    rows = week_rows(page)
    dash = progress.NO_FIGURE
    assert rows[0] == ["1", "5–11 Oct", *[dash] * 10, ""]
    assert rows[1][:4] == ["2", "12–18 Oct", "0.000%", "0.000%"]
    combined = timeline.weeks[2].combined
    assert rows[2] == ["3", "19–25 Oct", "6.557%", "0.000%", f"{combined.percent:.3f}%",
                       f"+{combined.percent:.3f}%", f"{combined.matched_bytes:,}",
                       f"+{combined.matched_bytes:,}", "1", "+1",
                       f"{combined.functions_percent:.2f}%", f"{combined.fuzzy_percent:.2f}%",
                       ""]  # fmt: skip
    assert rows[3][:2] == ["4", "26 Oct–1 Nov, to 27 Oct"]
    assert rows[3][5:8] == ["+0.000%", f"{combined.matched_bytes:,}", "+0"]
    section = _SECTION.findall(page)[0]
    assert [h for h in re.findall(r'<th scope="col">(.*?)</th>', section)] == HEADERS
    assert "progress/weeks.csv" in section and "<h2 id=\"weeks\">Progress by week</h2>" in section
    assert page.index("Progress over days") < page.index("Progress by week") < page.index(
        "<h2>The mosaic</h2>")


def test_points_gained_is_the_difference_of_the_shown_figures():
    """1.2118% and 0.5465% show as 1.212% and 0.546%: the gain shown is +0.666, not the
    +0.665 of the unrounded figures."""
    progress = weeks_module()
    before = progress.Totals(code_bytes=1_000_000, matched_bytes=5465)
    now = progress.Totals(code_bytes=1_000_000, matched_bytes=12118)
    weeks = (progress.Week(1, "2026-10-12", "2026-10-18", "2026-10-18", (before, None)),
             progress.Week(2, "2026-10-19", "2026-10-25", "2026-10-25", (now, None)))
    timeline = progress.Timeline(("UFO2P.EXE", "TACP.EXE"), weeks=weeks)
    page = "\n".join(progress._weeks_html(timeline))
    rows = re.findall(r"<tr><th scope=\"row\">(.*?)</th>(.*?)</tr>", page)
    cells = [re.findall(r"<td>(.*?)</td>", c) for _h, c in rows]
    # Cells: Dates, UFO2P, TACP, Combined, Points gained, Matched bytes, Bytes added, ...
    assert cells[0][3:5] == ["0.546%", "+0.546%"]  # week 1 compares to 0
    assert cells[1][3:5] == ["1.212%", "+0.666%"]
    assert cells[1][6] == "+6,653"


def write_weeks(tmp_path, text: str):
    path = tmp_path / "weeks.csv"
    path.write_bytes(text.encode("utf-8"))
    return path


def test_read_weeks_fills_the_why(tmp_path):
    progress = weeks_module()
    weeks = four_weeks(progress, tmp_path).weeks
    path = write_weeks(tmp_path, 'week,why\n3,"The match, at last."\n1,Setup.\n')
    found = progress.read_weeks(path, weeks)
    assert [w.why for w in found] == ["Setup.", "", "The match, at last.", ""]
    assert [w.totals for w in found] == [w.totals for w in weeks]


def test_a_missing_weeks_csv_leaves_every_why_empty(tmp_path):
    progress = weeks_module()
    weeks = four_weeks(progress, tmp_path).weeks
    assert progress.read_weeks(tmp_path / "absent.csv", weeks) == weeks


def test_read_weeks_refuses_a_bad_file(tmp_path):
    progress = weeks_module()
    weeks = four_weeks(progress, tmp_path).weeks
    bad = {"wrong header": "week,note\n1,x\n",
           "too many fields": "week,why\n1,x,y\n",
           "not a number": "week,why\none,x\n",
           "zero": "week,why\n0,x\n",
           "negative": "week,why\n-1,x\n",
           "leading zero": "week,why\n01,x\n",
           "twice": "week,why\n2,x\n2,y\n",
           "beyond the last week": "week,why\n5,x\n"}
    for why, text in bad.items():
        path = write_weeks(tmp_path, text)
        try:
            progress.read_weeks(path, weeks)
        except progress.ProgressError as exc:
            assert str(path) in str(exc), (why, exc)
        else:
            raise AssertionError(f"accepted a weeks.csv with {why}")


def test_main_renders_the_weeks_with_an_escaped_note(tmp_path):
    """The history repository runs Thu 1 Oct to Sat 3 Oct 2026: one week, cut at 3 Oct."""
    progress = weeks_module()
    repo, _env = history_repo(tmp_path)
    (repo / "progress" / "weeks.csv").write_text('week,why\n1,"<b>Tables</b> & a match"\n',
                                                  encoding="utf-8")  # fmt: skip
    out = tmp_path / "out"
    assert progress.main(["--config", str(repo / "config"), "--out", str(out)]) == 0
    page = (out / "index.html").read_text(encoding="utf-8")
    (week,) = week_rows(page)
    assert week[:3] == ["1", "28 Sep–4 Oct, to 3 Oct", "6.557%"]
    assert week[-1] == "&lt;b&gt;Tables&lt;/b&gt; &amp; a match"
    assert "<b>Tables" not in page


def test_main_without_weeks_csv_renders_empty_notes(tmp_path):
    progress = weeks_module()
    repo, _env = history_repo(tmp_path)
    out = tmp_path / "out"
    assert progress.main(["--config", str(repo / "config"), "--out", str(out)]) == 0
    (week,) = week_rows((out / "index.html").read_text(encoding="utf-8"))
    assert week[-1] == ""


def test_main_refuses_a_bad_weeks_csv(tmp_path, capsys):
    progress = weeks_module()
    repo, _env = history_repo(tmp_path)
    (repo / "progress" / "weeks.csv").write_text("week,why\n2,x\n", encoding="utf-8")
    assert progress.main(["--config", str(repo / "config"), "--out", str(tmp_path / "o")]) == 2
    assert "weeks.csv" in capsys.readouterr().err


def test_no_history_no_weeks_section(tmp_path):
    """Outside a checkout, and in a shallow clone, the section is left out like the charts."""
    progress = weeks_module()
    config = synthetic_config(tmp_path)
    assert 'class="weeks"' not in progress.render_html(progress.derive(config), SHA)
    shallow = progress.Timeline(("UFO2P.EXE", "TACP.EXE"), note=progress.SHALLOW_NOTE)
    page = progress.render_html(progress.derive(config), SHA, timeline=shallow)
    assert 'class="weeks"' not in page
