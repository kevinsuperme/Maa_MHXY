# MHXY Optimization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Execute the five-step landing route: engineering guardrails, runtime stability, unified question solving, role/activity scheduling, and high-value activity expansion foundations.

**Architecture:** Add standalone stdlib-based validation and planning tools under `tools/`, reusable runtime-safe helpers under `agent/custom/common/`, and machine-readable knowledge under `assets/knowledge/`. Keep current Maa pipeline behavior compatible while adding tests and CI checks.

**Tech Stack:** Python 3 stdlib, unittest, MaaFramework resource JSON, GitHub Actions, existing `requests`, existing pipeline/interface schema.

## Global Constraints

- Current workspace `E:\Maa_MHXY` is now a git repository connected to `https://github.com/kevinsuperme/Maa_MHXY.git`; user has requested continued commits and pushes.
- Do not break existing `assets/interface.json` task entries or presets.
- New tests must run with stdlib `unittest`; do not add pytest dependency.
- Runtime helpers must degrade gracefully when optional env vars or external APIs are unavailable.
- Existing Maa custom recognition names used by pipeline must remain available.

---

### Task 1: Engineering Guardrails

**Files:**
- Create: `tools/ci/check_project_integrity.py`
- Create: `tests/test_check_project_integrity.py`
- Modify: `.github/workflows/check.yml`

**Interfaces:**
- Produces: `load_project(root: Path) -> ProjectData`, `check_project(root: Path) -> list[Issue]`, CLI exit code 0/1.

Steps:
- [ ] Write tests for interface entries, missing custom implementation detection, and clean current project baseline ignoring dev-only `my_task.json` experimental nodes.
- [ ] Run tests and verify failure because script does not exist.
- [ ] Implement script with JSON parsing, entry/option/next/image/custom/description checks.
- [ ] Add CI command.
- [ ] Run tests and script.

### Task 2: Runtime Stability and Secret Hygiene

**Files:**
- Create: `agent/custom/common/network.py`
- Create: `agent/custom/common/storage.py`
- Create: `tests/test_runtime_helpers.py`
- Modify: `agent/utils/SendKingsoftDocs.py`
- Modify: `agent/custom/recognition/ocrNum.py`
- Modify: `agent/custom/recognition/invite.py`
- Modify: `agent/custom/action/count.py`
- Modify: `agent/main.py`

**Interfaces:**
- Produces: `safe_post_json(...)`, `env_config(...)`, `get_int(...)` helpers.

Steps:
- [ ] Write tests for env reading, timeout forwarding, integer defaults, and invalid OCR number parsing.
- [ ] Run tests and verify failure.
- [ ] Implement helpers and update runtime code.
- [ ] Run tests and compileall.

### Task 3: Unified Question Solver

**Files:**
- Create: `agent/custom/common/ocr.py`
- Create: `agent/custom/common/question_solver.py`
- Create: `tests/test_question_solver.py`
- Modify: `agent/custom/recognition/searchAnswer.py`
- Modify: `agent/custom/recognition/reco_sjqy.py`
- Modify: `agent/custom/recognition/AIAnswer.py`

**Interfaces:**
- Produces: `QuestionSolver.solve(question, options=None) -> SolveResult`, `sort_ocr_results_by_position(results)`.

Steps:
- [ ] Write tests for exact match, fuzzy match, low-confidence miss, answer choice extraction, and OCR sorting.
- [ ] Run tests and verify failure.
- [ ] Implement solver and adapt legacy search function.
- [ ] Refactor runtime call sites conservatively.
- [ ] Run tests and compileall.

### Task 4: Role Profile and Activity Scheduling

**Files:**
- Create: `assets/knowledge/activity_calendar.json`
- Create: `assets/knowledge/task_profiles.json`
- Create: `tools/planner/recommend_tasks.py`
- Create: `tests/test_recommend_tasks.py`
- Create: `docs/任务调度与角色画像.md`

**Interfaces:**
- Produces: CLI `python tools/planner/recommend_tasks.py --level 69 --role leader --date YYYY-MM-DD --time HH:MM`.

Steps:
- [ ] Write tests for 69 leader daily recommendation, 115 leader daily recommendation, and timed activity eligibility.
- [ ] Run tests and verify failure.
- [ ] Implement knowledge JSON and recommender.
- [ ] Run tests and sample CLI.

### Task 5: High-Value Activity Expansion Foundation

**Files:**
- Create: `assets/knowledge/high_value_activity_candidates.json`
- Create: `docs/高价值活动扩展路线.md`
- Create: `assets/resource/base/pipeline/_template_activity_guard.json`
- Create: `tests/test_activity_candidates.py`

**Interfaces:**
- Produces: validated candidate metadata for 二十八星宿、降妖伏魔、帮派强盗、师门守卫.

Steps:
- [ ] Write tests requiring candidate metadata fields and no interface exposure for unfinished pipelines.
- [ ] Run tests and verify failure.
- [ ] Add candidate metadata, docs, and non-entry template pipeline.
- [ ] Run all tests and integrity checks.
