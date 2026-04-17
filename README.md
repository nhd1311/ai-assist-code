# Agentic CI/CD — AI Code Review Gate

Hệ thống kiểm duyệt mã nguồn tự động tích hợp vào Git, sử dụng **CrewAI multi-agent framework** với **Claude** (Anthropic) làm bộ não xử lý. Khi developer push code, hệ thống tự động kích hoạt 7 AI agents chuyên biệt để phân tích mã nguồn từ nhiều góc độ — và chỉ cho phép merge khi tất cả đều đạt yêu cầu.

## Tính năng chính

- **7 AI agents chuyên biệt** tổ chức thành 4 squads, mỗi agent một nhiệm vụ riêng
- **Anti-rationalization** — cơ chế chống AI ảo giác (hallucination) bằng bảng ngụy biện/phản bác
- **QA Reviewer (Gatekeeper)** — agent kiểm định chéo độc lập, có quyền phủ quyết toàn bộ kết quả
- **Evidence-based** — mọi kết luận Pass/Fail đều phải có bằng chứng (log, stdout, code trích dẫn)
- **Tích hợp Git hooks** — tự động chạy khi `git push`, chặn push nếu phát hiện lỗi
- **Config-driven** — thay đổi behavior agent qua file `.md`, không cần sửa code Python

## Kiến trúc hệ thống

```
                         git push
                            │
                     ┌──────┴──────┐
                     │  pre-push   │
                     │   hook      │
                     └──────┬──────┘
                            │
              ┌─────────────┴─────────────┐
              │     SQUAD 1: THE BRAIN    │
              │                           │
              │  Requirement Specialist   │
              │  (Trích xuất spec → JSON) │
              └─────────────┬─────────────┘
                            │
               business_rules.json + diff
                     ┌──────┴──────┐
          ┌──────────┤             ├──────────┐
          │          │             │          │
   ┌──────┴───────┐  │      ┌─────┴──────┐   │
   │   SQUAD 2    │  │      │  SQUAD 3   │   │
   │  TECHNICAL   │  │      │ EXPERIENCE │   │
   │              │  │      │            │   │
   │• Code Review │  │      │• Func/UAT  │   │
   │• Security    │  │      │• Compat/UI │   │
   │• Performance │  │      │            │   │
   └──────┬───────┘  │      └─────┬──────┘   │
          │          │            │           │
          └──────────┤            ├───────────┘
                     │  all reports│
              ┌──────┴────────────┴───┐
              │    SQUAD 4:           │
              │    THE GATEKEEPER     │
              │                       │
              │    QA Reviewer        │
              │    (Kiểm định chéo)   │
              └───────────┬───────────┘
                          │
                   QA_APPROVED / QA_REJECTED
                          │
              ┌───────────┴───────────┐
              │     Orchestrator      │
              │  Exit 0 (Merge) hoặc  │
              │  Exit 1 (Block)       │
              └───────────────────────┘
```

## Cấu trúc thư mục

