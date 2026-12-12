# USER_RULES — Quy định do người dùng chốt (nguồn chính thức)

Áp dụng trong WILLFORGE/XÀ ĐƠN, không mặc nhiên cho series khác. Nguồn: yêu cầu Production Master hiện tại (mục 1–18), các yêu cầu sửa EP02/03 trong lịch sử trực tiếp, quyết định EP01–EP02 được lưu ở Master V3 và spec EP03 V2. Mọi quyết định mới chỉ thay thế quyết định cũ cùng phạm vi. Chi tiết triển khai AI tự chọn thuộc TECHNIQUE_REGISTRY, không phải luật người dùng.

## Bắt buộc toàn series

- Bảo toàn EP01 baseline. Giữ nhân vật, tỷ lệ, nét, silhouette và chất lượng chuyển động đã đạt. Không đổi rig hoặc IK chỉ vì mới. Khi dùng asset, pose, module chung phải đối chiếu nguồn thật; mở rộng đúng phần thiếu, không tạo lại.
- Mỗi tập mới phải có nội dung, hành động, kỹ năng và tiến hóa có ý nghĩa. Nhịp mạnh, hấp dẫn, tạo tương phản rõ về hình ảnh, không chỉ tăng tốc, tăng counter, đổi màu. Tập mới có môi trường phù hợp và nhận diện chung, tránh lặp cảnh đơn điệu; không khẳng định đổi nền sẽ tự bảo đảm chính sách YouTube.
- Đặc tả trước khi làm; ưu tiên nguyên nhân gốc, toàn cảnh + từng cảnh + tiểu tiết. Chú ý pose, trọng tâm, tay chân, vật chạm, ánh sáng, mật độ hậu cảnh, FX, camera, nhịp, âm thanh, và chi tiết thoáng qua có giá trị kể chuyện.
- Giữ phần đã đạt. Kiểm phạm vi ảnh hưởng và chỉ render lại phần cần thiết. Không nhân rộng hệ thống lỗi, không thử nghiệm không phục vụ sản phẩm; được tối ưu phương pháp và phân công việc độc lập có chung source lock.
- Sản xuất mới bằng Blender, render trên GitHub. Không dùng AI tạo ảnh để làm asset, mockup hoặc thay thế render. Gửi ảnh/clip render thực tế khi có; không dùng ảnh giả. Không chuyển sang Codex để né nhiệm vụ Chat nếu chưa được yêu cầu. Đã có native Skia EP01/02, giữ như lịch sử chứ không viết lại để dán nhãn Blender.
- Chủ động làm xuyên suốt. Chỉ dừng ở cổng duyệt nếu người dùng yêu cầu cho nhiệm vụ đó. Yêu cầu preview-only là giới hạn phạm vi; không tự chạy full. Khi được giao full, chạy tiếp nếu khả thi, không hỏi từng bước. Nếu thật sự blocked, báo rõ phần chưa đạt và checkpoint; không hứa làm sau khi không có công cụ.
- Ít nhất ba vòng kiểm: hình ảnh/tiểu tiết; chuyển động/tương tác; nội dung/timing/FX/audio/liên tục. Đối chiếu hình thật cùng frame/chuỗi frame. SUCCESS không phải chất lượng. MP4 final phải có artifact thật, giải mã đủ, đúng thời lượng và audio. Không bàn giao preview giả final.
- GitHub lưu source/decision/checkpoint; ZIP lưu tài nguyên thực tế và evidence, large files có checksum + nơi truy xuất lâu dài. Không push token, thông tin riêng, reference MP4/nhạc chưa rõ quyền. Giữ attribution/license; kiểm quyền công bố và phân phối. Không lấy dữ liệu từ Roblox, KAY, BẬC THANG hay project khác nếu không được giao.

## Nhận diện / phong cách

- EP01 là baseline chuẩn, không phải buộc mọi tập sao y nền/cử động. Tên kênh WILLFORGE được duyệt ở EP02. Nét trắng, đầu tròn, ba lane, UI và nhịp dựng theo baseline; thông số cụ thể nằm trong `shared/identity.json`, có thể điều chỉnh framing theo nhiệm vụ và bằng chứng. Màu sắc trạng thái, số nhân vật/level phải phù hợp kịch bản và kiểm chứng. Madness có thể dùng nếu phù hợp; chưa có rig/state riêng đã kiểm chứng trong WILLFORGE EP01–03.
- Dáng đi tay thả, chân trụ duỗi, nhịp thanh thoát: yêu cầu chất lượng hiện tại, không bịa file `gait_pose()` hoặc `base_motion.py` trong series này. Khi xây đi/chạy phải mở rộng rig hiện tại và kiểm chứng mới.

## Quyết định theo tập, không biến thành luật chung

| Phạm vi | Đã chốt / thay thế |
|---|---|
| EP01 | Bản đã duyệt frozen 977616a…; tham chiếu cadence, rig, silhouette; mất tay là sự kiện hư cấu riêng. |
| EP02 | Bỏ thử thách 5 muscle-ups và Obsession kết thúc thất bại; dùng evolution, thành tích tích lũy không giới hạn, tiến hóa rõ và giữ nhạc EP01 cho review. Nền công viên 2D và tên WILLFORGE đã duyệt. Không 3D toon nền thay thế. |
| EP03 V2/R02 | Ban đầu người dùng muốn mất tay trái rồi nhảy một tay; bị yêu cầu bỏ ở R03. R02 là lịch sử; không sử dụng làm mặc định. |
| EP03 R03–R05 | Nhịp độ chậm và các nhân vật giống nhau bị phản đối. Lấy tốc độ EP01 làm chuẩn; đổi nền, tăng kỹ năng/độ khác biệt. R05 bỏ Day100 theo yêu cầu thời điểm đó, dùng giọt đỏ cách điệu, không tăng gore. |
| EP03 R06 | Lỗi dây hình vuông ở 0:03, xuyên/tiếp xúc, tiểu tiết, mỗi level phải khác trải nghiệm; sửa hệ thống arc, pose, tương tác, QA. R06 full 38,48s. |
| EP03 R07 | Người dùng thấy nền quá trống so EP02. Nâng environment-only; giữ rig/animation/rope/audio R06, R07 đã hoàn thành kỹ thuật. |
| EP03 R08 | Yêu cầu mới nhất thêm lại Day100, triển khai full; R08 phục hồi timeline 49,98s, Day100 mưa/quad đổi chân; kỹ thuật pass, thẩm mỹ chưa được người dùng xác nhận. Không tự động dùng R08 thay baseline R07. |

Cao trào, mất tay, máu, số ngày, score, nhạc cụ thể, kỹ năng cụ thể và bố cục đặc thù là quyết định từng tập. Không mặc định chấn thương là dấu hiệu bắt buộc hoặc khuyến nghị tập khi bị thương. Hiệu ứng hư cấu cách điệu; không hướng dẫn tập nguy hiểm. Mọi nhạc giữ nguyên theo yêu cầu chỉ trong private review nếu quyền chưa rõ.
