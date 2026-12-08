from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import tcase  # noqa: E402


def test_gold_suite_passes() -> None:
    assert tcase.cmd_validate([ROOT / "cases/orders"]) == 0


def test_gold_ids_from_eval() -> None:
    suite = tcase.load_yaml(ROOT / "cases/orders/suite.yaml")
    ids = {c["id"] for c in suite["cases"]}
    required = {
        "API-ORDER-CREATE-001",
        "API-ORDER-CREATE-011",
        "API-ORDER-CREATE-020",
        "API-ORDER-CREATE-030",
        "API-ORDER-CREATE-040",
        "API-ORDER-CREATE-050",
        "API-ORDER-CREATE-060",
        "API-ORDER-LIST-010",
        "API-ORDER-PAY-010",
        "ASY-PAY-CALLBACK-010",
        "FUN-CHECKOUT-MAIN-001",
    }
    assert required <= ids
    journey = next(c for c in suite["cases"] if c["id"] == "FUN-CHECKOUT-MAIN-001")
    assert "API-ORDER-CREATE-001" in journey["covered_by_api"]


def test_forbidden_oracle_fails() -> None:
    errors = tcase.validate_suite(
        ROOT / "testops/examples/bad/expected-success.yaml",
        tcase.load_schema(tcase.SCHEMA_CASE),
        tcase.load_schema(tcase.SCHEMA_COV),
        tcase.load_yaml(tcase.FORBIDDEN),
    )
    blob = "\n".join(errors)
    assert "禁止预期" in blob
    assert "禁止前置" in blob


def test_mixed_layer_fails() -> None:
    errors = tcase.validate_suite(
        ROOT / "testops/examples/bad/mixed-layer.yaml",
        tcase.load_schema(tcase.SCHEMA_CASE),
        tcase.load_schema(tcase.SCHEMA_COV),
        tcase.load_yaml(tcase.FORBIDDEN),
    )
    assert any("混入浏览器" in e for e in errors)


def test_matrix_mismatch_fails() -> None:
    errors = tcase.validate_suite(
        ROOT / "testops/examples/bad/mismatch/suite.yaml",
        tcase.load_schema(tcase.SCHEMA_CASE),
        tcase.load_schema(tcase.SCHEMA_COV),
        tcase.load_yaml(tcase.FORBIDDEN),
    )
    blob = "\n".join(errors)
    assert "API-ORDER-CREATE-001" in blob
    assert "API-ORDER-CREATE-777" in blob


def test_export_xlsx_keeps_p_priority(tmp_path: Path) -> None:
    dest = tmp_path / "cases.xlsx"
    tcase.cmd_export_xlsx([ROOT / "cases/orders"], dest, allow_draft=False)
    from openpyxl import load_workbook

    wb = load_workbook(dest)
    ws = wb.active
    headers = [c.value for c in ws[1]]
    for col in ("所属模块", "前置条件", "步骤", "预期", "优先级", "用例编号"):
        assert col in headers
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    assert any("FUN-CHECKOUT-MAIN-001" in (r[0] or "") for r in rows)
    pri_idx = headers.index("优先级")
    assert {r[pri_idx] for r in rows} <= {"P0", "P1", "P2", "P3"}


def test_export_csv_excel_columns(tmp_path: Path) -> None:
    dest = tmp_path / "zentao.csv"
    tcase.cmd_export_csv([ROOT / "cases/orders"], dest, allow_draft=False)
    text = dest.read_text(encoding="utf-8-sig")
    header = text.splitlines()[0]
    for col in ("所属模块", "前置条件", "步骤", "预期", "优先级", "用例编号"):
        assert col in header
    assert "API-ORDER-CREATE-011" in text
    assert "STOCK_NOT_ENOUGH" in text


def test_reject_compile_draft() -> None:
    items = tcase.load_cases([ROOT / "testops/examples/bad/expected-success.yaml"])
    try:
        tcase.require_approved(items, allow_draft=False)
    except SystemExit as exc:
        assert "拒绝编译" in str(exc)
    else:
        raise AssertionError("draft suite must not compile")


def test_reject_agent_self_approve() -> None:
    items = tcase.load_cases([ROOT / "testops/examples/bad/agent-approved.yaml"])
    try:
        tcase.require_approved(items, allow_draft=False)
    except SystemExit as exc:
        assert "confirmed_by" in str(exc)
    else:
        raise AssertionError("agent-approved suite must not compile")


def test_gold_is_human_confirmed() -> None:
    suite = tcase.load_yaml(ROOT / "cases/orders/suite.yaml")
    assert tcase.is_human_approved(suite)


def test_export_refuses_tests_dir(tmp_path: Path) -> None:
    dest = ROOT / "tests" / "generated" / "should-not-land.csv"
    try:
        tcase.cmd_export_csv([ROOT / "cases/orders"], dest, allow_draft=False)
    except SystemExit as exc:
        assert ".export" in str(exc)
    else:
        raise AssertionError("export into tests/ must be refused")
    assert not dest.exists()


def test_promote_after_export(tmp_path: Path) -> None:
    src = tmp_path / "api.http"
    src.write_text("# stub\n", encoding="utf-8")
    dest = tmp_path / "http" / "api.http"
    tcase.cmd_promote(src, dest)
    assert dest.read_text(encoding="utf-8") == "# stub\n"
