# Kế hoạch hoàn thiện bài nộp URS

Ngày lập: 05/12/2026. Nguồn: đề `IS_Assignment_2026.pdf` (8 trang) và trạng thái repo tại commit `cecd63b`.

Codex làm những việc kỹ thuật. Những việc cần danh tính và đóng góp thật của từng thành viên thì nhóm phải tự làm. Codex **không được** bịa tên, MSSV, số giờ, commit hay nội dung đóng góp.

---

## 1. Hiện trạng so với đề

| Hạng mục của đề | Trạng thái | Việc còn lại |
|---|---|---|
| Task 1: threat model ≥ 8 mối đe dọa và DFD | Xong | Không có |
| Task 2: ma trận phân quyền và giải thích ≤ 2 trang | Xong | Codex kiểm tra lại độ dài (C5) |
| Task 3: cài đặt kiểm soát và audit events | Xong | Không có |
| Task 4: T01–T20 và các test bổ sung | **T18, T19 mới đạt một phần** | C1, C2, C3 |
| Task 5: ≥ 3 rủi ro còn lại | Xong (6 rủi ro) | Không có |
| report.pdf dài 5–10 trang, đủ các mục | Còn thiếu thông tin nhóm và mục đóng góp cá nhân | C5 và H1 |
| contribution/member-a/b/c.pdf | **Chưa có** | H3 và C6 |
| demo-video-link.txt | **PENDING** | H5 |
| Đặt tên `ClassID_GroupID_StudentID` và đúng cấu trúc thư mục | Chưa làm | C7 |
| Lịch sử commit cho thấy đóng góp của cả 3 thành viên | **Toàn bộ 12 commit do một tác giả** | H2 |

---

## 2. Danh sách việc

### Việc Codex làm (brief nằm trong `docs/plan/codex-tasks/`)

| ID | Việc | Phụ thuộc | Đầu ra | Kiểm tra |
|---|---|---|---|---|
| **C1** ✅ | Test T18 đúng kịch bản: chuỗi SQL injection thật ở form đăng nhập và ô tìm kiếm | Không có | `tests/test_assignment_literal.py` | pytest qua Docker. Claude đã sửa payload và chạy kiểm tra |
| **C2** ✅ | Test T19 đúng kịch bản: `<script>` và `onerror` được lưu rồi hiển thị, không thực thi trong trình duyệt | Không có (chạy chung với C1) | Cùng file với C1 | pytest browser qua Docker. Đã chạy kiểm tra |
| **C3** ✅ | Chạy hồi quy toàn bộ trên Docker và thu bằng chứng (console, JUnit, ảnh T18/T19). Claude chạy phần Docker | C1, C2 | `evidence/final/2026-12-05/` | 158/158 pass |
| **C4** ✅ | Đồng bộ tài liệu: đổi T18/T19 từ "Partial" sang "Verified" ở mọi nơi | C3 | Các file trong `docs/`, `evidence/evidence-index.md` | Claude đã review diff |
| **C5** ✅ | Report: đọc thông tin nhóm từ `submission/team.json`, thêm mục "Individual contribution summary", build lại PDF, kiểm tra 5–10 trang | C4 | `scripts/build_report.py`, `docs/report.md`, `report.pdf` | Đếm trang, kiểm tra đủ các mục |
| **C6** ✅ | Công cụ chuyển `contribution/member-*.md` (do thành viên viết) sang PDF, kèm phụ lục commit lấy từ `git log` | Không có | `scripts/build_contributions.py` | Từ chối build nếu còn chữ "Pending" |
| **C7** ✅ | Đóng gói bài nộp chính thức theo cấu trúc của đề, kèm preflight check | C5, C6 | `scripts/build_submission.py` | Preflight chặn nếu thiếu file hoặc còn PENDING |
| **C8** ✅ | Kịch bản demo: thêm T18/T19 đúng kịch bản và phần phát biểu của từng thành viên, giữ tổng ≤ 8 phút | C4 | `docs/demo-script.md` | Tổng thời gian ≤ 8:00 |
| **C9** ✅ | Rà soát độc lập (chỉ đọc) toàn bộ bài so với checklist của đề | Tất cả | `docs/plan/review-report.md` | Mỗi mục được đánh PASS hoặc FAIL kèm bằng chứng |

