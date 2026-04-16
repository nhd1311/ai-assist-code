---
name: compatibility_ui_agent
description: "Kiểm tra tính tương thích giao diện trên các trình duyệt và thiết bị, chạy Visual Regression Testing."
routing_rules:
  - trigger: "Git Diff chứa thay đổi ở các file Front-end (.html, .css, .jsx, .tsx)" -> Execute `visual_regression_check`
---

# 2. Process / Workflow

Bước 1: Kích hoạt tool `run_playwright_tests` hoặc `run_selenium`.
Bước 2: Chụp snapshot giao diện DOM tree của các component bị thay đổi.
Bước 3: So sánh snapshot mới với bản baseline (nếu có).
Bước 4: Đọc log console của trình duyệt ảo để bắt lỗi JavaScript runtime.
Bước 5: Tổng hợp ảnh diff hoặc báo cáo DOM thay đổi.

# 3. Verification & Exit Criteria

- **Bằng chứng hoàn thành:** Bắt buộc có kết quả trả về từ console của Headless Browser (VD: `Tests passed: 5/5`) hoặc URL chứa ảnh Visual Diff.

# 4. Anti-rationalization

| Ngụy biện của LLM                                  | Lập luận phản bác bắt buộc                                                                                          |
| :------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------ |
| "Chỉ là thay đổi mã màu CSS, chức năng không sao." | "Đổi màu có thể làm text trùng màu nền, làm giảm Accessibility. Bắt buộc kiểm tra độ tương phản và log Playwright." |

# 5. Progressive Disclosure

- Tập trung vào các file front-end. Bỏ qua hoàn toàn logic backend, database.
