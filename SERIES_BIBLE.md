# SERIES_BIBLE — Nhận diện và công thức nội dung

## Chuẩn đo được từ EP01

- 1080x1920, 60 fps, 2999 frame = 49,9833s ở EP01. Ba lane x=180/540/900, head radius 35,5 px, stroke 22 px, upper arm 77/forearm 78 px, bar y830, ground y1570; chi tiết names/chains trong `shared/identity.json`. Chiều dài chân theo từng evaluator; EP03 IK 84/84; không ép EP01 mọi frame theo solver mới.
- Nét vector phẳng, đầu tròn trắng, khoảng trống tối có chủ đích, UI condensed Anton, tiêu đề Day/counter, caption ngắn cạnh diễn biến; accent đỏ và ánh vàng dịu. EP02 thêm WILLFORGE; R07 điều chỉnh góc bố cục scene lên 48 px (screen-space elevation) so R06, UI vẫn fixed. Giữ đọc được pose và rope, không lấn bởi background. Định lượng chuẩn theo baseline chứ không chép frame source vào asset.
- Rig là evaluator khớp screen-space, không phải armature 3D. `l/r` là bên màn hình. Chuyển động EP01 giữ chính xác từ `runtime/src/motion.py`; `_cycle`, `_hanging`, `_drop`, `_jump`, `_rest`, `_seated`, `_blend`, `two_bone`, `_record` là nguồn. Không có `gait_pose`, `base_motion.py`, thư viện chạy/leo cầu thang đầy đủ trong repo này.
- EP01/02 dùng Skia; EP03 native Blender Cycles meshes phẳng + Skia nền/UI. Phong cách dựa trên silhouette và compositing, không giả định nguyên bản đối thủ dùng Blender hay cùng renderer.

## Công thức kể chuyện đã rút ra (hướng thiết kế, không tuyên bố đã đo viral)

1. Hook: cùng thử thách và đối chiếu ba lane ngay lập tức, ít chữ; thể hiện khác biệt qua hành động. Cần mở nhịp theo từng nhân vật; Day1 EP01 nhanh chậm, nghỉ, trở lại, không vòng lặp đồng bộ.
2. Motivation bỏ cuộc qua phản ứng, nghỉ, điện thoại/caption có ý nghĩa. Discipline đều nhưng phải thể hiện giới hạn, mệt, hồi phục, trở lại. Obsession vượt trội bằng tốc độ, kỹ năng, pose và tương tác mới, giữ khả năng đọc silhouette. Không dùng plot Obsession thất bại kiểu bản EP02 bị loại. Những vai trò này kể câu chuyện, không phải phân loại con người thật.
3. Mỗi chapter có level-up rõ ngay cả khi che tiêu đề/counter. Độ khó và chuyển trọng tâm thật, biến đổi môi trường hợp lý, khoảng nghỉ làm nền cho burst, beat gắn hành động chứ không tăng score giả. Thành tích tích lũy giữa ngày có thể hư cấu; count onscreen chỉ sau động tác hoàn thành. Đọc `episodes/EP02/SCREENPLAY.md` và timeline từng snapshot.
4. Cao trào phải là hình ảnh, hành động có ý nghĩa chứ không chỉ hiệu ứng. EP01 có sự kiện tách tay; EP02 tiến wide grip/L-sit/one-arm muscle-up; EP03 R07 triple -> power crossover quad + đổi chân trên tuyết, red marks nhỏ; R08 thử intermediate quad đổi chân trong mưa. Các motif không bắt buộc lặp lại. Hạn chế hiệu ứng chấn thương, không cổ vũ thực hành khi bị thương.
5. Môi trường có chiều sâu: foreground mặt sân đúng contact, midground rail/props, background nhiều lớp kiến trúc/cây, nguồn sáng hợp lý, tương phản nhân vật; không thêm đồ ngẫu nhiên cho đủ mật độ. Bối cảnh mới cần giữ phong cách nhưng phù hợp câu chuyện.
6. Kết thúc: payoff rõ, câu hỏi/CTA ngắn nếu hợp, beat và chuyển cảnh sạch. Nhạc và Foley hỗ trợ nhịp, không cắt/loop đột ngột; quyền âm nhạc riêng với kiểm định kỹ thuật. Không khẳng định kết quả viral hay chính sách đăng tải chỉ từ hình/QA.

## Tham chiếu cụ thể

EP01 `episodes/EP01/proof/`, video review; EP02 `qa/willforge_final/`, R07 `proof/r07/`, R08 `proof/`. So sánh cùng trạng thái cảnh, frame thật và đoạn chuyển động. Giá trị thiết kế có thể thử mới; chỉ nhập thư viện chính sau proof thật + QA phù hợp.
