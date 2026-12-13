# Per Floor • Báo cáo sản xuất

**Thời lượng 27,000 giây · 648 khung hình · 1080 × 1920 · 24 fps**

Một anh chàng chê hai gara rộng rồi chọn một nhà kho một cửa. Anh lắp sàn nâng. Khi người bạn bảo chỉ đỗ vừa một xe, anh thừa nhận điều đó đúng với mỗi tầng. Cú ném chìa B3 biến phần khoe gara thành món quà. Thoại tiếng Anh ngắn, chữ trắng viền đen và tiêu đề vàng giữ lối kể của video tham chiếu. Có thể xem câu chuyện không cần tiếng.

## Tệp bàn giao

- delivery/Per-Floor.mp4 là bản xem chính. Mở delivery/Edit.blend với media cùng thư mục bằng Blender 4.3. Các đoạn hình đã ghép được chia tại mốc dựng và có tiếng stereo. Để thay diễn hoạt, chỉnh action.py, ink.py và chạy lại bước ghép.
- Actors.blend chứa tám mẫu hoạt họa Grease Pencil, 128 hình. Bộ rig điều khiển nét nằm trong ink.py. Trong plates/ có 15 cảnh Blender, gồm cả hai cảnh kiểm chứng. Một tệp là animation chìa khóa có đường cong quay gốc. Các tệp còn lại là trường quay với khối, vật liệu, nguồn sáng và camera.
- Các ảnh nền đã render, 27 ảnh chìa khóa nền trong, chín câu thoại, tài nguyên vật liệu, mô hình và phông chữ có trong dự án. Thư mục audio/ có các stem nhạc, hiệu ứng và thoại trước khi giảm nhạc, trộn và giới hạn đỉnh. Giữ bản mix.wav để tái hiện kết quả phối cuối cùng.
- DESIGN.md và STORY.md trình bày phân tích, cân nhắc bốn lựa chọn, thời gian biểu và kế hoạch. validation/ có dữ liệu so sánh, clip thử, ảnh và nhật ký. Tệp Doi-chieu.html được giao riêng vì có hình trích từ video đầu vào.
- README.md giải thích cách dựng lại và thay từng phần. CREDITS.md nêu nguồn, điều kiện sử dụng và giới hạn quyền.

## Ba vòng kiểm định

**Vòng 1 · Hình và bố cục.** Đối chiếu 86 khung với ba đoạn gốc ở cùng timestamp. Đã sửa góc cổ tay, thời điểm khép miệng và độ lớn chữ. Kiểm tra nếp cửa, hình dáng khối kiến trúc và vật liệu xe. Phát hiện cây gần máy có lá hình tứ giác quá rộng, cảnh sau bị chi phối bởi cành trụi lá của HDR. Tách nền trời trực tiếp khỏi nguồn sáng, giảm chiều ngang phiến lá và thêm hàng rào, công trình lân cận. Render lại ba ngoại cảnh trên GitHub. Xem các con số trong validation/COMPARISON.md.

**Vòng 2 · Chuyển động và tiếp xúc.** Kiểm tra bản dựng đầu dài 27 giây. Cảnh bê thùng có hai lượt vẽ tay, đường chân cắt ngang đống hàng và mỏ siết thiếu vật đỡ. Bản sau khóa tay chạy khi bê thùng, điều chỉnh trục chân và điểm đặt bóng, bổ sung cột thép ở cận cảnh. Bàn tay bấm nút nhắm vào vị trí chiếu từ camera 3D. Chìa khóa quay bằng 27 hình Cycles nền trong, tâm chìa có quỹ đạo parabol giữa hai bàn tay. Dữ liệu continuity.csv chỉ dùng làm gợi ý vì viền tay cũng có màu đen như vỏ chìa. Việc kiểm tra điểm trao nhận sử dụng cả chuỗi hình.

**Vòng 3 · Phim và tiếng.** Cắt theo nhịp nửa giây ở 120 BPM, ngắt nhạc trước câu Per floor, tăng âm trầm khi tới B1 và thêm tiếng móc khóa khi trao quà. Kiểm tra toàn bộ MP4 đã nén theo thời gian, thay đổi liên khung và âm lượng. Không thay nhịp phim gốc bằng cách kéo giãn tiếng gốc. Tất cả âm dùng trong phim được tạo mới.

