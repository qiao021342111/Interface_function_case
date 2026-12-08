#!/usr/bin/env python3
"""Validate and compile internal YAML test cases."""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_CASE = ROOT / "testops/schemas/case.schema.json"
SCHEMA_COV = ROOT / "testops/schemas/coverage.schema.json"
FORBIDDEN = ROOT / "testops/checklists/forbidden.yaml"

API_CLICK_RE = re.compile(r"打开浏览器|点击|css selector|data-testid", re.I)
FUN_SCHEMA_RE = re.compile(r"schema|字段类型|必填校验|content-type", re.I)
FUN_INVENTED_RE = re.compile(
    r"status\s*=\s*[a-z][a-z0-9_]+"
    r"|booked_success|pending_pay|book_failed"
    r"|\[(ui|consistency|invariant|no_side_effect)\]",
    re.I,
)
ID_RE = re.compile(r"^(API|FUN|ASY)-[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[0-9]{3}$")

ZENTAO_PRIORITY = {"P0": "1", "P1": "2", "P2": "3", "P3": "4"}
LAYER_ZH = {"api": "接口", "functional": "功能", "async": "异步"}
CSV_HEADERS = [
    "用例编号",
    "用例标题",
    "所属模块",
    "用例类型",
    "优先级",
    "前置条件",
    "步骤",
    "预期",
    "关键词",
    "需求追溯",
    "接口或旅程",
]
XLSX_HEADERS = [
    "用例编号",
    "用例标题",
    "所属模块",
    "优先级",
    "前置条件",
    "步骤",
    "预期",
]


