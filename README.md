# After Hours • Blender 4.3 / ink compositing

[Watch the film](delivery/Per-Floor.mp4) · [Báo cáo](BAO-CAO.md) · [Kiểm định](validation/COMPARISON.md) · [Dựng phim](delivery/Edit.blend)

The current production branch is isolated from other projects. All scene construction, Cycles output, frame animation, audio synthesis, compositing and encoding are run on GitHub-hosted Linux runners. Do not run rendering locally.

- DESIGN.md records the timing study, stylistic measurements and test plan.
- stage.py and props.py build editable sets using Blender Python. Units are metres.
- ink.py is the 2D rig. The frame function draws each pose from paths, independently of previously rendered images.
- edit.py controls typography, camera crops and RGB pipes to FFmpeg.
- study.py plays f11–34, 53–67 and 366–412 in order at 24 fps. Stage renders are independent of the reference.
- For offline inspection only, use `python compare.py original.mp4 motion-study.mp4 compare.html` and `python metric.py original.mp4 motion-study.mp4 paired.csv`. These read the original, which is not in this repository. Do not publish the local comparison HTML.
- inspect_cut.py accepts a master and requires ffmpeg and ffprobe on PATH.
- CREDITS.md includes third-party materials and character rights notes.

## Tái sử dụng

Tải toàn bộ nhánh thay vì tải lẻ tệp Blender để giữ đường dẫn tương đối. Dùng Blender 4.3.0. Nội dung của nhánh này độc lập với dự án trên nhánh mặc định.

1. Mở delivery/Edit.blend cùng thư mục với Per-Floor.mp4 và mix.wav để xem và cắt lại. Timeline bắt đầu ở 1. Số khung trong tài liệu và mã tính từ 0. Tệp dựng dùng các đoạn đã ghép hình. Muốn đổi hoạt họa, sửa action.py hoặc ink.py rồi chạy lại bước ghép.
2. Mở Actors.blend để chỉnh các nét Grease Pencil trong thư viện tám động tác, 16 khung mỗi động tác. Đây là thư viện tư thế chuyển từ rig sang nét có thể chỉnh, có thể sai khác ở điểm nối, fill và độ rộng nét. Nguồn nhân vật dùng trong phim là đường cong và lịch chuyển động bằng mã.
3. Mở plates/*.blend để thay camera, vật liệu hoặc hình học. Ảnh nền đi kèm là đầu ra của các cảnh này. Mỗi cảnh dùng film gate dọc. fob.blend chứa vòng quay 27 khung với nền trong. assets/ và fonts/ nằm cạnh plates/. Giữ các thư mục ở vị trí này. Nếu thay font, dùng một font có quyền phân phối tương thích.
4. Hệ dựng dùng GitHub Actions trên nhánh dream-house/after-hours. Thay nội dung cut.queue và push để ghép lại từ plates/ và plates/lines/. Thay đổi code kèm thay đổi queue trong cùng commit. File collect.py ưu tiên dữ liệu lưu trong git. upstream.json chỉ dùng cho khâu khôi phục tạm lúc sản xuất. Không cần tải lại asset bên ngoài để dựng bản đã lưu.
5. Để thay một nhóm cảnh, ghi tên nhóm và các khóa sau vào sets.queue, mỗi dòng một nhóm. Cập nhật group trong sets.yml cho trùng, push rồi lấy kết quả từ artifact cùng tên. Khóa hỗ trợ là double, triple, shed, lawn, work2, work1, work0, panel, floor1, detail1, floor2, floor3, keyring. Với keyring, sao chép cả 27 PNG và tệp blend. Đưa kết quả đã kiểm định vào plates/ trước khi đổi cut.queue. Thay voice.queue để tổng hợp lại các câu trong lines.json. Thay pencil.queue để tạo lại thư viện tư thế.
6. Thay queue để chạy bài thử. Dùng bản gốc tại chỗ với compare.py để kiểm tra. Bản đối chiếu chứa khung tham chiếu chỉ có ở tệp bàn giao trực tiếp. Không đưa tệp HTML đó lên kho công khai.

### Kinh nghiệm sản xuất

- Khi khung bị cắt ngón tay, hiệu chỉnh đồng thời bán kính xoay, điểm cổ tay và biên an toàn ở cả tư thế cực đại. Giảm kích thước nhân vật chung có thể làm lệch các điểm mốc khác.
- Đặt chuyển động camera trước khi chèn chữ. Tiêu đề và lời thoại cần đứng yên khi máy dịch chuyển. Các chuyển động trên ảnh nền trong bản dựng là cắt cúp hoặc chuyển lớp, không tái tính phản xạ như máy 3D di chuyển.
- Dùng gốc thời gian nguyên và 2.000 mẫu âm thanh trên mỗi khung ở 48 kHz. Biên độ RMS điều khiển độ mở miệng. Xem kỹ nguyên âm kéo dài, khoảng dừng và nhịp nhắm mắt.
- Tách nhóm cảnh có cấu tạo độc lập. Không dùng tên trùng nhau cho bộ tạo cảnh và bộ tạo vật thể. Giữ kết quả thành công khi một nhánh matrix hỏng.
