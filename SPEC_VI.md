# Every Guy’s Dream House • Bản dựng theo góc quay gốc

Đầu vào là video mcugfVT5RhY và hướng dẫn render GitHub. Phần mềm dùng cho dựng và render gồm Python 3.11, Blender 4.3.0 qua bpy, Cycles CPU, OpenCV 4.10 và FFmpeg. Video dọc 1080 × 1920, 24 hình/giây, 599 khung. F000 là khung 1 của Blender. Tính giây bằng cách chia số khung cho 24. Đường hình dài 24,9583 giây. Đường tiếng của tệp gửi dài khoảng 25,008 giây.

## Cách dựng và giới hạn thực tế

Đây là bản dựng lai theo hình ảnh. Nét vẽ nhân vật, chữ, hoa văn, ánh sáng, phản xạ, bụi, phần lớn hình dáng nhìn thấy của nhà và xe đến từ chính đoạn phim. Các vùng ảnh lấy từ video có ảnh hưởng lớn đến độ giống. Không dùng MP4 tham chiếu làm một dải video trong trình dựng phim. Blender nhận hai bộ texture theo thời gian, lưới có độ sâu và mô hình nhập. Dữ liệu không đủ để tạo bản sao 3D độc lập có thể tự do đổi góc máy, nguồn sáng, tư thế hoặc nội dung chữ. Các mẫu nhập khác xe và nhà trong video. Những phần khuất là ước lượng.

1. extract.py xác minh SHA-256 đầu vào, chọn 219 khung mốc, phân vùng màu và nét mực, tách nền, tính chuyển động quang học DIS và tìm vùng vừa lộ. Các ô 8 × 8 pixel lưu vectơ chuyển động chính xác tới 1/16 pixel. Vùng thay đổi nhận hình vẽ, phản xạ và chi tiết trực tiếp từ từng khung. Không cần tải lại nguồn để chạy phần dựng từ các bộ texture đã lưu.
2. stage.py xác định hướng nhìn, tiêu cự, vị trí máy và các bề mặt theo phối cảnh. Thông số theo mét và mm là nghiệm ước lượng. Các lưới chia theo chiều sâu, dựng từ đỉnh chiếu ngược và tọa độ UV. Không có đo đạc thực địa hoặc thông số máy gốc.
3. supply.py và catalog.py lấy, kiểm tra và nhập dữ liệu glTF. Collection thử có 22 mẫu. Bản phim dùng hai bản xe Car Concept, lốp, vành gỉ, túi rác, đá, lon cũ, hộp dụng cụ, hai mẫu nhà và đồ nội thất vào những đoạn nhất định. Vỏ xe được chiếu hình theo góc nhìn nên dáng GT-R và xe trắng nhìn thấy chủ yếu từ texture. Mẫu xe thật không phải GT-R hoặc NSX. Mẫu có mái xanh chỉ làm khối đỡ, không giữ màu hoạt hình.
4. render.py dựng lại từng trạng thái 3D, đặt máy và gắn các lớp ảnh. Vật liệu Emission giữ phần ánh sáng đã có trong hình. Với mô hình bổ sung, độ sáng được biến thiên nhẹ theo pháp tuyến bề mặt. Không có giải pháp chiếu sáng PBR độc lập cho toàn bộ phim. Các đường viền, nét mặt, phụ đề, hiệu ứng nhòe và lóe sáng sử dụng hình trích xuất. Cycles 1 mẫu với lớp màu đã mang ánh sáng, không khử nhiễu để tránh hỏng nét mực.
5. assemble.py ghép 9 đoạn theo thứ tự, kiểm tra số khung, kích thước và tốc độ. audit.py kiểm tra theo thời gian, giải mã màu và đo lại bản giao. 14 tệp .blend trong 9 gói negative là trạng thái tại từng khung F004, 018, 043, 134, 215, 267, 377, 469, 496, 516, 535, 555, 574 và 585. Có keyframe máy quay nhưng cần chạy mã để cập nhật cảnh và texture theo thời gian.

## Bảng dựng