def load_yaml(path: Path) -> Any:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_schema(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def norm(text: str) -> str:
    return re.sub(r"\s+", "", str(text)).lower()


def flatten_step(step: Any) -> str:
    if isinstance(step, str):
        return step
    action = step.get("action", "")
    req = step.get("request") or {}
    extra = []
    if req.get("method") and req.get("path"):
        extra.append(f"{req['method']} {req['path']}")
    return action if not extra else f"{action}（{' '.join(extra)}）"


def flatten_oracle(oracle: dict, *, include_type: bool = False) -> str:
    expect = str(oracle.get("expect") or "").strip()
    if include_type:
        return f"[{oracle.get('type')}] {expect}"
    return expect


def numbered(lines: list[str]) -> str:
    return "\n".join(f"{i}. {line}" for i, line in enumerate(lines, 1))


def case_to_row(case: dict, *, zentao_priority: bool, include_oracle_type: bool) -> dict:
    pri = case.get("priority", "")
    if zentao_priority:
        pri = ZENTAO_PRIORITY.get(pri, "3")
    return {
        "用例编号": case["id"],
        "用例标题": case["title"],
        "所属模块": case.get("module", ""),
        "用例类型": LAYER_ZH.get(case.get("layer"), case.get("layer")),
        "优先级": pri,
        "前置条件": numbered(case.get("preconditions") or []),
        "步骤": numbered(flatten_step(s) for s in case.get("steps") or []),
        "预期": numbered(
            flatten_oracle(o, include_type=include_oracle_type)
            for o in case.get("oracles") or []
        ),
        "关键词": ",".join(case.get("tags") or []),
        "需求追溯": (case.get("trace") or {}).get("requirement", ""),
        "接口或旅程": case.get("object")
        or case.get("journey")
        or (case.get("trace") or {}).get("openapi", ""),
    }


def iter_suite_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_file() and p.suffix in {".yaml", ".yml"} and p.name != "coverage.yaml":
            files.append(p)
        elif p.is_dir():
            files.extend(
                sorted(
                    x
                    for x in p.rglob("*.yaml")
                    if x.name != "coverage.yaml" and ".export" not in x.parts
                )
            )
    return files


def coverage_for(suite_path: Path) -> Path | None:
    sibling = suite_path.parent / "coverage.yaml"
    return sibling if sibling.exists() else None


def forbidden_hits(kind: str, text: str, table: dict) -> bool:
    return norm(text) in {norm(x) for x in table.get(kind, [])}


def validate_suite(path: Path, case_schema: dict, cov_schema: dict, forbidden: dict) -> list[str]:
    errors: list[str] = []
    data = load_yaml(path)
    if not isinstance(data, dict) or "cases" not in data:
        return [f"{path}: 不是 suite（缺少 cases）"]

    for err in Draft202012Validator(case_schema).iter_errors(data):
        loc = ".".join(str(x) for x in err.path) or "$"
        errors.append(f"{path}: schema {loc}: {err.message}")

    for i, case in enumerate(data.get("cases") or []):
        cid = case.get("id", f"#{i}")
        prefix = f"{path}::{cid}"
        if case.get("id") and not ID_RE.match(str(case["id"])):
            errors.append(f"{prefix}: id 不符合 API|FUN|ASY-...-NNN")
        for pre in case.get("preconditions") or []:
            if forbidden_hits("preconditions", pre, forbidden):
                errors.append(f"{prefix}: 禁止前置「{pre}」")
        for oracle in case.get("oracles") or []:
            expect = oracle.get("expect", "")
            if forbidden_hits("oracles", expect, forbidden):
                errors.append(f"{prefix}: 禁止预期「{expect}」")
        if case.get("layer") == "api":
            blob = " ".join(flatten_step(s) for s in case.get("steps") or [])
            if API_CLICK_RE.search(blob):
                errors.append(f"{prefix}: 接口用例混入浏览器/点击步骤")
        if case.get("layer") == "functional":
            blob = " ".join(flatten_oracle(o) for o in case.get("oracles") or [])
            if FUN_SCHEMA_RE.search(blob) and "consistency" not in blob:
                errors.append(f"{prefix}: 功能用例用 schema/字段类型当预期")
            covered = case.get("covered_by_api") or []
            has_openapi = bool((case.get("trace") or {}).get("openapi"))
            if not covered and not has_openapi and FUN_INVENTED_RE.search(blob):
                errors.append(
                    f"{prefix}: 无契约的功能预期含英文状态码或类型标签，属臆造"
                )

    cov_path = coverage_for(path)
    if cov_path is None:
        errors.append(f"{path}: 同目录缺少 coverage.yaml")
        return errors

    cov = load_yaml(cov_path)
    for err in Draft202012Validator(cov_schema).iter_errors(cov):
        loc = ".".join(str(x) for x in err.path) or "$"
        errors.append(f"{cov_path}: schema {loc}: {err.message}")

    suite_ids = {c.get("id") for c in data.get("cases") or []}
    test_ids = {
        cell.get("case_id")
        for cell in cov.get("cells") or []
        if cell.get("decision") == "test"
    }
    for missing in sorted(test_ids - suite_ids):
        errors.append(f"{cov_path}: 矩阵 test 指向不存在的 {missing}")
    for extra in sorted(suite_ids - test_ids):
        errors.append(f"{path}: 用例 {extra} 未出现在覆盖矩阵的 test 格子")
    return errors


def cmd_validate(paths: list[Path]) -> int:
    case_schema = load_schema(SCHEMA_CASE)
    cov_schema = load_schema(SCHEMA_COV)
    forbidden = load_yaml(FORBIDDEN)
    errors: list[str] = []
    files = iter_suite_files(paths)
    if not files:
        print("没有找到 suite YAML", file=sys.stderr)
        return 2
    for f in files:
        errors.extend(validate_suite(f, case_schema, cov_schema, forbidden))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"FAIL {len(errors)} issue(s)", file=sys.stderr)
        return 1
    print(f"OK {len(files)} suite(s)")
    return 0


def load_cases(paths: list[Path]) -> list[tuple[Path, dict, dict]]:
    out = []
    for f in iter_suite_files(paths):
        suite = load_yaml(f)
        for case in suite.get("cases") or []:
            out.append((f, suite, case))
    return out


def is_human_approved(suite: dict) -> bool:
    review = suite.get("review") or {}
    return review.get("status") == "approved" and review.get("confirmed_by") == "human"


