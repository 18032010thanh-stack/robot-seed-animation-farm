## R10 • Bàn tay và chuyển động nhóm

Hai tệp MP4 mở trực tiếp, 1920 × 1080, 25 hình/giây, có nhạc nền và mốc chương.

- **CANH_MOI_R10_03m16.mp4** gồm 14 tình huống bổ sung. Mỗi tình huống có một góc cận tay 3D nằm giữa hai cảnh rộng.
- **DEMO_R10_08m28.mp4** giữ bản R09 dài 5 phút 12 giây, xen các cảnh mới vào 14 vị trí. Dấu + đánh dấu chương bổ sung. Đây là bản luyện động tác. Một số tình huống do nhóm dựng phát triển thêm.
- **XUONG_R10.zip** chứa mã nguồn phần bổ sung, bối cảnh Blender, mô hình thân và 70 hình kiểm tra. Tệp ZIP không đặt mật khẩu.

| Đoạn mới | Bản đầy đủ | Cận tay trong bản đầy đủ | Động tác |
|---|---|---|---|
| 00:00 | 00:36 | 00:40 – 00:46 | Mẹ lấy nét hai bà cháu |
| 00:14 | 01:29 | 01:34 – 01:39 | Đón gấu bông |
| 00:28 | 01:54 | 01:57 – 02:03 | Đổi tay quét lá |
| 00:42 | 02:22 | 02:26 – 02:33 | Bà chỉ cách đổi tay trên dây |
| 00:56 | 03:02 | 03:07 – 03:13 | Chuyền khay ở bàn chung |
| 01:10 | 03:56 | 04:00 – 04:06 | Đổi người xách xô |
| 01:24 | 04:25 | 04:29 – 04:34 | Đường bóng giữa hai đội |
| 01:38 | 04:52 | 04:56 – 05:02 | Huấn luyện viên bấm giờ |
| 01:52 | 05:20 | 05:24 – 05:29 | Bạn bè xem tin nhắn |
| 02:06 | 05:46 | 05:49 – 05:56 | Xoay tay rồi chạm nắm đấm |
| 02:20 | 06:27 | 06:31 – 06:37 | Trao gậy tiếp sức |
| 02:34 | 06:53 | 06:56 – 07:01 | Trọng tài hạ cờ vượt rào |
| 02:48 | 07:21 | 07:25 – 07:32 | Đổi tay kéo bánh xe |
| 03:02 | 08:00 | 08:05 – 08:10 | Huy hiệu của đội cứu hỏa |

### Dựng lại

Giải nén gói nguồn, vào thư mục rig10 và chạy `bash rebuild.sh` trên Ubuntu với Blender, Python 3, NumPy, ImageMagick, G++, libcairo2, DejaVu và FFmpeg. Mã lấy bản R09 đã phát hành, kiểm tra SHA-256 rồi dựng 42 đoạn bổ sung. Có thể chạy từng nhóm ở thư mục riêng với N từ 0 đến 6 và TYPE bằng hands hoặc ensemble qua `bash make.sh`. Đưa các đoạn MP4 từ output vào parts rồi chạy `python3 edit.py`. Gói nguồn chứa sẵn các phông và mô hình cần để tránh phụ thuộc vào thời hạn lưu của GitHub Actions.

Blender tạo phông, mô hình thân và hình học ngón tay. Mã C++ và Cairo tạo nét, đổ bóng và ghép các lớp. FFmpeg ghép cảnh, thêm mốc chương và phối lại nhạc nền R09. Tệp plan.py ghi mốc gợi ý để tìm đoạn tham khảo gần nhất, không phải bản chép nguyên cảnh.

