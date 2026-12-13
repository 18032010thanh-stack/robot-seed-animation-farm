# GRAVITY V1 — HOME / BÀN GIAO CHAT MỚI

**Đặc tả nền tảng V2.0: ĐÃ DUYỆT.** Trạng thái sản xuất: chưa hoàn thành; R09 là bản kiểm chứng FAIL về đồ họa. Không được coi approval của đặc tả là approval video. AI V1 duy nhất; V2.0 là tên phiên bản đặc tả.

## Đọc theo thứ tự
1. HANDOFF_PROMPT.txt — mệnh lệnh tiếp quản và thực thi.
2. 01_SPEC/APPROVED_FOUNDATION_V2.0.md — đặc tả 24 mục đã duyệt, ưu tiên hơn đề xuất phương pháp cũ.
3. 03_RESTORE/CHECKPOINT_HANDOFF.json — repo, HEAD đã xác minh, đúng MP4 nguồn, trạng thái và phạm vi.
4. 02_AUDIT/GRAVITY_V1_R01_R09_AUDIT_AND_R10_SPEC.md — nghiên cứu nguyên nhân gốc, lỗi theo frame và source, phương án chi tiết; dùng phần còn phù hợp với V2.0.
5. 02_AUDIT/boards/, pairs/, clips/, frame_manifest.json, clip_manifest.json — 149 cặp cùng frame, 22 bảng, 2 clip R05 nguyên bản + 2 clip đối chiếu, bằng chứng nguồn.
6. 03_RESTORE/ARTIFACT_INDEX.json và RESTORE.md — khôi phục native PNG, scene Blender và cache từ GitHub/kho bền vững theo manifest. 04_RESEARCH/ chỉ chứa tài liệu phương pháp Dream House A+B và ảnh nhận xét của người dùng; không dùng như source sản xuất Gravity.

HOME.html là trang xem offline sau khi giải nén, dùng link tương đối đến tài liệu và ảnh/clip thật, không cần mạng trừ liên kết GitHub. AI đọc HOME.md và các file văn bản trực tiếp.

## Checkpoint
- Repo: https://github.com/18032010thanh-stack/robot-seed-animation-farm
- Branch: gravity-full-native-20261213
- HEAD: d75a2008c647b1094f0f3bed31282b3d6c998abe (đã đọc GitHub trong lượt bàn giao; kiểm tra lại khi tiếp quản).
- R09 run 49078740594: 7 key, cache technical PASS, đồ họa FAIL.
- R05 run 49073866398: 101 frame, 3,367 giây, motion/graphics chưa đạt. R11 cũ chỉ là bằng chứng thẩm mỹ phụ.
- 892 phân đoạn đã index, 889 chưa triển khai; 0/34.015 frame final; chưa có full video.
- Mục tiêu 18:53,9, 34.015 frame, 30 FPS, Full HD; giống y hệt nguồn nhất có thể.

## Bắt đầu từ đâu
Dùng đặc tả đã duyệt lập plan, không viết lại đặc tả. Sửa hình họa/pose/grasp/garment và ánh sáng theo hệ thống, phát triển môi trường minh họa/camera song song nếu độc lập. Kiểm chứng CUP, RISE, OFFICE và cảnh đổi góc khi cần, dùng chính scene thật. Khóa phần đạt rồi sản xuất theo 25 resource groups/23 content blocks; không lấy ba cảnh kiểm chứng làm bằng chứng cả phim. Render Blender trên GitHub; QA tối thiểu 3 vòng; tiếp tục tới VIDEO_FINAL.

## File cần đính kèm cùng ZIP
MP4 Gravity gốc đầy đủ, 399.638.028 bytes, SHA-256 b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b. Đã xác minh đúng file trong lượt bàn giao. MP4 không nằm trong ZIP để tránh nhân đôi file lớn. Native scene, raw PNG và các cache nặng không sao chép toàn bộ; lấy đúng archive khi cần. Nếu source/asset/artifact không truy xuất được, báo blocker và khôi phục từ checkpoint/kho bền vững, không dựng lại bừa. Các bằng chứng trong ZIP là dữ liệu riêng dùng đối chiếu, không commit lên repo công khai. Chưa sửa source, chưa chạy render mới.
