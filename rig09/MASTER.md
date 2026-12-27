# Xưởng chuyển động R09

Bản luyện kỹ thuật 05:12, 1920 × 1080, 25 hình/giây. Xem nhanh cảnh thỏ từ 01:01, cảnh chuyển bóng từ 02:46, điện thoại trong bếp từ 03:14 và nắm tay từ 04:58. Giữ nguyên bản gốc để đối chiếu riêng. Toàn bộ hình trong demo xuất từ mã dựng của dự án.

## Sửa nhanh

- TECHNIQUE_REGISTRY.json nối 24 bài với sáu nhóm mã, mốc tham khảo, hàm dựng, khoảng khung vào và ra cùng tiêu chí kiểm. Khoảng khung bắt đầu ở 0 và không gồm đầu mút cuối. Giữ hai dòng thời gian riêng. Khung thử trong sample.sh dùng thời gian nguồn.
- Chạy bash plates.sh một lần để có ba nền và form.bin nếu không có bộ đệm. Máy Linux cần Blender, ImageMagick với lệnh convert, FFmpeg, G++, libcairo2, Python 3 và NumPy. Mỗi lần sửa môi trường phải thay nền liên quan trước khi chạy nhân vật.
- Chạy bash sample.sh 149 820 1696 1707 1713 1827 4304 5177 7688 để kiểm tra chín dáng. Chạy bash trace.sh rồi python3 rigqa.py để gọi từng tư thế nguồn, kiểm chiều dài và tìm điểm đổi hướng. Các cờ hình học cần xem lại bằng mắt.
- Trên máy có đủ 27 đoạn nhân vật ở new/, chạy python3 incremental.py để xem những đoạn bị ảnh hưởng. Chạy bash quick.sh để thay đoạn theo thay đổi mã hoặc bash quick.sh 6 7 16 để chọn thêm ba bài. Nếu sửa thời gian, cần kiểm lại edit.txt. Chỉ chạy python3 incremental.py snapshot sau khi đã lưu các đoạn mới thành bộ đệm đáng tin cậy.
- Dựng mới từ đầu bằng bash batch.sh 0, bash batch.sh 1 và bash batch.sh 2 lần lượt hoặc ở ba thư mục độc lập, gộp thư mục new/ trước khi chạy bash join.sh. Bản ghép lấy âm thanh và cảnh cận từ R07 trên GitHub có kiểm tra SHA-256. Chạy python3 measure.py DEMO_R09_05m12.mp4 sau khi tạo thư mục qa. Dữ liệu gốc của kênh không cần cho bất kỳ bước xuất phim nào.
- hand3d chứa mã cận tay riêng từ R07. Khi thay đổi cận tay cần xuất lại đoạn đó và điều chỉnh quy tắc giữ nguyên trong verify.py. Thay đổi ở hand3d không tự tác động tới bản ghép đang giữ nguyên các góc cận.
- Quy trình GitHub ở .github/workflows, giới hạn nhánh demo-r09-acting. Các artifact chỉ giữ ngắn hạn. Nếu hết hạn, chạy lại plates09.yml bằng cách cập nhật tệp quy trình hoặc mã nền, dùng ID lượt nền mới trong study09.yml rồi thay đổi rig09/full-request.txt. Đợt vá cần đúng ID bộ đoạn nền và ID ba nhóm diễn xuất. Không chạy vá dựa trên bộ đệm chưa chứa các lần sửa trước.

## Thiết kế

R09 kế thừa Blender để tạo phòng, sân, bếp và lưới. C++ chiếu hình, giải khớp và vẽ nét bằng Cairo. Hướng sáng trên tay áo chuyển liên tục theo góc. Bàn tay xa dùng hình giản lược, giữ ngón trỏ bà và ngón cái cháu ở hai lớp trước sau. Các điểm tiếp xúc được dựng riêng từng cảnh, chưa có mô phỏng va chạm toàn thân.

Chỉ số khớp, ảnh mốc và chất lượng bản ghép là ba lần kiểm riêng. Khung hiển thị khuỷu đổi phía trên màn hình có thể do hướng đưa tay theo chiều sâu. Cần đối chiếu cả tư thế trước và sau.