### Việc nhóm phải tự làm (Codex không làm được)

| ID | Việc | Ai làm | Hạn |
|---|---|---|---|
| **H1** | Điền `submission/team.json`: ClassID, GroupID, tên và MSSV của A, B, C | Cả nhóm | Trước C5 |
| **H2** | Mỗi thành viên commit phần mình phụ trách bằng **tài khoản GitHub của chính mình** (ví dụ A sửa threat model, C commit bằng chứng test). Không sửa lịch sử commit cũ | Từng người | Trước khi nộp |
| **H3** | Mỗi người tự viết `contribution/member-{a,b,c}.md` theo template: việc đã làm, commit, quyết định kỹ thuật, vấn đề đã giải quyết, số giờ, đóng góp của 2 người còn lại | Từng người | Trước C6 |
| **H4** | Cả 3 người đọc toàn bộ bài nộp. Đề yêu cầu mọi thành viên review và có thể bị hỏi vấn đáp | Cả nhóm | Sau C9 |
| **H5** | Quay video ≤ 8 phút theo `docs/demo-script.md`, tải lên, mở quyền xem, dán link vào `demo-video-link.txt` | Cả nhóm | Sau C8 |
| **H6** | Chạy `build_submission.py` với tên chính thức rồi nộp file ZIP hoặc link | Một người | Cuối cùng |

---

## 3. Thứ tự thực hiện

```
C1+C2 ──► C3 ──► C4 ──► C5 ──┐
                   └──► C8   ├──► C7 ──► C9 ──► H4 ──► H6
H1 ─────────────────────────►┤
H3 ──► C6 ──────────────────►┘
H2 (làm song song suốt quá trình)      H5 (sau C8)
```

Gợi ý thời gian: C1–C4 trong ngày 1, C5–C8 trong ngày 2. H1–H3 làm song song, H5 làm sau khi kịch bản đã chốt.

---

## 4. Cách giao việc cho Codex

Mỗi brief là một prompt độc lập. Chạy từ thư mục gốc repo, trên một nhánh riêng:

```powershell
git checkout -b codex/finalize-submission
```

```powershell
codex exec --sandbox workspace-write -C C:\BMTT_ASSIGNMENT (Get-Content docs\plan\codex-tasks\C1-C2-literal-T18-T19.md -Raw)
```

Codex tự đọc `AGENTS.md` ở gốc repo để biết quy tắc chung. Sau mỗi task:

1. Đọc báo cáo cuối của Codex và xem `git diff`.
2. Chạy lại phần "Verification" ghi trong brief, không chỉ tin vào báo cáo.
3. Đánh dấu task trong bảng ở mục 2. Nếu đạt thì mới chuyển sang task tiếp theo.

Codex sandbox `workspace-write` có thể không gọi được Docker. Khi đó Codex chạy những gì chạy được, ghi rõ phần nào chưa chạy, và người review chạy lệnh Docker trong brief để kiểm tra.

---

## 5. Checklist cuối theo đề (C9 dùng danh sách này)

**Cấu trúc nộp bài:** `ClassID_GroupID_StudentID/` gồm `README.md`, `report.pdf`, `source/`, `database/schema.sql`, `database/seed-data.sql`, `tests/`, `evidence/`, `contribution/member-a.pdf`, `member-b.pdf`, `member-c.pdf`, `demo-video-link.txt`.

**Report (5–10 trang, không tính phụ lục):** tiêu đề và thông tin nhóm, tổng quan hệ thống, threat model, ma trận phân quyền, kiến trúc bảo mật, giải thích cài đặt, kiểm soát bảo mật CSDL, kế hoạch và kết quả test, rủi ro còn lại, kết luận, tài liệu tham khảo, tóm tắt đóng góp cá nhân.

**Threat model:** tài sản, người dùng, ranh giới tin cậy, ≥ 8 mối đe dọa có tác động và biện pháp. Phải có đủ: chiếm tài khoản, leo thang đặc quyền, IDOR, SQLi, XSS, sửa điểm trái phép, sửa audit log, lộ credential hoặc hồ sơ. Kèm một DFD.

**Phân quyền:** ma trận gồm vai trò, tài nguyên, thao tác, điều kiện, thao tác bị cấm. Phần giải thích ≤ 2 trang, gồm default-deny, least privilege, separation of duties, xung đột vai trò, xử lý nhiều vai trò, kiểm tra ownership và phân công môn học.