| Khung | Diễn xuất, dựng cảnh và góc nhìn | Vật liệu, ánh sáng và âm thanh |
|---|---|---|
|000–010|Lưng áo đỏ phía trái. Lô đất trống rồi nhà đầu hồi nhỏ xuất hiện từ 002. Giữ trục nhìn ngang đường, máy 29 mm.|Nhựa đường, vỉa hè, tường xám, mái dốc, hiên có cột, cửa cong. Nắng trời xanh, tiếng chuyển nhanh và chạm đất.|
|011–034|Cận nhân vật giữa công viên, tay bắt chéo, nhướng mày, nhắm mắt rồi nhếch miệng. Tiến nhẹ 47–49 mm.|Cây và cỏ nhòe, nét viền đen giữ nét. Thoại “Nah”, “too small”.|
|035–052|Ra lại đường. Từ 039 thấy đáy biệt thự, 040 lao xuống, 041 che hẳn nhà trước. Kéo lùi 31–26 mm, cột đèn sát phải.|Đá sáng, lan can, cửa vòm tối, mái xám viền phào. Tiếng va theo nhịp hạ.|
|053–067|Trở lại nhân vật. Lật một bàn tay lên, nheo mắt, cười, hạ cổ tay. Cận 44–45 mm.|Nền cây, tay màu da và tay áo đỏ tách rõ. Thoại “too big”.|
|068–084|Lia rất nhanh từ dinh thự tới nhà hộp. Giữ người ở tiền cảnh. Đạt góc nhà mới khoảng 078. Máy 27 mm.|Nhòe ngang ở giữa cú lia. Mảng trắng đua ra, kính lớn, nan gỗ và hàng rào.|
|085–116|Tháo tay khoanh, xòe hai lòng bàn tay, nhún vai. Nụ cười chuyển thành biểu cảm dứt khoát. Máy 40–42 mm.|Ánh sáng ngoài trời. Phụ đề “not my style”.|
|117–160|Tiến chéo về góc kho, 20–24 mm. Từ khoảng 140 nhân vật hòa lên mặt kho, sau đó nền đổi dần thành công viên.|Tôn than chì, cửa cuốn, cửa phụ, dây điện, kính phân ô, vạch đôi vàng. Trời chuyển tím hồng, nhạc đổi cảm xúc.|
|161–183|Chính diện, mắt long lanh và cười lộ răng. Hạ cánh tay, giữ chân máy 35–36 mm.|Hậu cảnh cây, cột đèn nhòe. Thoại “It’s perfect”.|
|184–198|Nhắm mắt nghiến răng, phóng vào kho. Máy lùi vượt ngưỡng cửa, tay đưa về phía trước rồi thả xuống. 29–38 mm.|Bóng cửa lướt qua đầu. Nền mờ hướng tâm và tiếng chuyển động nhanh.|
|199–247|Máy 21–23 mm đi sâu, lệch nhẹ theo chiều dài kho. Xe gỉ bên trái, máy và đồ bỏ bên phải, đống vụn che nền.|Mái thủng, dây leo, gạch, bê tông ám vàng, bụi nâu xám. Ba nhịp “Oh”, “my”, “God” có tiếng vang.|
|248–261|Máy cao nhìn chéo, 24–29 mm. Quỳ xuống, hai tay từ trước ngực mở ra ôm đầu, cười lớn.|Thân xe hoen gỉ sát sau người. Tiếng “jackpot!” nhấn vào tư thế quỳ.|
|262–281|Toàn kho, 19–21 mm. Người áo đỏ chạy qua các đống vụn theo nhiều hướng và đổi kích thước theo chiều sâu.|Phế liệu, lốp, lon và máy hỏng. Nhạc và tiếng dọn đồ tăng tốc.|
|282–326|Mặt sàn lộ từ 282. Bật nhảy, kéo, di chuyển thân xe, thu dọn cụm động cơ rồi xử lý tường.|Giảm dần lớp vật liệu bẩn. Sàn bê tông và tường sau hiện rõ, cửa sổ phải giữ đúng phía.|
|327–365|Dọn mái và xà. Mái sáng trắng 335–337, đóng trần, ốp tường, bổ sung đèn rồi lóe trắng 357–365.|Ánh sáng xuyên mái chuyển thành ánh sáng thanh treo. Giữ cả phần tiêu đề bị nhạt theo chớp.|
|366–412|Góc hai người tại cửa phụ, áo xanh bên trái, áo đỏ dựa ở phải. Bạn chỉ vào ngực rồi chỉ sang kho. 24–26 mm.|Tôn đen và bóng nắng chéo. Câu “BRO! You said you got a new house!” chia theo nhịp nói.|
|413–431|Máy cao từ cửa nhìn xuống 19 mm. Người áo xanh xòe hai tay, áo đỏ một phần bị khuất sau mép tường.|Bóng đổ dài trên nền xi măng. Câu “What IS this?!”.|
|432–444|Cận 33 mm người chủ đứng bên phải, cười và đưa điều khiển ra bằng tay, bấm nút đỏ.|Mặt cửa tối và vệt nắng cạnh chân. Tiếng bấm nối sang mô tơ.|
|445–474|Máy thấp 27–29 mm tiến gần. Thanh dưới cửa cuốn nhấc lên từng nhịp, lộ bánh, cản, đèn rồi cánh gió. Chủ nhà mép phải.|Xe trắng trái, xe graphite phải nếu nhìn từ ngoài. Bê tông trước cửa và bóng dây. Giữ tiếng cửa mở.|
|475–504|Máy rộng 20 mm qua góc sau xe graphite, đổi vị trí ngang. Nhìn thấy bánh dự phòng, giàn tập và bàn làm việc.|Sơn kim loại xám, viền đỏ, đèn tròn, cánh gió tối. Đèn trần thẳng và phản xạ trên kính.|
|505–530|Nhìn ngược từ trong kho ra cửa, xe xám ở trái, trắng ở phải. Hai người nhỏ ở giữa, máy 19–20 mm.|Nội thất đỏ, cản thể thao, đèn thanh đôi, cửa cuốn tối. Nhạc phô diễn.|
|531–547|Lia qua giàn tạ, ghế đẩy và các tầng tạ tay. Mũi xe ở cạnh gần, góc rộng 24 mm.|Thảm cao su đen, kim loại, bê tông, đèn trắng.|
|548–563|Tiến nhẹ vào góc giường. Góc chéo thấy hai gối, chăn nhăn và đầu giường, 24 mm.|Chăn xám, khung thấp, sàn sáng sát thảm đen.|
|564–580|Dịch dọc bàn làm việc sát khung cửa nhà xưởng, 24 mm. Màn hình, đồ điện tử, loa và ghế xoay.|Màn hình xanh nhạt, bàn than chì, cửa kính chia ô.|
|581–598|Đổi góc nhìn qua ghế tập, tạ gần máy. Hai người vung tay vào nhau. Khung 588–590 đảo sắc, 591–593 đổi cực, 594–596 lóe mạnh, 597–598 trả màu khi tay chạm.|Tiếng đập tay và hiệu ứng va. Đoạn này có chớp đen trắng nhanh. Giữ nhịp và số khung khi kiểm tra.|