def require_approved(items: list[tuple[Path, dict, dict]], allow_draft: bool) -> None:
    if allow_draft:
        print("WARN: --allow-draft，正在编译未批准用例", file=sys.stderr)
        return
    bad = []
    seen = set()
    for path, suite, _ in items:
        if path in seen:
            continue
        seen.add(path)
        review = suite.get("review") or {}
        st = review.get("status")
        who = review.get("confirmed_by")
        if st != "approved":
            bad.append(f"{path}: review.status={st!r}，拒绝编译（需要人确认通过）")
        elif who != "human":
            bad.append(
                f"{path}: review.confirmed_by={who!r}，拒绝编译（Agent 建议通过不算，必须人确认）"
            )
    if bad:
        raise SystemExit("\n".join(bad) + "\n需要人用自然语言确认后导出，或显式 --allow-draft")


def refuse_tests_dest(dest: Path) -> None:
    dest_res = dest.resolve()
    tests_root = (ROOT / "tests").resolve()
    try:
        dest_res.relative_to(tests_root)
    except ValueError:
        return
    raise SystemExit(
        f"导出不能写入 {dest}。生成物只进 .export/；人同意入库后再用 promote"
    )


def cmd_export_csv(paths: list[Path], dest: Path, allow_draft: bool) -> None:
    refuse_tests_dest(dest)
    items = load_cases(paths)
    require_approved(items, allow_draft)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for _, _, case in items:
            writer.writerow(case_to_row(case, zentao_priority=True, include_oracle_type=False))
    print(f"wrote {dest} ({len(items)} rows)")


