# STICKMAN SERIES PRODUCTION MASTER V4 — ĐỌC TRƯỚC

**Series:** WILLFORGE / XÀ ĐƠN 365 DAYS, EP01 pull-up, EP02 muscle-up, EP03 jump rope. Không phải KAY, BẬC THANG/DISCIPLINE, Gravity, Roblox hay POV Monster. Không nhập nhầm rig, font hay kịch bản. Đây là source sản xuất thật, không phải bộ prompt. Các snapshot giữ nguyên bytes từ GitHub; tài nguyên và chứng cứ trong ZIP; nhánh `willforge-production-master-v4` là bản source công khai (không chứa media riêng/nhạc chưa rõ quyền).

## Tiếp quản trong 5 phút

1. Đọc file này, `CHECKPOINT.md`, `USER_RULES.md`, `SERIES_BIBLE.md`. Chỉ mở phần liên quan trong `PRODUCTION_WORKFLOW.md` và `LESSONS_LEARNED.md`. `TECHNIQUE_REGISTRY.json` quyết định mức độ được phép tái sử dụng; `shared/MODULES.json` chỉ đúng file/hàm thực tế.
2. Giải nén vào thư mục sạch. Chạy `python tools/master.py verify --numeric` (ZIP) hoặc `python tools/master.py verify --public --numeric` (GitHub source checkout). Không sửa các snapshot, không đổi `SOURCE_LOCK.json` để hợp thức hóa lỗi. Không tải toàn bộ pose bank vào ngữ cảnh AI. Public checkout không chứa media riêng và bank lớn: chạy `python tools/build_pose_banks.py --episode EP03_R07` để tạo bank từ evaluator.
3. Chọn nguồn theo chức năng, không chỉ revision mới nhất: EP01 chuẩn rig/nhịp/silhouette; EP02 bản công viên WILLFORGE và muscle-up; EP03 R06/R07 arc rope, pose/contact; R07 sân thượng. R08 thêm mưa Day100 đã đạt kiểm định kỹ thuật nhưng chưa được duyệt thẩm mỹ; dùng `--candidate` có chủ đích. R02–R05 là lịch sử đã bị thay thế. `SOURCE_LOCK.json` chứa đúng commit và hash từng blob.
4. Tạo workspace ngoài thư mục Master: `python tools/master.py prepare EP03_R07 ../EP04_workspace`. Công cụ copy source, giữ các workflow cũ trong `workflow_history/`, tạo workflow manual mặc định proof và `episode_request.json`. Không chạy full bằng cấu hình kế thừa. Cần cập nhật timeline, evaluator, renderer, frame range, proof và các khóa phụ thuộc theo tập mới. Nếu cần tái tạo nguyên trạng lịch sử mà không phát sinh workflow, thêm `--exact`; không push snapshot lịch sử lên nhánh đang auto-render.
5. Tra pose theo state/actor: `python tools/master.py segments EP03_R07 --actor obsession --state power --limit 6`; `python tools/master.py pose EP01 300 --actor discipline`; `python tools/master.py sample EP02 1131 1160 --actor obsession --speed 1.2 --out ../clip.json`. API `shared/library.py` dùng được trong Python; mẫu resample từ chính evaluator, chưa phải animation mới được kiểm chứng. Không retime tùy tiện khi có tiếp xúc, counter, FX và nhạc. R08 dùng `--candidate`.
6. Dùng Blender/GitHub đối với sản xuất mới. EP01/EP02 thực tế dùng Skia native 2D; EP03 dùng Blender 4.0.2 Cycles cho mesh phẳng của người/dây/hiệu ứng + Skia compositor. Không tuyên bố có rig xương 3D, Actions hoặc scene Blender toàn bộ EP01/02; không tạo giả để đủ checklist. Bản `.blend` EP03 là atlas proof, builder `tools/ep03_blender.py` mới là nguồn tạo toàn bộ frame. Giữ style 2.5D. Không dùng AI tạo ảnh, kể cả mockup thay render.
7. Sau khi phân tích, thực hiện toàn bộ quy trình ở `PRODUCTION_WORKFLOW.md`. GitHub source/manifest là bộ nhớ lâu dài; artifact run có hạn lưu trữ, ZIP chứa media/proof quan trọng. Nếu artifact PNG cũ hết hạn, render từ source commit đã khóa, không dùng MP4 đã nén làm cache nguồn. Nếu có runner queued hoặc lỗi, không bắn workflow trùng; khôi phục chunk theo manifest. Không yêu cầu người dùng gõ tiếp nếu còn việc khả thi.

## Nguồn chuẩn

| Mục | Nguồn thực tế |
|---|---|
| EP01 | `runtime/`, `episodes/EP01/`, commit 977616a…; giữ nguyên 39 blob |
| EP02 | `episodes/EP02/source/` exact 50 blob; `overlay/` của V3 chỉ là gói legacy, không phải snapshot exact |
| EP03 | `episodes/EP03/revisions/R02…R08/source/`; `R06_PROOF` giữ exact source preview trước full |
| Pose | `shared/ep01_pose_bank.jsonl.gz`, `shared/ep02_pose_bank.jsonl.gz`, `shared/animation/ep03_r07_pose_bank.jsonl.gz`, bank R08 riêng; truy cập bằng `shared/library.py` |
| Blender | atlas thật trong EP03 R02/R06_PROOF/R07/R08; code builder trong snapshot |
| Module | `shared/MODULES.json` + `shared/identity.json`; các file source được tham chiếu có thật, không cần bản sao refactor |
| Quyền asset | `ASSET_MANIFEST.json`, runtime/assets/ATTRIBUTION.md và license. Font tải đúng pinned commit, không đóng font binary. MP4/nhạc trong ZIP chỉ để review, không mặc định được phép xuất bản |
| Bằng chứng | `ARTIFACT_MANIFEST.json`, QA/proof/MP4 theo revision, `qa/` kiểm định Master |

## Đọc trạng thái đúng

`VERIFIED_REUSABLE` chỉ cho kỹ thuật nguồn đã có bằng chứng phù hợp; không bảo đảm mọi cách phối hợp mới đều đạt. Tách `TECHNICAL_PASS`, `VISUAL_PASS`, `MOTION_PASS`, `VERIFIED_REUSABLE`, `EXPERIMENTAL`, `REJECTED`, `BLOCKED`. Xem registry cho phạm vi. Mọi tập mới cần ít nhất ba vòng QA và kiểm MP4 thật; các vòng không đồng nghĩa ba lượt full render. Không gọi chất lượng hoàn hảo chỉ vì SUCCESS. Không đưa đề xuất AI chưa được duyệt thành luật.

## Đóng gói phiên bản kế tiếp

Sau khi có evidence và cập nhật các registry/source lock cho revision mới (không đổi hash revision cũ), chạy `python tools/seal_master.py --output ../STICKMAN_SERIES_MASTER_NEXT.zip` trong bản private đang tích lũy. Tool chỉ niêm phong checksum, không tự nâng status. Giữ ZIP cũ; verify bằng cách giải nén sang thư mục sạch. Public GitHub: `willforge-production-master-v4`; bằng chứng clean runs 49011528374 và 49011856879 trong `qa/MASTER_VERIFICATION.json`.