- MP4 H.264, pixel yuv420p, AAC stereo 48 kHz. FFprobe báo hai luồng đều dài 27,000 giây. Bộ giải mã trả thêm 8 ms mẫu đệm ở đuôi AAC. Không thấy khung toàn đen, toàn trắng hoặc đỉnh mẫu vượt 0 dBFS. Đỉnh thực −1,3 dBTP, độ lớn tích hợp −12,2 LUFS, khoảng biến thiên 3,0 LU.
- Đầu ngón tay tại f360–363 cách điểm chiếu nút khoảng 3,6 đơn vị trên ảnh phân tích 540 × 960, tương ứng khoảng 7,2 px đầu ra. Các khung thay đổi rất ít ở f361–363 rơi vào lúc ấn giữ, f443 và f497 là cuối cú tiến máy. Chênh lệch khung lớn khi xuống tầng nằm trong chuyển động dọc đã định.
- SHA-256 của MP4 là `5b6312d26e94219581f93b174637b7c0a6299113347de4d4f316fdf5e782d786`.
- [Lần xuất MP4 và tệp dựng](https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/49102643894) · [Thư viện tư thế](https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/49102660447) · [Nhánh dự án](https://github.com/18032010thanh-stack/robot-seed-animation-farm/tree/dream-house/after-hours).

## Tài nguyên và thời gian

Bắt đầu phân tích khoảng 10h42 UTC ngày 13/12/2026. Bản phim sau chỉnh xuất lúc 11h16. Kiểm tra mở lại hoàn tất lúc 11h20. Tổng thời gian đến lúc đóng gói khoảng 39 phút, gồm chờ hàng đợi và kiểm tra. Tổng thời gian máy của 21 job GitHub trên nhánh công khai là 1.533 giây, tức 25 phút 33 giây, đo từ bước đầu đến lúc kết thúc từng job. Có job chạy đồng thời. Đây không phải số phút tính tiền hay số credit.

[Kết quả kiểm tra tệp Blender trên máy mới](https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/49102944521) ghi nhận 17 tệp mở được, không thiếu đường dẫn media được kiểm tra, đủ 128 khung Grease Pencil, 22 đoạn hình liên tục từ khung 1 đến trước 649 và một lớp tiếng phủ cùng khoảng. Xem validation/blender-audit.json.

Dùng GitHub Actions Ubuntu, Blender 4.3.0 qua bpy, Cycles CPU 5–8 mẫu tùy trường quay, denoise, Cairo, Pillow, NumPy, SciPy và FFmpeg. Máy thử công khai báo 4 CPU logic và khoảng 15 GiB RAM. Không có số đo RAM đỉnh. Việc đọc tệp, phân tích hình và tiếng, viết mã, chuyển kết quả và đóng gói thực hiện trong workspace. Tất cả hình và đoạn phim dựng mới, kể cả thử nghiệm, được kết xuất trên GitHub. Không có dữ liệu xác nhận số credit Codex hay hóa đơn GitHub từ phiên làm việc này.

GitHub không cho tạo kho mới. Kho riêng đã chặn chạy do thanh toán hoặc hạn mức trước khi cấp runner. Sản xuất chuyển sang nhánh độc lập dream-house/after-hours trong kho công khai robot-seed-animation-farm, không sửa nhánh mặc định. Bảng runs.csv chỉ tính các job thuộc nhánh sản xuất công khai. Có lượt hủy khi thiếu ngoại cảnh, lỗi trùng tên hàm, tiếng bị ghi quá mốc cuối và lỗi giao diện khi ghi tệp dựng. Các bước hỏng đã được khắc phục và xuất lại. Hai tệp đầu vào không nằm trong kho này.

## Những điểm còn khác video mẫu

Hậu cảnh dùng vật liệu và ánh sáng 3D nhưng ít chi tiết tự nhiên hơn ở cây và mặt đường. Phần lớn chuyển động máy là dịch, phóng và chuyển lớp trên nền Cycles. Các tầng sử dụng chung một mẫu xe với biến thể sơn và góc đặt. Chuyển động xuống tầng mô phỏng bằng ghép lớp, không có mô phỏng vật lý thang máy. Bóng nhân vật và vật cầm là lớp ghép, không tương tác tia sáng đầy đủ trong Cycles. Nét mặt nghiêng, cấu trúc bàn tay, chu kỳ chạy và một số pha nhấc đồ có tính ước lệ. Độ mở môi theo năng lượng thoại, chưa phân biệt chính xác từng âm vị. Âm thoại tổng hợp khác chất giọng bản tham chiếu. Kết quả có số đo kỹ thuật và ví dụ đối chiếu, không có cơ sở để tuyên bố tương đương hoàn toàn về chất lượng hoặc phong cách với bản gốc.

Quyền phát hành tạo hình gốc cần được người đặt hàng xác nhận. Mẫu xe và phông chữ kèm thông tin tác giả, giấy phép và điều kiện trong CREDITS.md. Không dùng các tệp trích đối chiếu để phát hành thương mại.