def cmd_export_xlsx(paths: list[Path], dest: Path, allow_draft: bool) -> None:
    """Human-review Excel. Priority stays P0–P3. Allowed as a draft for QA to read."""
    refuse_tests_dest(dest)
    items = load_cases(paths)
    require_approved(items, allow_draft)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter
    except ImportError as exc:
        raise SystemExit("需要 openpyxl：pip install openpyxl") from exc

    dest.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "功能用例"
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    wrap = Alignment(vertical="top", wrap_text=True)
    thin = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )
    p_fills = {
        "P0": PatternFill("solid", fgColor="F4CCCC"),
        "P1": PatternFill("solid", fgColor="FCE4D6"),
        "P2": PatternFill("solid", fgColor="FFF2CC"),
        "P3": PatternFill("solid", fgColor="E2EFDA"),
    }
    widths = {
        "用例编号": 14,
        "用例标题": 42,
        "所属模块": 20,
        "优先级": 10,
        "前置条件": 40,
        "步骤": 36,
        "预期": 52,
    }

    ws.append(list(XLSX_HEADERS))
    for col, name in enumerate(XLSX_HEADERS, 1):
        cell = ws.cell(1, col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin
        ws.column_dimensions[get_column_letter(col)].width = widths.get(name, 16)

    for _, _, case in items:
        row = case_to_row(case, zentao_priority=False, include_oracle_type=False)
        ws.append([row[h] for h in XLSX_HEADERS])
        r = ws.max_row
        for col in range(1, len(XLSX_HEADERS) + 1):
            cell = ws.cell(r, col)
            cell.alignment = wrap
            cell.border = thin
        pri_cell = ws.cell(r, XLSX_HEADERS.index("优先级") + 1)
        fill = p_fills.get(str(pri_cell.value))
        if fill:
            pri_cell.fill = fill
        ws.row_dimensions[r].height = 72

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    wb.save(dest)
    print(f"wrote {dest} ({len(items)} rows)")


def first_request(case: dict) -> dict:
    for step in case.get("steps") or []:
        if isinstance(step, dict) and step.get("request"):
            return step["request"]
    return {}


def cmd_export_http(paths: list[Path], dest: Path, allow_draft: bool) -> None:
    refuse_tests_dest(dest)
    items = [
        x
        for x in load_cases(paths)
        if x[2].get("layer") in {"api", "async"}
    ]
    require_approved(items, allow_draft)
    dest.parent.mkdir(parents=True, exist_ok=True)
    chunks = ["# generated from YAML cases — do not treat as source of truth", ""]
    for _, _, case in items:
        req = first_request(case)
        method = req.get("method", "GET")
        path = req.get("path", "/")
        chunks.append(f"### {case['id']} {case['title']}")
        chunks.append(f"# @name {case['id']}")
        for oracle in case.get("oracles") or []:
            chunks.append(f"# oracle {oracle['type']}: {oracle['expect']}")
        chunks.append(f"{method} {{{{baseUrl}}}}{path}")
        if req.get("auth") not in {None, "none"}:
            chunks.append("Authorization: Bearer {{token}}")
        if method in {"POST", "PUT", "PATCH"}:
            chunks.append("Content-Type: application/json")
            chunks.append("")
            chunks.append("{}")
        chunks.append("")
    dest.write_text("\n".join(chunks), encoding="utf-8")
    print(f"wrote {dest}")


def cmd_export_postman(paths: list[Path], dest: Path, allow_draft: bool) -> None:
    refuse_tests_dest(dest)
    items = [
        x
        for x in load_cases(paths)
        if x[2].get("layer") in {"api", "async"}
    ]
    require_approved(items, allow_draft)
    dest.parent.mkdir(parents=True, exist_ok=True)
    collection = {
        "info": {
            "name": "internal-cases",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
            "description": "Generated from YAML. YAML remains the source of truth.",
        },
        "item": [],
        "variable": [
            {"key": "baseUrl", "value": "https://api.example.internal"},
            {"key": "token", "value": ""},
        ],
    }
    for _, _, case in items:
        req = first_request(case)
        method = req.get("method", "GET")
        path = req.get("path", "/")
        headers = []
        if req.get("auth") not in {None, "none"}:
            headers.append({"key": "Authorization", "value": "Bearer {{token}}"})
        if method in {"POST", "PUT", "PATCH"}:
            headers.append({"key": "Content-Type", "value": "application/json"})
        desc = numbered(flatten_oracle(o) for o in case.get("oracles") or [])
        collection["item"].append(
            {
                "name": f"{case['id']} {case['title']}",
                "request": {
                    "method": method,
                    "header": headers,
                    "url": "{{baseUrl}}" + path,
                    "description": desc,
                    "body": {"mode": "raw", "raw": "{}"}
                    if method in {"POST", "PUT", "PATCH"}
                    else None,
                },
            }
        )
        if collection["item"][-1]["request"]["body"] is None:
            del collection["item"][-1]["request"]["body"]
    dest.write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {dest}")


def py_name(case_id: str) -> str:
    return "test_" + case_id.lower().replace("-", "_")


def cmd_export_pytest(paths: list[Path], dest: Path, allow_draft: bool) -> None:
    refuse_tests_dest(dest)
    items = [
        x
        for x in load_cases(paths)
        if x[2].get("layer") in {"api", "async"}
    ]
    require_approved(items, allow_draft)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "__init__.py").write_text("", encoding="utf-8")
    lines = [
        '"""Generated pytest stubs. Fill client and assertions; do not edit YAML here."""',
        "from __future__ import annotations",
        "",
        "import os",
        "",
        "import pytest",
        "",
        "BASE_URL = os.environ.get('API_BASE_URL', 'https://api.example.internal')",
        "",
        "",
        "@pytest.fixture",
        "def client():",
        "    pytest.skip('wire HTTP client (httpx) against API_BASE_URL')",
        "",
    ]
    for _, _, case in items:
        lines.append("")
        lines.append(f"def {py_name(case['id'])}(client):")
        lines.append(f'    """{case["title"]}"""')
        req = first_request(case)
        lines.append(f"    # {req.get('method', 'GET')} {req.get('path', '/')}")
        for oracle in case.get("oracles") or []:
            lines.append(f"    # oracle[{oracle['type']}]: {oracle['expect']}")
        lines.append("    pytest.skip('stub generated from YAML; implement oracles')")
        lines.append("")
    out = dest / "test_generated_api.py"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")


