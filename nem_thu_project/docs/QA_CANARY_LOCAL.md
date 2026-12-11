# Kiểm độc lập ảnh canary local — 11/12/2026

## Phạm vi và kết luận

Đã xem các ảnh render local v3 F000004, F000292, F000527, F000816, F001055, kích thước gốc 1080 × 1920. Sau đó dùng chính `audio/assemble_video.py::make_card` đặt thẻ đúng thời điểm từ `audio_timing.json` lên từng ảnh và xem contact sheet.

**Không phát hiện lỗi tĩnh chặn ở năm mẫu này. Chưa duyệt full video hoặc chuyển động.** Đây là bằng chứng hướng mỹ thuật/compositing local. Runtime local là Blender 4.3.2; GitHub target 5.0.1 cần kiểm riêng. Scene có cập nhật nội suy cubic sau các ảnh mẫu, nên các ảnh không thay thế proof đúng source fingerprint hiện tại.

## Quan sát cụ thể

| Frame | Thẻ | Quan sát |
|---|---|---|
| F000004 / 0,133s | S01 | Ván gỗ gần, khoảng nhảy và các đích phía trước rõ; thẻ gọn; chữ có dấu không tràn. |
| F000292 / 9,733s | S01–S03 | Khối xanh gần và tiếp theo thấy rõ dưới thẻ; mảng dung nham còn pattern, không trắng xóa. |
| F000527 / 17,567s | S01–S05 | Mặt trên và cạnh trụ sáng đọc được; thẻ không che trụ gần; đá/vách vẫn có độ sâu. |
| F000816 / 27,200s | S01–S07 | Thẻ lớn nhất kết thúc y=1239; phần mặt khối xanh gần còn thấy bên dưới. Text đủ 17 dòng, không mất dấu hoặc cắt cuối. |
| F001055 / 35,167s | S08 | Thẻ câu chốt tách riêng và dễ đọc; đích gỗ và cổng xa hiện được; không còn tên/watermark của nguồn. |

Layout nguồn mã xác nhận: thẻ chính x=92–988, y=205; font34, lineheight46; thẻ dài nhất đến1239. Thẻ câu chốt y=680–1005, thân font43/lineheight61. Không có chữ tràn hoặc glyph thiếu trong các ảnh đã xem.

## Những điều chưa được chứng minh

1. Năm ảnh tĩnh không đủ đánh giá shimmer, tốc độ, cảm giác trọng lực, camera jerk hoặc crop đích ở frame giữa. Cần clip thật liên tục hai giây.
2. `route_validation.json` kiểm tâm/chều cao tiếp đất và hành lang bảo thủ, không va chạm toàn bộ mesh. JSON ok không chứng minh không xuyên lá/vách/platform trên toàn clip.
3. Pose mới dùng cubic, đã xử lý nguy cơ đổi vận tốc ngang ở nút so với bản linear trước; vẫn cần proof của source hash mới.
4. Thời điểm nảy kết thúc ở pha0,93, trong khi tiếng tap tạo tại tâm node (pha1). Ở thời lượng36,233/33 chặng chênh khoảng77ms; cần nghe/xem clip để quyết định có phải căn tap sớm hơn. Đây là lưu ý đồng bộ, chưa phải lỗi nhìn/nghe đã xác nhận.
5. `foot_height` trong pha settle có thể thấp vài cm vì camera bob. Cần gọi đúng là chuyển động mắt; không dùng nó làm bằng chứng bàn chân vật lý đang giữ tiếp xúc liên tục.
6. Receipt canary local cũ chưa ghi `samples`; source renderer mới đã bổ sung. Gate GitHub phải ghi samples, hash đầu vào và runtime thật để truy vết.
7. Hình compositing dùng audio local36,233333s. Nếu audio artifact GitHub khác timing thì phải tạo layout/timeline theo artifact đó trước production.

## Bằng chứng scratch

Contact sheet kiểm độc lập: `reference_analysis/qa/COMPOSITE_V3_QA.jpg`. Các ảnh đầy đủ: `reference_analysis/qa/composite_v3_000004.png`, `composite_v3_000292.png`, `composite_v3_000527.png`, `composite_v3_000816.png`, `composite_v3_001055.png`.

Đây là báo cáo kiểm giới hạn cho canary local, không phải phê duyệt video cuối.
