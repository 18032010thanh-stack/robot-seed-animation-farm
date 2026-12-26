# Kế hoạch sửa nhân vật R08

Mục tiêu của lượt sửa là đọc rõ tư thế tay, quan hệ giữa bàn tay và vật, tỉ lệ mặt và cổ ở cảnh vừa và toàn. Giữ nguyên cận cảnh tay R07 và âm thanh. Chưa chuyển sang tập mới.

## Trước khi chạy

1. Chọn ba điểm quan sát cho mỗi động tác gồm trước khi chạm, lúc chịu lực và khi buông. Ghi mã cảnh, khung hình, tay chủ động, vật nhận lực và hướng máy. Xác định trường hợp thay diễn viên hoặc cắt máy để tránh đo nhầm bước nhảy khớp.
2. Khoanh vùng thay đổi. Tách thay đổi dùng chung ở đầu, áo và xương khỏi thay đổi tại từng cảnh. Chạy thử khung có góc khuỷu nhỏ nhất, bước xoay lớn nhất và tầm với xa nhất. Dừng xuất bản khi có lỗi nặng, tiếp tục xử lý các nhóm độc lập.
3. Dựng song song các nhóm đã qua kiểm tra. Trong lúc máy chạy, chuẩn bị trang trước/sau và kiểm tra bộ ghép bằng dữ liệu đã có. Tái dùng đoạn đạt ở đúng mã nguồn. Gộp nhiều đoạn ngắn vào một lượt chạy.
4. So hình, chuyển động, rồi kiểm tra bản ghép. Ghi kết quả thật và giới hạn kiểm tra. Chỉ duyệt khi các lỗi làm sai động tác đã được giải quyết.

## Rủi ro ưu tiên

| Mức | Rủi ro | Cách phát hiện và xử lý |
|---|---|---|
| P0 | Xương dài ra, đảo khuỷu, rời vai | Đo hai đoạn 3D theo tỉ lệ nhân vật, đo góc trên hình và bước xoay giữa hai khung cùng động tác. Xem các tư thế cực trị, chỉnh điểm vai hoặc hướng gập. |
| P0 | Tay xuyên, vật trôi khi đổi người | Xem trước, trong và sau lúc chuyển tải. Giữ một mốc trên vật, chia phần ngón trước và sau khi cần. |
| P1 | Cổ lộ quá dài, tỉ lệ mặt lệch, áo sai màu | So khung cùng thời điểm. Đối chiếu hàm, cổ áo, vai và đường viền ở các góc. |
| P0 | Lẫn bản, mất hình, lệch tiếng | Kiểm tra từng đoạn và 24 mốc chương. So dữ liệu hình cận tay, âm thanh và mã băm video sau tải. |
| P2 | Chi tiết trang trí | Gom chỉnh cùng cảnh nếu cần. Không chạy lại cả phim chỉ vì chi tiết này. |

## Lượt sửa cục bộ

Dùng nền và chuyển động của bản dựng 790ff86 cho 16 bài còn lại. Dựng lại phần cảnh rộng và trung của bài 01–05, 14, 16, 18. Bài 01–05 dùng phòng khách. Nhóm 14, 16, 18 dùng sân và bếp. Kiểm tra riêng tư thế bế, tay mẹ cầm điện thoại, đón bóng, bà đưa điện thoại và cầm gấu. 2.625 khung cận tay lấy từ bản R07 do xưởng tự dựng.

Lần sau, ghi lại mục tiêu, cảnh bị ảnh hưởng, rủi ro lớn, cách kiểm, phần chạy song song và phương án tái dùng trước khi bắt đầu. Không chờ hết một nhóm nếu còn việc khác độc lập.

## Kiểm tra điểm tựa trước khi công bố

Một khớp đúng số đo vẫn có thể trông sai khi bàn chân thiếu điểm tựa. So ở khung rộng nhất và khi camera đổi cỡ. Kiểm tra bề mặt ngồi, chân, bóng tiếp xúc và vị trí mặt sàn. Dựng riêng 1.075 khung của bài 06, 07, 16, 18. Giữ 4.100 khung đã sửa cùng toàn bộ phần cận 3D. Chạy kiểm tra chuyển động trên các đoạn này song song với chuẩn bị tệp bàn giao.