def cmd_export_playwright(paths: list[Path], dest: Path, allow_draft: bool) -> None:
    refuse_tests_dest(dest)
    items = [x for x in load_cases(paths) if x[2].get("layer") == "functional"]
    require_approved(items, allow_draft)
    dest.mkdir(parents=True, exist_ok=True)
    lines = [
        "import { test, expect } from '@playwright/test';",
        "",
        "// Generated stubs. Do not invent selectors here; add locators in a follow-up.",
        "",
    ]
    for _, _, case in items:
        lines.append(f"test('{case['id']} {case['title']}', async ({{ page }}) => {{")
        lines.append("  test.skip(true, 'locator not bound; YAML remains source of truth');")
        for step in case.get("steps") or []:
            action = flatten_step(step).replace("'", "\\'")
            lines.append(f"  await test.step('{action}', async () => {{}});")
        for oracle in case.get("oracles") or []:
            exp = str(oracle["expect"]).replace("'", "\\'")
            lines.append(f"  // oracle[{oracle['type']}]: {exp}")
        lines.append("  expect(true).toBeTruthy();")
        lines.append("});")
        lines.append("")
    out = dest / "generated.spec.ts"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")


def cmd_promote(src: Path, dest: Path) -> None:
    src_res = src if src.is_absolute() else ROOT / src
    dest_res = dest if dest.is_absolute() else ROOT / dest
    if not src_res.exists():
        raise SystemExit(f"没有可入库的导出物: {src_res}")
    dest_res.parent.mkdir(parents=True, exist_ok=True)
    if src_res.is_dir():
        if dest_res.exists():
            shutil.rmtree(dest_res)
        shutil.copytree(src_res, dest_res)
    else:
        shutil.copy2(src_res, dest_res)
    print(f"promoted {src_res} -> {dest_res}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Validate and compile YAML test cases")
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="schema + 禁止词 + 矩阵对齐")
    v.add_argument("paths", nargs="*", type=Path, default=[ROOT / "cases"])
    csvp = sub.add_parser("export-csv", help="禅道 CSV（优先级映射为 1–4）")
    xlsxp = sub.add_parser("export-xlsx", help="给人评审的 Excel（优先级保持 P0–P3）")
    http = sub.add_parser("export-http", help="httpyac .http")
    pm = sub.add_parser("export-postman", help="Postman/Apifox v2.1")
    py = sub.add_parser("export-pytest", help="pytest 骨架")
    pw = sub.add_parser("export-playwright", help="Playwright 骨架")
    for sp, default in [
        (csvp, ROOT / ".export/zentao.csv"),
        (xlsxp, ROOT / ".export/cases.xlsx"),
        (http, ROOT / ".export/api.http"),
        (pm, ROOT / ".export/postman.json"),
        (py, ROOT / ".export/pytest"),
        (pw, ROOT / ".export/playwright"),
    ]:
        sp.add_argument("paths", nargs="*", type=Path, default=[ROOT / "cases"])
        sp.add_argument("-o", "--output", type=Path, default=default)
        sp.add_argument("--allow-draft", action="store_true")
    promo = sub.add_parser("promote", help="人同意后把 .export/ 同步进 tests/")
    promo.add_argument("--src", type=Path, required=True)
    promo.add_argument("--dest", type=Path, required=True)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "promote":
        cmd_promote(args.src, args.dest)
        return 0
    paths = [p if p.is_absolute() else ROOT / p for p in args.paths]
    if args.cmd == "validate":
        return cmd_validate(paths)
    allow = getattr(args, "allow_draft", False)
    out: Path = args.output if args.output.is_absolute() else ROOT / args.output
    if args.cmd == "export-csv":
        cmd_export_csv(paths, out, allow)
    elif args.cmd == "export-xlsx":
        cmd_export_xlsx(paths, out, allow)
    elif args.cmd == "export-http":
        cmd_export_http(paths, out, allow)
    elif args.cmd == "export-postman":
        cmd_export_postman(paths, out, allow)
    elif args.cmd == "export-pytest":
        cmd_export_pytest(paths, out, allow)
    elif args.cmd == "export-playwright":
        cmd_export_playwright(paths, out, allow)
    return 0


if __name__ == "__main__":
    sys.exit(main())
