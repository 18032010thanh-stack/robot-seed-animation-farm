# Bánh sinh nhật của bà

Phim dài 68 giây. Bản dựng 1920 × 1080 có 1.700 hình, 25 hình mỗi giây, nhạc nền riêng và các câu thoại chữ. Không có cảnh hay tiếng từ video tham khảo.

Chạy `bash render-episode.sh` từ thư mục BIRTHDAY trong gói nguồn, trên Ubuntu có Blender, Python 3, NumPy, ImageMagick, DejaVu, libcairo2, G++, FFmpeg và ffprobe. Các phông kết xuất, hình học thân và nhạc đã nằm trong gói. Mã tạo cảnh sân tiệc có trong patio.py. Tệp đầu ra ở deliver. Lần dựng GitHub chia bảy nhóm hình, chạy song song rồi dùng finish.sh ghép và kiểm tra.

| Mốc | Diễn biến |
|---|---|
| 00:00 | Chiếc bánh bật khỏi xe |
| 00:04 | Bà nhờ bê cốc |
| 00:10 | Trao khay, vấp bóng và làm đổ nước |
| 00:19 | Bà bấm giờ |
| 00:35 | Tiệc sinh nhật |
| 00:40 | Mướp lao theo bóng |
| 00:42 | Chạy đuổi xe bánh |
| 00:51 | Đón khay bằng hai tay |
| 00:58 | Bà thổi nến |
| 01:04 | Vị khách cuối cùng |

Hàm ankle trong acting.h dùng quãng đường di chuyển để xác định chân trụ. Khi đi, cánh tay đánh ngược chân cùng bên. Khi nâng khay, thứ tự vẽ là tay xa, thân, khay và tay gần. Các góc cận được dựng riêng từ hình học ngón tay trong hero.py. story.h quản lý các hành động và điểm cắt. screen.h chiếu cảnh của bà lên mặt kính điện thoại. Đây là cách dựng lai Blender và C++/Cairo. Phần âm thanh dùng một bản nhạc không lời mới.
