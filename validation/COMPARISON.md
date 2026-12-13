# Kiểm tra chuyển động trên ba đoạn tham chiếu

Đánh số từ 0. Các cặp trong first-pass.csv và measurements.csv được đo trên luồng H.264 đã giải mã, không dựa trên ảnh chụp lẻ. Mỗi tệp có 86 hàng tương ứng 86 khung gốc. Mốc thời gian ở cột time tính bằng giây theo tần số hình 24 Hz. Bản đối chiếu ngoại tuyến dùng cùng danh sách khung. Ảnh trích chỉ phục vụ đối chiếu ở phía trái. Phía phải là đầu ra của pipeline trên Actions, không dùng điểm ảnh gốc. 

| Khoảng | Quan sát trực tiếp | Đo qua cả đoạn |
|---|---|---|
|11–34, 0,458–1,417 s|Tay phía trước vòng qua áo, mắt chuyển sang nhắm, môi khép răng ở f27. Bản đầu cho miệng tròn khi bản gốc đã khép.|Sai lệch tuyệt đối trung bình trục dọc của trọng tâm mặt nạ màu da từ 17,7 px xuống 10,0 px. Trọng tâm áo trên trục dọc từ 55,0 xuống 32,9 px.|
|53–67, 2,208–2,792 s|Bàn tay mở xoay quanh cổ tay. Bản đầu chạm viền trái ở f64, bản sau giữ được ngón tay. Góc nhìn lòng bàn tay vẫn đơn giản hơn mẫu.|Sai lệch trung bình dọc của áo từ 17,9 xuống 8,8 px, ngang từ 36,1 xuống 32,5 px. Sai lệch ngang vùng da tăng nhẹ từ 6,2 lên 6,5 px.|
|366–412, 15,250–17,167 s|Hai nhân vật cạnh cửa, áo đỏ tựa lệch, áo xanh hướng về người nghe. Bản dựng còn thẳng vai hơn và thiếu khoảng tối do người đổ lên vách.|Sai lệch ngang vùng da khoảng 34,5 px. Chuyển động chung đoạn dựng nhẹ hơn mẫu.|

## Cách đọc

metric.py giải mã ở 270 × 480, nhân bốn tọa độ để quy về khung 1080 × 1920. Mặt nạ đỏ và da dựa vào ngưỡng RGB và vùng hình, nên có thể lẫn ngón tay hoặc vật cùng màu. Đây là phép đo bố cục, không phải định vị xương. Delta là trung bình chênh lệch tuyệt đối kênh màu hai hình liên tiếp ở vùng dưới 1/4 phía trên khung hình, gán 0 ở đầu mỗi đoạn. Delta trung bình bản gốc và lần hai lần lượt là 1,76 và 3,08 ở đoạn khoanh tay, 3,05 và 3,79 ở đoạn lật tay, 3,49 và 2,63 ở đoạn hai người. Delta bị ảnh hưởng bởi nền, chữ và máy quay. Không dùng chỉ số này để khẳng định phần trăm tương đồng hoặc chuyển động giống hệt.

## Liên kết bằng chứng

- [Nền Cycles](https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/49100270893)
- [Thử chuyển động lần đầu](https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/49100522959)
- [Thử sau khi sửa](https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/49101042656)
- Bản kiểm tra lần hai lưu cả ở đây dưới tên motion-study.mp4. Các artifact tạm thời có thời hạn 7 ngày. Tệp trong git không phụ thuộc vào thời hạn này.
