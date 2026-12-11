# Lú gì thì lú — voxel parkour + giọng kể tiếng Việt

Dự án video riêng theo video tham chiếu người dùng gửi ngày 11/12/2026: cảnh parkour voxel góc nhìn thứ nhất trên dung nham, thẻ chuyện hiện dần và một câu bình luận chốt. Không sử dụng footage, watermark, tên tài khoản hay giọng nói trích từ bản tham chiếu.

## Thành phần

- `scene/render_scene.py`: tạo map 3D và texture pixel nguyên bản bằng Blender Python; 34 điểm tiếp đất, camera liên tục theo thời gian toàn cục, biến thể ván gỗ, khối xanh, đá sáng, đá thường và dây leo.
- `audio/story.json`: đủ 7 đoạn chuyện + câu chốt; chỉ đổi dấu câu cho TTS.
- `audio/generate_audio.py`: tạo TTS `vi-VN-NamMinhNeural`, tốc độ `+20%`, đo thời lượng thực, giữ khoảng nghỉ, xuất WAV/MP3, SRT, mốc và receipt.
- `audio/assemble_video.py`: thẻ chữ tiếng Việt có bố cục xác định, âm nền nhẹ được tổng hợp mới, ghép giọng và kiểm MP4 bằng FFmpeg.
- `infra/control.py`: khóa mã/cấu hình, chuẩn bị audio một lần, preview 2 giây + 10 frame rủi ro, kiểm gate, chia render và ghép đúng tổng frame.
- `infra/render_control/`: gói hướng dẫn V11 với lõi V10 giữ nguyên, xác minh bằng `VERIFY_SOURCE.py`. Lượt chạy hiện tại dùng adapter push của Chat và runtime V10; không giả nhận đã chạy CLI dispatch V11 dành cho Windows.

## Định dạng và nguồn

Mục tiêu hình gốc 1080 × 1920, 30 fps, H.264 yuv420p. Thời lượng lấy từ file TTS thực tế và làm tròn lên nguyên frame. Bản đo cục bộ đầu tiên dài 36,233333 giây / 1.087 frame; mốc cloud đã xác minh sẽ quyết định sản phẩm. Mọi shard dùng cùng duration, seed, source lock, renderer, camera, ánh sáng và audio SHA256.

Toàn bộ mesh, texture và âm nền được viết trong dự án này; không cần tải asset game. Giọng TTS được tạo mới qua `edge-tts==7.4.2`. Các file media không đưa vào Git; đầu ra đi qua GitHub Actions artifacts. Nhánh `nem-thu-parkour` và thư mục riêng không chỉnh nội dung các dự án khác. Không có bước đăng video lên Releases hoặc mạng xã hội.

## Thứ tự thực thi

1. Hoàn tất mã nguồn và `infra/settings.json`, chạy `python3 infra/control.py seal` từ thư mục dự án hoặc dùng đường dẫn đầy đủ.
2. Commit riêng `infra/run_request.json` với `mode=preview`; workflow tạo audio một lần, render thật và ghép clip proof 2 giây.
3. Tải đúng artifact theo ID, xác minh SHA256/ZIP/receipt, xem trực tiếp ảnh và chuyển động, ghi `infra/visual_gate.json`. Gate này là đánh giá kỹ thuật, không gán thay đánh giá của người dùng.
4. Chỉ sau khi preview đạt, commit yêu cầu `mode=production` cùng gate. Tái dùng đúng artifact audio đã duyệt, giữ nguyên render key; chia các đoạn liên tiếp tối đa 120 frame, tối đa 6 job song song.
5. Kiểm tổng frame, decode, độ phân giải, nối đoạn, tiếng và chữ; giao MP4, đặc tả và bằng chứng lượt chạy.

Mọi thay đổi đáng kể trong hình/chữ/âm thanh/cấu hình cần khóa lại và xem lại proof phù hợp. Lỗi setup hoặc thiếu shard được xử lý theo phạm vi đã xác định; không chạy lại các phần đã đúng chỉ vì lỗi giao tệp.