```
agentic_cicd_project/
│
├── .env.example                     # Template biến môi trường
├── .gitignore
├── requirements.txt
├── main.py                          # Entry point (4 chế độ: hook/file/diff/pr)
│
├── config/                          # BỘ NÃO — Prompts & Rules
│   ├── skills/                      # Skill files (.md) cho từng agent
│   │   ├── claude.md                # Hiến pháp chung (tone, format, severity levels)
│   │   ├── orchestrator_skill.md    # Điều phối, phân phối task, quyết định Merge/Block
│   │   ├── requirement_specialist_skill.md  # Trích xuất spec → business_rules.json
│   │   ├── code_review_skill.md     # Chạy linter + test + đo coverage
│   │   ├── security_scout_skill.md  # Quét SAST, hardcoded secrets, OWASP
│   │   ├── performance_architect_skill.md   # Big O, N+1, bottleneck
│   │   ├── functional_uat_skill.md  # Đối chiếu code vs spec (Given-When-Then)
│   │   ├── compatibility_ui_skill.md  # Visual regression, Playwright
│   │   └── qa_reviewer_skill.md     # Thẩm phán độc lập — kiểm định chéo
│   │
│   ├── tasks/
│   │   └── pr_scan.yaml             # Định nghĩa tasks: description, depends_on, expected_output
│   │
│   ├── pipeline.md                # Squads, thresholds, enabled agents, tool config
│   └── specification.md             # Đặc tả hệ thống (input cho Requirement Specialist)
│
├── src/                             # ĐỘNG CƠ THỰC THI
│   ├── crew.py                      # Lắp ráp CrewAI: load skills → tạo Agent/Task → kickoff()
│   │
│   ├── tools/                       # Custom Tools cho agents
│   │   ├── github_tools.py          # GetPRDiffTool, CommentOnPRTool
│   │   ├── bash_runner.py           # BashRunnerTool (sandboxed, whitelist commands)
│   │   ├── file_reader.py           # FileReaderTool (chặn path traversal + binary)
│   │   ├── spec_tools.py            # FetchTicketTool (đọc spec/ticket)
│   │   └── evidence_tools.py        # RequestEvidenceTool (QA kiểm tra bằng chứng)
│   │
│   └── utils/
│       ├── file_helpers.py          # build_system_prompt() = claude.md + skill.md
│       ├── git_utils.py             # parse_push_refs, get_diff, get_changed_files
│       ├── reporter.py              # Rich terminal output (colors, panels, squad info)
│       └── logger.py                # Ghi log luồng suy nghĩ agent vào logs/
│
└── hooks/
    └── pre-push                     # Shell script cài vào .git/hooks/
```

## Cài đặt

### 1. Clone và tạo môi trường

```bash
git clone <repo-url>
cd agentic_cicd_project
bash install.sh
```

`install.sh` tự động thực hiện toàn bộ:

- Tạo virtual environment `.venv` và cài dependencies
- Tạo `.env` từ `.env.example`
- Cài git pre-push hook

### 2. Điền API Key

Mở `.env` vừa được tạo và điền key:

```
LLM_MODEL=anthropic/claude-sonnet-4-6
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Hoặc dùng Gemini:
# LLM_MODEL=gemini/gemini-2.0-flash
# GEMINI_API_KEY=your-gemini-key
```

### 3. Thêm đặc tả và pipeline vào dự án cần review

Đặt 2 file này vào **thư mục gốc** của dự án cần kiểm duyệt:

```
myproject/
├── specification.md   ← mô tả yêu cầu nghiệp vụ
├── pipeline.md        ← cấu hình agents và ngưỡng điểm
└── src/
```

Tham khảo mẫu tại `config/specification.md` và `config/pipeline.md`.

## Cách sử dụng

### Tự động qua Git Hook

Sau khi cài hook, mỗi lần `git push` sẽ tự động kích hoạt review:

```bash
git push origin feature/my-branch
# → AI Code Review Gate chạy tự động
# → PASS: push tiếp tục lên remote
# → FAIL: push bị chặn, hiển thị lỗi cần sửa
```

### Chạy thủ công

```bash
# Review một file cụ thể
python main.py --file src/auth.py

# Review từ file diff/patch
python main.py --diff changes.patch

# Review từ GitHub Pull Request
python main.py --pr 42

# Bật debug mode
python main.py --file src/auth.py --debug
```

## 4 Squads — 7 Agents

### Squad 1: The Brain (Điều phối)

| Agent                      | Nhiệm vụ                                                                                                                  |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| **Requirement Specialist** | Đọc đặc tả, trích xuất thành `business_rules.json` (Given-When-Then). Nếu spec mơ hồ → đánh dấu AMBIGUOUS, không tự đoán. |
| **Orchestrator**           | Phân phối tasks, thu thập kết quả, ra quyết định Merge/Block. Bắt buộc chờ QA Reviewer trước khi merge.                   |

### Squad 2: Technical Testing