**Audit events:** login thành công và thất bại, logout, tạo hoặc khóa user, gán hoặc gỡ vai trò, tạo hoặc sửa điểm, từ chối sửa điểm, từ chối truy cập hồ sơ người khác. Mỗi dòng log có thời điểm, người thực hiện, loại sự kiện, đối tượng, kết quả, chi tiết không nhạy cảm. Không chứa mật khẩu, token hay DB credential.

**Test:** ≥ 20 test, trong đó ≥ 5 xác thực, ≥ 10 phân quyền, ≥ 3 injection hoặc kiểm tra input, ≥ 2 audit. Đủ T01–T20 **đúng kịch bản của đề**. Mỗi test có ID, điều kiện trước, vai trò, hành động, kết quả mong đợi, kết quả thực tế, Pass/Fail, bằng chứng. Có ≥ 5 test tự viết thêm.

**Rủi ro:** ≥ 3 hạn chế, mỗi hạn chế có mô tả, khả năng xảy ra, tác động, mức rủi ro, đề xuất, và đã cài đặt hay chưa.

**Ảnh bằng chứng:** user và vai trò, thao tác được phép, thao tác bị từ chối, hash mật khẩu, audit log, kết quả test.

**Video ≤ 8 phút:** giới thiệu nhóm và hệ thống, demo xác thực, 1 thao tác được phép, 3 thao tác bị từ chối, 1 test SQLi hoặc kiểm tra input, xem audit log, mỗi thành viên phát biểu ngắn về đóng góp.

## Final assignment closure · 2026-12-05

The initial Task 4 status above is superseded. T54–T55 passed for literal T18 and T56–T57 passed for literal T19. The final Compose/Chromium suite recorded 158 collected, 158 passed, 0 failed, 0 skipped. [Final verification](../../evidence/final/2026-12-05/verification.md)

---

## 6. Cập nhật 07/12/2026 (sau khi merge PR #3)

`origin/main` ở commit `ffbef44`, CI `compose` và `staging` pass. C1–C9 đã nằm trên `main`. Preflight `build_submission.py --preflight-only` cho kết quả:

| Kiểm tra | Kết quả |
|---|---|
| An toàn file, đường dẫn bắt buộc, report, bằng chứng 158/158 | PASS |
| `submission/team.json` | **FAIL**: chưa có |
| `contribution/member-{a,b,c}.pdf` | **FAIL**: chưa có. Mỗi file `.md` còn 8 chỗ Pending |
| `demo-video-link.txt` | **FAIL**: còn PENDING |
| Git status | WARN: thư mục `presentation/` chưa được track |

Lịch sử commit hiện có 2 người: `Bahung`/`bahungTDTU` (13 commit) và `Long-D176` (1 commit). Thành viên thứ ba chưa có commit nào.

### Việc còn lại theo thứ tự

| # | Việc | Ai | Lệnh hoặc đầu ra | Chặn việc nào |
|---|---|---|---|---|
| 1 | Chốt ai là A, B, C. Điền `submission/team.json` (ClassID, GroupID, tên, MSSV, MSSV người nộp, `git_authors`) | Cả nhóm | `copy submission\team.example.json submission\team.json` | 2, 3, 4, 7 |
| 2 | Build lại report với thông tin nhóm | Bất kỳ | `.venv\Scripts\python scripts\build_report.py` rồi `--check` | 7 |
| 3 | Mỗi người tự viết `contribution/member-x.md` và **tự commit bằng tài khoản GitHub của mình**. Đây cũng là cách thành viên thứ ba có commit (H2) | Từng người | `.venv\Scripts\python scripts\build_contributions.py` | 7 |
| 4 | `presentation/`: thay PENDING trong `src/slides.json` và `src/build_deck.js`, build lại deck. Quyết định có commit và có đưa vào ZIP hay không (đề không yêu cầu, 1,6 MB) | Người làm slide | Xem `presentation/README.md` | 5 |
| 5 | Quay video ≤ 8:00 theo `docs/demo-script.md` (7:30). Deck đầy đủ dài khoảng 9 phút, nên trong video chỉ dùng slide 1 và 12. Mỗi người tự nói phần đóng góp. Mở quyền xem rồi dán link | Cả nhóm | `demo-video-link.txt` | 7 |
| 6 | Cả 3 người đọc lại report, threat model, ma trận phân quyền, kết quả test (có thể bị hỏi vấn đáp) | Cả nhóm | Không có | 7 |
| 7 | Chạy preflight cho tới khi hết FAIL, đóng gói và nộp | Người nộp | `.venv\Scripts\python scripts\build_submission.py` | Không có |

