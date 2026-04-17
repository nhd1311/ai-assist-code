---
project:
  name: "Welosoft Demo Project"
  language: "python"
  framework: "fastapi"

squads:
  brain:
    name: "The Brain — Điều phối & Phân tích ngữ cảnh"
    agents: ["orchestrator_agent", "requirement_specialist"]
  technical:
    name: "Technical Testing Squad"
    agents: ["code_review_agent", "security_scout_agent", "performance_architect_agent"]
    parallel: true
  experience:
    name: "Experience & Business Squad"
    agents: ["functional_uat_agent", "compatibility_ui_agent"]
    parallel: true
  gatekeeper:
    name: "The Gatekeeper — Kiểm định chất lượng"
    agents: ["qa_reviewer_agent"]

enabled_agents:
  orchestrator_agent: true
  requirement_specialist: true
  code_review_agent: true
  security_scout_agent: true
  performance_architect_agent: true
  functional_uat_agent: true
  compatibility_ui_agent: true
  qa_reviewer_agent: true

thresholds:
  code_review: 7.0
  security: 8.0
  performance: 6.0
  functional_uat: 7.0
  compatibility_ui: 6.0
  overall: 7.0

ignore_paths:
  - "*.md"
  - "*.txt"
  - ".env*"
  - "requirements*.txt"
  - "package-lock.json"
  - "yarn.lock"
  - "__pycache__/*"
  - "*.pyc"
  - "node_modules/*"
  - ".git/*"
  - "migrations/*"

tools:
  linter:
    python: "flake8"
    javascript: "npx eslint"
  test_runner:
    python: "pytest --tb=short -q"
    javascript: "npm test"
  sast:
    command: "semgrep --config auto --json"
  playwright:
    command: "npx playwright test --reporter=json"
---

# Pipeline Configuration — Agentic CI/CD

Cấu hình pipeline cho hệ thống AI Code Review Gate. Chỉnh sửa phần YAML trong frontmatter (giữa hai dòng `---`) để thay đổi hành vi của hệ thống.

## Squads & Agents

Hệ thống gồm 4 squads chạy tuần tự:

1. **Brain** — Requirement Specialist phân tích spec, Orchestrator ra quyết định cuối
2. **Technical** — Code Review + Security Scout + Performance Architect (chạy song song)
3. **Experience** — Functional/UAT + Compatibility/UI (chạy song song)
4. **Gatekeeper** — QA Reviewer kiểm định chéo độc lập, có quyền phủ quyết

## Bật/tắt Agent

Đặt `false` để tắt agent không cần thiết. **Không tắt `qa_reviewer_agent`** — đây là Gatekeeper.

## Ngưỡng điểm (0–10)

| Agent | Ngưỡng mặc định | Ghi chú |
|---|---|---|
| security | 8.0 | Cao nhất — bảo mật ưu tiên |
| code_review | 7.0 | |
| functional_uat | 7.0 | |
| performance | 6.0 | |
| compatibility_ui | 6.0 | |
| overall | 7.0 | Trung bình tất cả agents |