| Agent                     | Nhiệm vụ                                                                                |
| ------------------------- | --------------------------------------------------------------------------------------- |
| **Code Review**           | Chạy linter + test runner thực tế. Pass chỉ hợp lệ nếu có stdout chứa "X tests passed". |
| **Security Scout**        | Quét SAST, tìm hardcoded secrets, ánh xạ OWASP/CWE. Mọi secret lộ = CRITICAL.           |
| **Performance Architect** | Phân tích Big O, N+1 query, vòng lặp nguy hiểm. Không giả định quy mô dữ liệu.          |

### Squad 3: Experience & Business

| Agent                  | Nhiệm vụ                                                                                               |
| ---------------------- | ------------------------------------------------------------------------------------------------------ |
| **Functional & UAT**   | Đối chiếu code vs spec từng RULE_ID. Bắt buộc dry-run mô phỏng, không chấp nhận "tên hàm đúng = Pass". |
| **Compatibility & UI** | Visual regression qua Playwright. Kiểm tra DOM, console errors, accessibility.                         |

### Squad 4: The Gatekeeper

| Agent           | Nhiệm vụ                                                                                                                                        |
| --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| **QA Reviewer** | Thẩm phán độc lập. Kiểm định chéo, kiểm tra bằng chứng, quyền phủ quyết (1 Fail = toàn bộ Fail). Không phải thư ký tóm tắt — là KIỂM TOÁN VIÊN. |

## Cơ chế Anti-Rationalization

Mỗi agent có bảng **"Ngụy biện / Phản bác"** trong skill file để ngăn AI tự biện minh:

| Ngụy biện                                       | Phản bác                                                          |
| ----------------------------------------------- | ----------------------------------------------------------------- |
| "Code đổi tên biến, chắc an toàn, Pass luôn"    | Mọi thay đổi đều phải chạy test. Pass chỉ hợp lệ khi có stdout.   |
| "Semgrep báo lỗi nhưng thư viện đã tự sanitize" | Không override SAST tool trừ khi có `// nosec` được giải thích.   |
| "Hàm tên đúng nghiệp vụ, Pass Rule đó"          | Tên hàm ≠ logic. Bắt buộc dry-run: Input → Output → So sánh spec. |
| "Các agent khác đã Pass, bỏ qua QA cho nhanh"   | Không có QA_APPROVED → Orchestrator KHÔNG được merge.             |

## Cấu hình nâng cao

### Ngưỡng điểm (`config/pipeline.md`)

```yaml
thresholds:
  code_review: 7.0
  security: 8.0 # Bảo mật yêu cầu cao nhất
  performance: 6.0
  functional_uat: 7.0
  compatibility_ui: 6.0
  overall: 7.0
```

### Bật/tắt agents

```yaml
enabled_agents:
  compatibility_ui_agent: false # Tắt nếu project không có frontend
```

### Đổi model

Sửa `.env`:

```
CLAUDE_MODEL=claude-opus-4-6     # Mạnh nhất, chậm hơn
CLAUDE_MODEL=claude-sonnet-4-6   # Cân bằng (mặc định)
CLAUDE_MODEL=claude-haiku-4-5    # Nhanh nhất, rẻ nhất
```

### Thêm agent mới

1. Tạo file `config/skills/new_agent_skill.md` (theo template skill hiện có)
2. Thêm entry vào `config/tasks/pr_scan.yaml`
3. Thêm agent key vào `config/pipeline.md` → `enabled_agents`
4. (Optional) Thêm tools mới vào `src/tools/` nếu cần

**Không cần sửa code Python** — chỉ cần sửa config files.

## Tech Stack

| Component       | Technology            |
| --------------- | --------------------- |
| AI Framework    | CrewAI                |
| LLM             | Claude (Anthropic)    |
| Language        | Python 3.10+          |
| Git Integration | Git Hooks (pre-push)  |
| GitHub API      | PyGithub              |
| Terminal UI     | Rich                  |
| SAST            | Semgrep (optional)    |
| Visual Testing  | Playwright (optional) |
