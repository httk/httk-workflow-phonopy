"""The ``phonopy.calculation.vasp`` collector's results stored with *httk-store*."""

from pathlib import Path
from typing import Any, cast

import pytest
from httk.core import FileRecord, Run, TotalEnergyRecord
from httk.workflow import collect_tree, store_collected

from conftest import ENERGIES, phonopy_tree
from httk import store


def test_the_store_links_the_parent_run_to_the_displacement_runs(tmp_path: Path) -> None:
    phonopy_tree(tmp_path / "tree" / "CsCl")
    items = list(collect_tree(tmp_path / "tree"))
    path = tmp_path / "results.sqlite"

    reports = store_collected(items, str(path), id_base="httk.test")

    assert all("storage_error" not in report for report in reports)
    stored = [cast(dict[str, Any], report["stored"]) for report in reports]
    run_ids = [entry["run"] for entry in stored]
    with store.Backend.sqlite(path) as backend:
        runs = []
        for run_id in run_ids:
            searcher = store.SqlStore(backend).searcher()
            variable = searcher.variable(Run)
            searcher.add(variable.id == run_id)
            runs.append(next(iter(searcher.results(run=variable))).run)
        searcher = store.SqlStore(backend).searcher()
        energies = [row.entry for row in searcher.results(entry=searcher.variable(TotalEnergyRecord))]
        searcher = store.SqlStore(backend).searcher()
        files = [row.entry for row in searcher.results(entry=searcher.variable(FileRecord))]
    *children, parent = runs
    links = sorted((edge.label, edge.entry_id) for edge in parent.artifacts if edge.entry_type == "runs")
    assert links == [("disp-001", run_ids[0]), ("disp-002", run_ids[1])]
    # Each displacement run names its own total energy, stored as a typed record.
    by_id = {energy.id: energy.total_energy for energy in energies}
    named = [{edge.label: edge.entry_id for edge in child.outputs}["total_energy"] for child in children]
    assert [by_id[entry_id] for entry_id in named] == pytest.approx(ENERGIES)
    assert [file.url for file in files] == ["CsCl/phonopy_disp.yaml"]
    assert {edge.label for edge in parent.inputs} == {"initial_structure"}
    assert {edge.label: edge.entry_id for edge in parent.outputs}["displacement_dataset"] == files[0].id