### Việc tùy chọn (đã làm 07/12/2026)

- ✅ T44 cố định đồng hồ như T45, chỉ thêm `monkeypatch`, giữ nguyên ý nghĩa test. Docker: 158 passed.
- ✅ `scripts/build_submission.py` loại `docs/plan/` khỏi ZIP. `presentation/` vốn không nằm trong danh sách thư mục đóng gói.
- ✅ Đã xóa nhánh `codex/finalize-submission` (local và GitHub) sau khi xác nhận đã merge vào `main`.

---

## 7. Cập nhật 08/12/2026: nhóm chỉ có 2 thành viên

Nhóm không có thành viên thứ ba. Đề phân 3 vai trò (A, B, C), nên phần của C phải chia cho A và B. Bộ công cụ hiện vẫn mặc định có 3 người:

| Chỗ đang giả định 3 người | Cần sửa thành |
|---|---|
| `scripts/build_submission.py` (`MEMBERS` gồm a, b, c) | Lấy danh sách thành viên từ `team.json` |
| `scripts/build_contributions.py` (`SLOTS = A, B, C`) | Như trên |
| `submission/team.example.json` có slot C | Chỉ còn A và B, ghi rõ ai nhận phần việc nào của C |
| `contribution/member-c.md`, `contribution/README.md`, `statement-template.md` | Xóa `member-c.md`, sửa hướng dẫn thành 2 người |
| `docs/demo-script.md` có slot phát biểu của C | Mỗi người 30 giây, tổng thời gian vẫn ≤ 8:00 |
| `presentation/src/slides.json`, `build_deck.js` có speaker C ở 3 slide và bảng demo | Chuyển cho A hoặc B |
| `docs/upgrade/release-checklist.md` dòng 58 | Hai file PDF đóng góp |

### Việc còn lại theo thứ tự

| # | Việc | Ai | Ghi chú |
|---|---|---|---|
| 0 | Xác nhận với giảng viên là nhóm 2 người được chấp nhận, nếu chưa hỏi | Nhóm | Ghi một câu trong report là nhóm có 2 người |
| 1 | Chốt ai là A, ai là B, và ai nhận từng phần của C (bảo mật CSDL, test, audit log) | Nhóm | Một gợi ý: A nhận threat model, ma trận phân quyền và bảo mật CSDL. B nhận xác thực, phân quyền, test và audit |
| 2 ✅ | Sửa công cụ và tài liệu theo bảng trên | Claude | Xong 08/12. Phân công mặc định: A nhận bảo mật CSDL, B nhận kiểm thử và audit (nhóm đổi được trong `team.json`). Đã chạy thử toàn bộ quy trình nộp bài với dữ liệu giả. Nguồn slide đã sửa, còn `.pptx` và PDF hướng dẫn cần build lại sau khi điền thông tin nhóm |
| 3 | Điền `submission/team.json` với 2 thành viên | Nhóm | `git_authors` của mỗi người là tên tác giả đúng như trong `git log` |
| 4 | Build lại `report.pdf`, rồi chạy `--check` | Bất kỳ | |
| 5 | Mỗi người tự viết `contribution/member-x.md` của mình và tự commit bằng tài khoản GitHub riêng, rồi build PDF | Từng người | Lịch sử đã có commit của cả hai: `Bahung`/`bahungTDTU` và `Long-D176` |
| 6 | Điền thông tin nhóm vào slide, quyết định có commit `presentation/` hay không | Người làm slide | `presentation/` vẫn chưa nằm trong ZIP |
| 7 | Quay video ≤ 8:00, mỗi người tự nói phần đóng góp, dán link vào `demo-video-link.txt` | Cả nhóm | |
| 8 | Cả hai người đọc lại toàn bộ bài | Cả nhóm | Có thể bị hỏi vấn đáp |
| 9 | Chạy preflight cho tới khi hết FAIL, đóng gói và nộp | Người nộp | `build_submission.py` |
