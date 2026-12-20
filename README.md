# WILLFORGE v2

Nhánh độc lập cho các phim người que. Chỉ kế thừa chuyển động **RUN**. Tập Wings nằm trong stories/wings.json. Chỉ commit có tiền tố Wings | board hoặc Wings | picture mới yêu cầu dựng ảnh hoặc phim trên GitHub.

## Tư liệu gốc

- Chuẩn hình ảnh và cách kể mặc định là [Don't Follow the Crowd](https://www.youtube.com/shorts/87qHBPt6mJ4). Chủ đề thay đổi theo từng tập.
- [Đoạn chạy đã chọn](https://raw.githubusercontent.com/18032010thanh-stack/robot-seed-animation-farm/wf-cycle-ep04/Walk-Run-Jump.mp4) từ giây 5 đến trước giây 8, khung 300–479. [Mã gốc](https://github.com/18032010thanh-stack/robot-seed-animation-farm/blob/96cf10baf4b4d6b184d3db4878166db0369a3ed1/ep4.py) dùng bước 80, tốc độ 240 đơn vị/giây, 60 hình/giây. Chỉ giữ tọa độ chuyển động. Kiểm tra 13 điểm mỗi khung với dữ liệu gốc làm tròn 6 số thập phân.
- Mọi động tác khác, ngoại hình, bối cảnh, đạo cụ, âm thanh, hiệu ứng, máy quay và công cụ dựng sẽ được làm riêng theo nhu cầu kịch bản mới. Không tự nạp thư viện cũ.

## Tách chủ đề khỏi phong cách

Chọn một mâu thuẫn chính. Các nhóm dưới đây dùng để phân loại bản thảo, chưa phải danh sách phim đã duyệt.

| Mã | Câu hỏi khi viết |
| --- | --- |
| society | Sức ép nào khiến nhiều người cùng làm một việc? |
| discipline | Người này phải bỏ lợi ích tức thì nào? |
| money | Tiền thay đổi lựa chọn của ai và đến mức nào? |
| human-nature | Khi lợi ích đổi, người đó có giữ lời? |
| mindset | Niềm tin nào bị sự kiện trước mắt bác bỏ? |
| life | Sau quyết định này, điều gì không thể lấy lại? |
| competition | Hai đối thủ hiểu luật khác nhau ở đâu? |

## Phong cách mặc định

Trong mẫu, băng đỏ được trao trước lúc có nguy hiểm. Khán giả thấy vực trước nhân vật. Khi băng được tháo, người xem hiểu vì sao nhân vật đổi hướng. Góc cao cuối phim mới cho thấy việc đó lan rộng đến đâu. Dùng cách sắp thông tin ấy để phân tích từng cảnh. Tránh lặp lại băng mắt hoặc vực sâu một cách máy móc.

Giữ nền đen than có lớp xa gần, nhân vật mảnh đầu tròn, đám đông xám lùi vào nền, chủ thể trắng. Đỏ cần mang thông tin cụ thể. Ánh sáng cục bộ tách hình. Bám ngang khi cần đọc dáng, cận để thấy một quyết định, toàn cảnh khi cần cho thấy quy mô hoặc hậu quả. Giữ nguyên cỡ khi góc mới không cung cấp thêm thông tin.

## Từ ý tưởng tới duyệt

1. Viết câu hỏi chính, hình cuối, mục tiêu của từng người hoặc nhóm và chuỗi hành động. Với từng lựa chọn, ghi điều nhân vật nhìn thấy, điều khán giả đã biết, phương án dễ nhất và lý do loại nó. Nếu bỏ một thử thách mà câu chuyện vẫn y hệt, cắt nó.
2. Lưu bản thảo trong `stories/<tên>.json`. Xem mẫu cấu trúc tối giản trong `test_story.py`. Mỗi nhóm xuất hiện qua `enter` cần có `responses` ở từng nhịp đến khi rời cảnh. Ghi `sees`, `choice`, `why`, `visible_cue` và `action` (act, wait hoặc leave). Nếu đứng nhìn hoặc rời đi, ghi thêm `why_not_help`. Dùng `sets_up` và `uses` cho cơ chế cần giới thiệu trước.
3. Chạy `python3 -B -m unittest -v` và `python3 -B story.py`. Máy chỉ kiểm tra cấu trúc và dữ liệu chạy. Một câu điền đủ trường vẫn có thể vô lý. Người đọc phải chỉ được cảnh nào chứng minh từng lý do. Không tính lời giải thích ở mô tả video.
4. Duyệt câu chuyện trước khi dựng. Kiểm tra storyboard không chữ, không nhạc. Người xem phải kể được ai muốn gì, vì sao họ hành động như thế, điều gì đã đổi và kết cục do ai tạo ra. Ghi rõ phần nào chưa được xem. Chỉ render trên GitHub khi đã có yêu cầu và mã dựng mới.

**Ca kiểm tra quan trọng** — Khi một nhóm được cứu, điều gì ngăn họ quay lại giúp người đã cứu mình? Nếu phim chưa cho thấy câu trả lời mà chỉ trông chờ người xem tự đoán, sửa tình huống hoặc bỏ nó.

### The Price of Fitting In

Khi người đầu tiên mất cánh, máy quay lùi để thấy khe cửa vừa đủ cho người đã mất cánh. Con chim mở ra đường trên đỉnh tường trước khi nhân vật trắng thử bay. Cuối phim quay lại đúng vị trí lưỡi cắt. Cánh của người kế tiếp vẫn còn. Đã kiểm tra 24 khung ở bản storyboard 4ecd991. Thu hẹp hình chiếu cánh xa tại mặt tường để tránh chồng lên tháp.