## Nhân vật và đồ họa

Chủ nhà có tóc nâu góc cạnh, da sáng, hoodie đỏ hai sắc, quần xám, giày trắng. Người bạn có da nâu, tóc đen, áo polo xanh ô liu và quần xám. Các lớp đầu, thân, tay chân được phân vùng bằng nét mực, màu và cửa sổ theo cảnh. Không có bộ xương hay khớp ngón tay độc lập. Miệng, mắt và chuyển động tay được bảo toàn từ hoạt họa đầu vào. Nhãn vàng trên cao có hộp bao 640 × 86 tại (220,284). Phụ đề chữ trắng viền đen gần y=1288. Không có văn bản thay thế bằng font khác.

## Chạy lại

Mã và dữ liệu dựng hình ở [nhánh phim](https://github.com/18032010thanh-stack/robot-seed-animation-farm/tree/1a04b21d7295fe1dccf225adfa835d0686d5adb2). Cài các phiên bản được ghi trong workflow house.yml. Cú pháp python render.py 2 0 84 tạo các khung 000–084. Chia các đoạn tại 000, 085, 161, 220, 262, 327, 413, 475 và 531. Dùng thư mục riêng cho mỗi lần chạy song song. Gom segment*.mp4 vào parts/ rồi chạy python assemble.py. Tham khảo CREDITS.md trước khi dùng lại mẫu. Tài nguyên tham chiếu không được chuyển thành CC0 theo giấy phép của mô hình đi kèm.
