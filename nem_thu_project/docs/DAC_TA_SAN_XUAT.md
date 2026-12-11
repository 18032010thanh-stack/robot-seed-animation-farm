# ĐẶC TẢ SẢN XUẤT — LÚ GÌ THÌ LÚ… VẪN PHẢI NẾM TRƯỚC

**Phiên bản:** 1.2 · **Ngày:** 11/12/2026 · **Dự án:** `nem_thu_project`  
**Mục tiêu:** một video dọc tiếng Việt có giọng TTS mới, nền parkour voxel 3D nguyên bản, được kiểm hình và chuyển động rồi render qua GitHub.  
**Ưu tiên của người dùng:** chất lượng đồ họa, chuyển động, bối cảnh và độ tin cậy của code; phải kiểm bằng hình thực tế, không suy ra chất lượng từ việc script chạy thành công.

## 1. Phạm vi đã xác định từ video người dùng gửi

Video nguồn là góc nhìn thứ nhất chạy và nhảy qua hang/hẻm núi voxel có dung nham, phía trước đặt thẻ kể chuyện màu trắng. Nội dung thẻ xuất hiện dần theo từng đoạn; cuối cùng đổi sang một bình luận chốt câu đùa.

**Video nguồn không diễn cảnh vợ, chồng hoặc bác sĩ bằng nhân vật 3D.** Không có bệnh viện trong môi trường nhìn thấy. Những người và hành động bóc quýt chỉ được nhắc trong lời kể bằng chữ. Vì vậy dự án này dựng tuyến parkour và kể chuyện bằng chữ/giọng đọc, đúng cấu trúc quan sát được từ video.

### 1.1. Nguồn kiểm chứng trong dự án

- Video người dùng cung cấp: `YTSave.to_Shorts_Media_4cAA8_chd7M_lú-gì-thì-lú-vẫn-nhớ-bắt-chồng-nếm-thử-trước-xem-ngon-không-threads-shorts-loith_001_1080p.mp4`.
- Phân tích hình: `reference_analysis/REFERENCE_ANALYSIS.md`, ba contact sheet, các frame đầy đủ tại 27 và 28 giây.
- Chữ và mốc nguồn: `reference_analysis/source_text_and_timing.json`, `reference_analysis/card_intervals.json`.
- Script đọc mới: `audio/story.json`; bộ tạo giọng: `audio/generate_audio.py`; thời lượng thực tế: `audio/generated/audio_timing.json`.
- Hướng dẫn vận hành đã đọc: `GITHUB_RENDER_CONTROL_V11_CODEX.zip`, `GITHUB_RENDER_CONTROL_V11_VALIDATION.zip`, hướng dẫn Blender của repository và `infra_analysis/INFRA_FINDINGS.md`.

Những nhận xét về nguồn trong tài liệu này dựa trên hình đã xem và metadata file. Chữ đã được chép trực tiếp từ ảnh; chưa có bản ASR xác nhận từng từ của âm thanh nguồn. Dự án không dùng lại audio hoặc hình nền nguồn để giả làm kết quả dựng mới.

### 1.2. Phân biệt điều quan sát được và lựa chọn sản xuất mới

| Hạng mục | Video nguồn đã quan sát/đo | Lựa chọn cho video mới |
|---|---|---|
| Hình thức | POV parkour voxel và thẻ chuyện | Giữ cấu trúc đó; tạo map và shader bằng code mới |
| Thời lượng hình | 30,533333 giây, 916 frame | 36,233333 giây, 1.087 frame theo TTS local đã tạo; xác nhận lại bằng artifact audio của GitHub |
| Khung hình | 1080 × 1920, 30 fps | 1080 × 1920, 30 fps |
| Audio | Có track AAC stereo 44,1 kHz | TTS tiếng Việt mới; master WAV 48 kHz |
| Giọng | Chưa xác nhận danh tính/provider giọng nguồn | `vi-VN-NamMinhNeural`, tốc độ `+20%` |
| Camera | Một lượt chạy liên tục, nhiều cú nhảy | Một tuyến nguyên bản có các đích tiếp đất và quỹ đạo xác định |
| Môi trường | Vách đá nâu, gỗ, slime, glowstone, dung nham, dây lá | Cùng nhóm ngôn ngữ thị giác; hình học và pattern pixel tự tạo |
| Thẻ chữ | Bài đăng tích lũy, đổi sang bình luận cuối | Thẻ tích lũy do dự án thiết kế, nhãn “Chuyện nhà mình”; đồng bộ audio mới; giữ vùng nhìn đích tiếp đất |
| Tài khoản/số tương tác | Có tên tài khoản, watermark và số tương tác trên ảnh gốc | Không mạo nhận tài khoản, số tương tác hay watermark của nguồn |
| Dựng nhân vật | Không có nhân vật nhìn thấy | Không cần rig hoặc môi trường bệnh viện |

## 2. Sản phẩm cuối và tiêu chuẩn hình thức

### 2.1. Master video

- Dọc 9:16; kích thước đích **1080 × 1920**; **30 fps cố định**.
- **1.087 frame**, định danh toàn cục **F000000–F001086**. Độ dài timeline là `1087 / 30 = 36,233333…` giây. Frame cuối bắt đầu ở 36,200 giây.
- Video MP4 H.264, pixel format yuv420p; màu đầu ra phù hợp BT.709. Audio AAC khi đóng gói MP4; giữ thêm master WAV riêng.
- Không kéo giãn video sau render để khớp giọng. Camera và text dùng cùng timeline 36,233333 giây ngay từ đầu.
- Thẻ chữ rõ ở kích thước điện thoại. Không chèn thanh đen hay crop khu vực quan trọng để đạt tỉ lệ dọc.
- Âm thanh không cắt chữ cuối. Có đuôi nghỉ sau câu chốt, kết thúc cùng tổng frame.

### 2.2. Các file bàn giao

1. Video cuối đã giải mã kiểm tra và xem thực tế.
2. Ảnh preview tiêu biểu, đoạn thử chuyển động hai giây, bản đối chiếu các điểm rủi ro.
3. Giọng đọc WAV/MP3 và phụ đề SRT đồng bộ.
4. Đặc tả này, bản kiểm chất lượng, timeline và receipt của lần render thật.
5. Code, cấu hình và asset procedural trong nhánh dự án riêng của repository. Media render là artifact của run và file bàn giao; không đưa hàng nghìn ảnh hoặc video nhị phân vào lịch sử Git.

Không coi bản đặc tả hoặc ảnh thử đầu tiên là bằng chứng video đã hoàn thành. Trạng thái của mỗi bước được ghi riêng trong báo cáo kiểm chất lượng.

## 3. Câu chuyện, nhịp kể và TTS

### 3.1. Nội dung đọc đã khóa

Nội dung dưới đây là cùng câu chuyện nhìn thấy trong video, chỉ thêm dấu câu để giọng đọc có nhịp. Không thêm diễn biến làm thay đổi ý của câu đùa.

| ID | Nội dung đọc |
|---|---|
| S01 | Vợ mình đi sinh mổ về còn mệt, nằm trên giường bệnh mà thuốc gây tê chưa tan hết. |
| S02 | Mình ngồi cạnh bóc vỏ quýt, bà mở mắt nhìn mình chằm chằm rồi hỏi: Anh gì ơi, cho em hỏi đường ra bến xe buýt với. |
| S03 | Mình nhịn cười bảo: Em ơi, anh là chồng em đây, mới mua cháo cho em nè. |
| S04 | Bà quay sang hỏi bác sĩ trực ca: Bác sĩ ơi, ảnh nói thiệt hay đang trêu em vậy? |
| S05 | Bác sĩ cười bảo chồng thật đó em. Bà quay lại cầm múi quýt dí vô miệng mình, nói: Vậy cho anh ăn trước, ngon thì mới tin. |
| S06 | Cả phòng cười ồ lên, mình quay video lưu lại cho vui. |
| S07 | Hôm sau tỉnh táo lại, bà xem video xong đỏ mặt chui tọt vô chăn, bắt mình xóa mà mình không chịu. |
| S08 | Lú gì thì lú, vẫn nhớ bắt chồng nếm thử trước xem ngon không mới chịu. |

### 3.2. Hai hệ mốc thời gian phải giữ riêng

Các mốc nguồn là lúc chữ mới xuất hiện, không phải thời lượng audio mới. Mốc sản xuất được đo trên dữ liệu PCM sau khi tạo TTS, cắt khoảng lặng đầu/cuối mỗi đoạn và ghép lại.

| ID | Chữ mới xuất hiện trong nguồn | Bắt đầu TTS mới | Kết thúc TTS mới | Thời lượng nói mới |
|---|---:|---:|---:|---:|
| S01 | F0000 / 0,000s | 0,120s | 3,635s | 3,515s |
| S02 | F0100 / 3,333s | 3,735s | 9,280s | 5,545s |
| S03 | F0257 / 8,567s | 9,380s | 13,345s | 3,965s |
| S04 | F0361 / 12,033s | 13,445s | 17,300s | 3,855s |
| S05 | F0473 / 15,767s | 17,400s | 24,225s | 6,825s |
| S06 | F0629 / 20,967s | 24,325s | 27,050s | 2,725s |
| S07 | F0702 / 23,400s | 27,150s | 31,985s | 4,835s |
| S08 | F0825 / 27,500s | 32,165s | 35,420s | 3,255s |

Phần đầu timeline có 0,120 giây đệm. Sau các đoạn thường nghỉ 0,100 giây; sau S07 nghỉ 0,180 giây; sau câu S08 nghỉ ít nhất 0,800 giây rồi làm tròn lên biên frame. **36,233333 giây là số đo của bản audio local hiện tại, không phải ước lượng.** Audio dùng trong production phải lấy từ artifact audio của GitHub và khóa bằng SHA256. Nếu provider trả về thời lượng khác ở job đó, cập nhật bảng timing, duration, total_frames và config render theo artifact thật trước khi mở full. Nếu thay chữ, giọng hoặc tốc độ, cũng phải tạo lại timing và cập nhật tổng frame trước khi render tiếp.

### 3.3. Cách tạo và kiểm audio

`audio/generate_audio.py` gọi TTS từng đoạn, lưu MP3 gốc, event thời gian nếu provider trả về, receipt và SHA256 của yêu cầu. Cache chỉ được tái sử dụng khi cùng chữ, voice và rate. Mỗi yêu cầu có timeout 55 giây; không tắt kiểm tra TLS.

MP3 từng đoạn được giải mã về mono PCM 48 kHz. Bộ tạo giọng phát hiện khoảng có năng lượng trên −48 dB, giữ thêm khoảng đệm đầu/cuối để tránh cắt phụ âm. Sau đó ghép silence theo các khoảng nêu trên và xuất master WAV. Script yêu cầu loudnorm với mục tiêu −16 LUFS, true peak −1,5 dBTP, LRA 7; **mục tiêu cấu hình không thay thế số đo thành phẩm**.

File WAV local sau ghi đã được đo lại bằng FFmpeg: integrated **−16,14 LUFS**, true peak **−1,50 dBTP**, LRA **1,40 LU**; các số đo hiện có trong `audio_timing.json`. Receipt còn ghi `auditioned: false`, nên chưa được ghi “đã nghe duyệt”. Audio/cloud artifact và bản mix cuối phải được đo/giải mã lại khi chúng là file khác; số đo trên chỉ áp dụng WAV local hiện tại. Trước bàn giao cần đánh giá phần phát âm nếu có phương thức nghe khả dụng. Nếu chưa có đánh giá nghe, báo rõ giới hạn ấy thay vì đánh dấu đạt toàn bộ chất lượng giọng.

Không tự tăng tốc cả bản audio chỉ để ép bằng 30,533 giây của nguồn. Không đổi âm sắc bằng pitch-shift. Không dùng audio của dự án khác. Bản compositing hiện có nền dung nham rất nhỏ và tiếng chạm/nảy tổng hợp bằng code, seed cố định; mốc chạm tính từ 34 điểm tuyến. Đây là âm thanh nguyên bản, không có nhạc ngoài hoặc audio nguồn. Mức hiệu ứng phải thấp hơn giọng rõ rệt và không lặp gây khó chịu; nếu gây nhiễu thì giảm/bỏ hiệu ứng, không giảm độ rõ giọng.

## 4. Bối cảnh 3D và hướng mỹ thuật

### 4.1. Cấu trúc không gian

Môi trường là một hẻm núi voxel có vách cao, dung nham ở dưới, các khối tiếp đất tạo tuyến chạy. Bản nguồn có cửa hang, hành lang, slime, trụ sáng, đá và dây lá; bản mới dùng chuỗi vùng tương ứng nhưng thiết kế hình học và hướng tuyến nguyên bản.

Không gian phải có ba lớp đọc được trong ảnh: đích đang tới ở tiền cảnh; đoạn tuyến tiếp theo ở trung cảnh; vách, cây/dây lá, cầu hoặc cửa mở ở hậu cảnh. Không chấp nhận một đường thẳng dài với hai bức tường phẳng lặp lại. Vách cần các bậc lồi/lõm, chiều cao thay đổi, mảng khuất sáng và dấu hiệu chuyển khu vực.

Trong scene hiện có, tuyến gồm **34 điểm tiếp đất**, khoảng tiến theo trục Y là **3,5 m**, từ Y=1 đến Y=116,5 m. Độ cao nền tiếp đất thay đổi quanh 1,8 m; mắt camera cao **1,55 m** trên nền ở các điểm tiếp đất. Hai vách nằm xa đường đi, có bậc đá và dây lá thưa; các cầu gỗ phía trên tạo lớp sâu.

Đây là giá trị triển khai ban đầu của `scene/render_scene.py`, không phải số đo của game nguồn. Nếu QA cho thấy cảm giác đường đi đơn điệu hoặc góc khuất, được điều chỉnh route/geometry; sau đó phải đổi fingerprint và kiểm lại các frame chịu ảnh hưởng.

### 4.2. Phân vùng tuyến hiện tại

| Cụm điểm | Bề mặt chính | Mục đích thị giác/chuyển động |
|---|---|---|
| 0–6 | Ván gỗ và khung đỡ | Mở đầu dễ đọc hình; xác lập độ cao camera và khoảng nhảy |
| 7–12 | Khối xanh lá/slime | Đổi màu, nhịp nảy cao hơn; giữ rõ cạnh tiếp đất |
| 13–18 | Đá phát sáng màu kem vàng | Tương phản với dung nham; thay đổi cao độ và bóng cạnh |
| 19–23 | Đá | Hạ độ sáng nền, tạo nhịp trung gian |
| 24–28 | Slime | Một cụm nhảy khác trước câu chốt |
| 29–33 | Gỗ và thềm kết thúc | Có điểm đích rõ, chừa thời gian cho bình luận cuối |

Tốc độ tổng thể tự suy ra từ route và thời lượng audio, không từ thời lượng mặc định 40 giây trong parser. Mọi lệnh production phải truyền `--duration 36.233333333333334 --fps 30`. Nếu renderer còn giữ default 40, config/receipt phải chứng minh giá trị gọi thật đã ghi đè default.

### 4.3. Asset và texture

Đây là thế giới voxel hình học nguyên bản, nên các block, ván, khung gỗ, vách bậc, lá và đèn được tạo bằng code. Không thay bối cảnh 3D bằng một chuỗi ảnh tĩnh có zoom/pan. Không lấy ảnh nguồn làm texture nền để tạo cảm giác đã dựng lại.

Texture dùng ảnh pixel procedural **16 × 16**, bảng màu riêng cho từng vật liệu, seed cố định và nội suy `Closest`. UV theo kích thước mặt để mật độ pixel nhất quán; không kéo cùng một tile trên cả vách dài. Hình học gộp theo vật liệu để giảm số object/draw call nhưng vẫn giữ vị trí và bóng đổ của từng block.

Các nhóm vật liệu bắt buộc phân biệt được: đá nâu ít nhất vài biến thể; đá xanh xám; gỗ sáng với đường ghép ván; gỗ viền tối; dung nham cam vàng; khối xanh; lá xanh; đá đèn kem vàng. Không dùng mọi vật thể cùng một noise hoặc cùng roughness nếu kết quả khiến chúng không đọc được chất liệu.

Slime ở bản hiện tại dùng mặt đục sáng và viền xanh nhạt để tránh lỗi alpha sorting; đây là lựa chọn kỹ thuật có chủ đích. Không được mô tả thành vật liệu trong suốt vật lý nếu không có transmission/refraction thật. Đá và gỗ có độ nhám cao; slime nhẵn hơn nhưng không biến thành gương.

### 4.4. Ánh sáng, shader và màu

Ánh sáng chính là mặt trời ấm; world có màu trời xanh. Bản scene v3 đã đơn giản hóa ánh sáng thành mặt trời chính và một nguồn fill ấm không đổ bóng, giữ vật liệu dung nham phát sáng; không còn dùng dãy point light hắt dung nham như bản đầu. Lựa chọn này cần được kiểm bằng hình tại từng vùng. Khối đèn phải còn đọc được là nguồn sáng; không tuyên bố đang có GI hay bounce vật lý đầy đủ khi engine/setup không tính chúng.

Dung nham có họa tiết pixel và chuyển động nhẹ độc lập với camera. Chỉ dịch chuyển/biến đổi phần được thiết kế; không dịch cả mặt dung nham làm lộ mép hoặc khe. Các hạt/miếng sáng nhỏ phải ổn định theo seed, không random lại mỗi frame gây chớp.

Bloom nhẹ giới hạn ở vùng phát sáng. Không làm mờ chữ; chữ compositing sau render 3D. Không dùng depth of field làm mờ các đích parkour. Giữ phần tối có sắc và texture, phần sáng còn thấy cạnh. Sau khi chọn exposure, không tự động thay exposure theo frame vì có thể gây nhấp nháy.

Năm canary v3 local F000004, F000292, F000527, F000816, F001055 đã được xem cùng thẻ đúng thời điểm (bằng chứng hướng mỹ thuật local; source chuyển động sau đó có cập nhật cubic nên vẫn phải proof lại đúng hash trên GitHub): geometry, đường đi gần và chữ đều đọc được; cạnh lava/slime/gỗ/đá không bị mất trong các ảnh này. Đây là kiểm tĩnh cục bộ; chưa chứng minh chuyển động không giật/nhấp nháy hoặc toàn tuyến không xuyên mesh. Cần clip và bằng chứng runtime GitHub trước duyệt full.

## 5. Camera, chuyển động và tiếp đất

### 5.1. Hệ tọa độ và tuyến

Dùng mét làm đơn vị nội bộ: Z hướng lên, Y hướng tiến chung, X đổi bên theo đường cong. Mỗi điểm tuyến có `index`, `x`, `y`, `top`, `width`, `depth`, `kind`. Một điểm tuyến xác định tâm bề mặt tiếp đất, không phải tâm hình học của block.

Camera hiện đi theo nội suy cubic qua các tâm tiếp đất cho X/Y/cao độ nền; hướng nhìn pha trộn tiếp tuyến. Camera tính trực tiếp từ **frame toàn cục / fps**, cùng seed và cấu hình. Không tích lũy vị trí theo frame đã chạy trước đó. Vì thế render shard bắt đầu ở bất kỳ frame nào cũng cho cùng pose như render liên tục từ frame 0.

### 5.2. Một nhịp nhảy

Mỗi chặng có chuẩn bị ngắn, rời bề mặt, bay theo quỹ đạo cong, tiếp đất và hồi phục. Triển khai đầu dùng 7% pha đầu/7% pha cuối cho tiếp cận và hồi phục, 86% giữa cho đường parabol `4a(1-a)`; độ nảy thường 1,02 m, từ slime 1,27 m. Góc nhìn đổi theo tiếp tuyến đã làm mượt và nhìn hơi xuống để đọc được mặt tiếp đất.

Quỹ đạo này là chuyển động được tác giả kiểm soát, không phải gameplay hay mô phỏng rigid body. Mục tiêu là cho người xem thấy logic: đang nhảy từ đâu, bay qua khoảng trống nào, đáp vào đâu. Không cần mô phỏng va chạm toàn game, nhưng các bất biến hình học phải được kiểm.

Không dùng một spline đều cao chạy xuyên các block. Không đổi pose tức thời tại ranh giới chặng. Camera bob khi tiếp đất chỉ là chuyển động của mắt; nếu hạ mắt vài centimet, không được suy diễn rằng bàn chân đang xuyên nền. Trước khi nói “tiếp đất đúng”, phải kiểm mặt nền tương ứng và trạng thái grounded/airborne, không chỉ tọa độ camera.

### 5.3. Bất biến cần kiểm bằng code

| Bất biến | Kiểm tra tối thiểu |
|---|---|
| Tái lập | Cùng input fingerprint và frame cho cùng pose, seed, scene configuration |
| Tiếp đất | Tại mốc chạm đất, X/Y nằm trong mặt đích, có lề an toàn; Z chân quy ước bằng `top` trong sai số 1 mm |
| Đường bay | Không yêu cầu chân chạm nền giữa cú nhảy; không đi xuyên platform hoặc vách trước/sau đích |
| Clearance camera | Near-plane và tâm camera không cắt geometry; các phần trang trí gần tuyến có khoảng hở được kiểm |
| Liên tục | Không có bước vị trí/góc đột ngột ở frame đổi chặng hoặc đổi shard |
| Hướng nhìn | Đích sắp tiếp đất xuất hiện trong vùng nhìn phía dưới thẻ trước cú nhảy; không quay nhìn ngược tuyến |
| Tổng timeline | F000000–F001086 đầy đủ; không dùng frame cục bộ để tính camera |
| Phân biệt trạng thái | Grounded, airborne, landing/bob được báo rõ khi kiểm, tránh phép kiểm “chân luôn trên platform” sai ngữ nghĩa |

`route_validation.json` hiện tại kiểm tâm tiếp đất, chiều cao tại các mốc, hành lang an toàn bảo thủ và bước vị trí tối đa. **Nó chưa là kiểm va chạm toàn bộ mesh hoặc kiểm mọi pha tiếp đất.** Bản báo cáo chất lượng phải phân biệt kiểm số học đã có với kiểm hình/clip còn cần làm. Nếu một lỗi nhìn thấy xuất hiện, kết quả JSON “ok” không được dùng để bỏ qua lỗi.

### 5.4. Camera và vùng thông tin

Camera dọc hiện đặt sensor fit theo chiều đứng, sensor height 32 mm, lens 22 mm, near clip 0,055 m; không dùng DOF. Đây là thiết lập ban đầu, chốt bằng hình thực tế chứ không chỉ bằng con số lens.

Thẻ tích lũy lớn nhất hiện kết thúc tại y=1239, chừa **681 px phía dưới (35,5% chiều cao)**; các thẻ trước chừa nhiều hơn. Cần giữ đích gần trong vùng này. Nếu một frame/đoạn chuyển động chứng minh đích bị che, ưu tiên sửa camera/bố cục hoặc phân trang có chủ đích, không chỉ thu nhỏ chữ đến mức không đọc được. Góc nhìn xuống và vị trí đích cần được kiểm ở đỉnh nhảy, lúc chạm và lúc vừa rời platform.

## 6. Thẻ chữ, bố cục và compositing

### 6.1. Thiết kế giao diện kể chuyện

Giữ cảm giác thẻ trắng dễ đọc của nguồn, dùng nhãn trung tính cho câu chuyện. Không tạo một ảnh chụp giả có tên tài khoản nguồn và số tương tác như thể đó là một bài đăng mới đã được xác minh.

Layout đã triển khai: thẻ x=92 đến x=988 (rộng 896 px), đỉnh y=205; font DejaVu Sans 34 px, line height 46 px. Nhãn “Chuyện nhà mình” có avatar chữ C trung tính; đoạn mới được nhấn bằng vạch màu ấm bên trái. Masthead nhỏ “MỘT CHUYỆN NHỚ ĐỜI” ở y=112–163. Nội dung có padding và font đủ glyph tiếng Việt. Màu chữ đậm trên nền sáng, không stroke dày hoặc glow chữ.

Thẻ **tích lũy bảy đoạn như format nguồn**. Đáy từng thẻ lần lượt là 429, 587, 699, 811, 969, 1081 và 1239 px; đoạn S07 tạo thẻ lớn nhất gồm 17 dòng. Thẻ S08 riêng ở x=92–988, y=680–1005, phần thân font 43 px/line height 61 px, có tiêu đề “LÚ GÌ THÌ LÚ…”. Layout đã được nhìn trực tiếp ở ảnh test; cần kiểm thêm khi camera chuyển động. Không đồng thời thêm một dải phụ đề lặp nguyên cả thẻ che tiếp phần dưới.

### 6.2. Đồng bộ text

Nguồn chân lý là `audio/generated/audio_timing.json`. Render text theo `t = frame / 30`. Làm tròn mốc hiển thị về frame gần nhất, sai lệch tối đa một frame. S01 có thể được đặt ngay từ frame mở đầu trong 0,120 giây lead-in. S08 không xuất hiện trước 32,165 giây, trừ làm tròn tối đa một frame.

Không dùng timer chạy theo thời gian máy hoặc thứ tự shard. Không kéo SRT mặc định từ nguồn 30,533 giây vào video 36,233 giây. Hiệu ứng vào/ra nếu có phải ngắn, không làm chữ nhòe trong phần lớn thời gian đọc; không dùng animation thay toàn thẻ làm rối nhịp.

### 6.3. Cách ghép

Render hình 3D không chữ thành frame có định danh toàn cục. Tạo overlay ở độ phân giải đích, với vị trí pixel và font cố định, rồi ghép sau 3D. Như vậy text không bị bloom/DOF/motion blur của cảnh.

Trước khi render toàn bộ, phải xem **ảnh đã có overlay**, gồm frame nhiều chữ nhất và frame đỉnh nhảy dưới thẻ. Ảnh 3D sạch đẹp không đủ nếu sau khi đặt thẻ thì toàn bộ đường đi bị che.

## 7. Cấu trúc code và hợp đồng giữa các module

| Module / dữ liệu | Trách nhiệm | Đầu vào → đầu ra |
|---|---|---|
| `audio/story.json` | Nội dung có phiên bản | 8 đoạn, voice, rate → yêu cầu TTS |
| `audio/generate_audio.py` | Tạo giọng, cắt đệm, ghép, đo timing | Story → WAV/MP3, SRT, timing, receipt |
| `audio/generated/audio_timing.json` | Timeline chuẩn | Sample audio đã ghép → mốc đoạn, duration, total_frames |
| `scene/render_scene.py` | Tạo scene deterministic, pose theo frame, render/validate | Seed, duration, fps, frames, dimensions, engine/samples → PNG, route_validation, receipt |
| `audio/assemble_video.py` | Vẽ thẻ, tạo âm nền/chạm nhẹ, ghép tiếng và encode | `--background`, `--audio-dir`, `--output`; `--preview 2.0` khi thử → MP4, cards, layout và receipt |
| Module kiểm chất lượng của dự án | Kiểm coverage, media và manifest | PNG/MP4/receipts → báo cáo có bằng chứng |
| `infra/render_control/` | Runtime và bộ hỗ trợ từ hướng dẫn | Source lock, request, run data → setup, trạng thái, artifact integrity/recovery |
| Workflow riêng trong `.github/workflows/` | Chạy preview/canary/chunk đúng request | Commit và config cố định → artifacts, logs, run receipt |
| `docs/DAC_TA_SAN_XUAT.md` | Yêu cầu và quyết định sản xuất | Nguồn + triển khai + timing → tiêu chuẩn nghiệm thu |

Module compositing đã có CLI và kiểm kích thước: final yêu cầu background native 1080 × 1920, chỉ preview được dùng kích thước nhỏ. Nó xuất layout validation, ffprobe và receipt sau giải mã. Module QA còn phải tổng hợp các bằng chứng nội dung; không giả định chỉ vì có receipt encode thành công mà hình đã đạt.

Yêu cầu code: không hardcode đường scratch của một máy vào workflow; không đọc nội dung dự án khác làm kịch bản; không dùng random chưa seed; không tính frame từ index cục bộ; không bỏ lỗi để vẫn tạo “PASS”; mọi subprocess phải có mã thoát được kiểm. Lỗi TTS, render, ghép hoặc upload phải phân loại riêng.

Receipt cần ghi ít nhất source commit, hash input sản xuất, request ID, seed, Blender thật, engine, samples, width/height/fps, duration, frame range, frame đã có, thời gian chạy và SHA256 liên quan. Chỉ hash commit là chưa đủ nếu audio/timing được đưa vào từ bên ngoài commit.

## 8. Render GitHub theo hướng dẫn đã có

### 8.1. Repository và cách vận hành

Đích đã kiểm tra là repository công khai `18032010thanh-stack/robot-seed-animation-farm`. Dự án dùng nhánh và thư mục riêng. Không chỉnh `main`, nhánh `xa-don-365` hoặc run của dự án khác để phục vụ clip này. Không force push khi lease `expected_sha` không khớp; đọc lại head và xử lý thay đổi thực tế.

Kết nối hiện tại hỗ trợ ghi blob/tree/commit/ref và đọc workflow/run/jobs/artifacts, nhưng không có thao tác `workflow_dispatch` được expose. Local `gh` chưa đăng nhập. Vì vậy chọn **adapter đường đơn giản của V10** với workflow kích hoạt bởi push giới hạn vào nhánh/request của dự án, đồng thời giữ các kiểm tra nội dung từ hướng dẫn V11.

Không gọi quy trình này là “V11 CLI chạy thành công”. V11 strict CLI còn yêu cầu `gh` có xác thực, workflow_dispatch đã đăng ký và các điều kiện head riêng. Adapter phải ghi rõ source identity của cảnh và config; commit yêu cầu render mới có thể khác commit chứa nội dung cảnh, không được tráo hai giá trị để qua gate.

### 8.2. Runtime và dependencies

Runtime GitHub đích dùng Blender **5.0.1** theo setup chính thức đã khóa trong gói, xác minh SHA256 archive trước giải nén và phiên bản sau setup. Archive chuẩn: `blender-5.0.1-linux-x64.tar.xz`, SHA256 `8019580ee1b7262e505f4196a00237ccf743c88d205b38d34201510676e60b09`.

Source lock V10 được gói V11 xác minh là `b5d3ff6b1523d6359217b9a5a182f50ab5b4d3aa`. Các script vendor/runtime đã khóa phải giữ nguyên; phần thích ứng nằm ngoài chúng. Dùng Action đã pin SHA, kiểm pin với nguồn action hợp lệ trước tích hợp; không dùng tag nổi làm bằng chứng dependency cố định.

Local Blender **4.3.2** có thể dùng để dựng/sửa nhanh. Một frame local đẹp không xác nhận output GitHub Blender 5.0.1 giống hệt. Gate production cần frame/clip từ runtime thực tế hoặc nêu rõ khác biệt còn tồn tại.

### 8.3. Các cổng kiểm theo thứ tự

1. **Kiểm dữ liệu và code:** source lock, story/timing, số frame, route validation, gọi renderer đúng duration; kiểm workflow chỉ tác động dự án này.
2. **Canary thưa:** lấy các frame mở đầu, đỉnh/chạm nhảy gỗ, slime, trụ sáng, vùng tối, chuyển hướng, cuối tuyến và thẻ chữ lớn nhất. Có thể dùng bản nháp 540 × 960 để sửa sớm, nhưng đó là bản phát triển, không thay gate kích thước cuối.
3. **Clip thử thật hai giây:** 60 frame liên tục ở đoạn chứa rời nền–bay–chạm–hồi phục. Cần nhìn clip; một bảng contact sheet không phát hiện đầy đủ nhấp nháy/giật.
4. **Kiểm cấu hình production:** canary và clip có đủ bằng chứng về input fingerprint, runtime và cấu hình hình ảnh sẽ dùng cho full. Nếu dùng clip giảm độ phân giải vì chi phí, phải có thêm canary 1080 × 1920 và báo rõ phần nào đã/ chưa kiểm tại cấu hình cuối.
5. **Báo cáo duyệt:** ghi PASS/FAIL/PENDING theo từng tiêu chí, kèm ảnh/clip và nguyên nhân. Chỉ mở full khi các lỗi chặn đã xử lý. Việc render không lỗi hoặc có JSON `ok` không tự động thông qua cổng hình ảnh.
6. **Render full bằng chunk:** chỉ render phạm vi còn thiếu, giữ frame toàn cục. Mục tiêu mới là **tối đa 6 job render song song** nếu pilot và khả năng thực tế của GitHub cho phép, `fail-fast: false`, timeout rõ. Mức 3 trong skill là cấu hình của workflow mẫu 18 chunk, không phải hạn mức bắt buộc chung. Chốt số song song sau pilot/kiểm các run active; giảm khi quota, runner, setup hoặc chất lượng đòi hỏi. Không coi 6 là cam kết sức chứa/tốc độ tài khoản.
7. **Ghép và kiểm cuối:** xác nhận coverage và digest, ghép thứ tự, thêm text/audio, encode, giải mã toàn file, kiểm timestamp/audio/subtitle rồi xem thành phẩm.

Đây là cổng duyệt chất lượng trong công việc đã được giao, không tự tạo một yêu cầu xác nhận mới không cần thiết. Nếu người dùng đặt riêng yêu cầu duyệt ảnh trước full thì phải tuân theo điều kiện đó. Không suy diễn một lời khen chung thành việc mọi lỗi hình đã được chấp nhận.

### 8.4. Chia chunk và phục hồi

Mỗi chunk có start/end gồm cả hai đầu, không trùng nhau, không hở và tính được từ tổng frame. Chunk cuối dừng tại 1086. Manifest liệt kê đầy đủ dải và SHA/config; file PNG giữ tên frame toàn cục như `frame_000825.png`, không đánh số lại từ 0 ở mỗi chunk.

Trước khi khởi chạy, kiểm không có full run đang active với cùng request/fingerprint. Khi run đang chạy, đọc trạng thái job và artifacts theo nhịp hợp lý; không chỉ đợi cả run kết thúc mới biết một job setup đã thất bại.

Chỉ retry shard hoặc frame bị thiếu/thất bại sau khi đọc log và phân loại lỗi. Lỗi thông báo không phải lý do render lại ảnh tốt. Thay đổi camera/scene/material/lighting/engine làm fingerprint đổi và cần kiểm lại những vùng liên quan trước khi ghép với media cũ.

Artifact tải về phải có immutable artifact ID, kiểm kích thước, digest API nếu có, CRC archive, receipt và danh sách frame. Không tự chế digest hay receipt. Không sử dụng dữ liệu từ run sai commit chỉ vì filename giống.

Workflow không tạo release, không publish lên YouTube/TikTok và không gửi thông báo qua email/chat bên ngoài. Công việc ở đây tạo media và source của dự án theo yêu cầu.

## 9. Ma trận nghiệm thu và tiêu chí loại

| Nhóm | Bằng chứng cần có | Loại / không được full khi |
|---|---|---|
| Đúng format | Hình POV parkour 3D + thẻ + TTS | Đổi sang cảnh bệnh viện, slide ảnh hoặc footage nguồn mà không giải thích |
| Hình học | Frame ở từng cụm tuyến, có depth và silhouette | Tường phẳng lặp đơn điệu, khe nền, mép lava lộ, vật thể pop |
| Camera | Clip hai giây và kiểm ranh giới chặng | Giật vị trí/góc, xuyên mesh, bay đều không tiếp đất, đích nằm ngoài nhìn thấy |
| Tiếp đất | Mốc số học + frame trước/đúng/sau chạm | Chân quy ước thấp hơn mặt block, đáp ngoài platform, camera đi xuyên mặt |
| Va chạm trang trí | Canary gần vách, lá, cầu | Lá/bề mặt cắt near-plane hoặc che kín khung liên tục ngoài ý đồ |
| Ánh sáng | Canary sáng nhất và tối nhất | Lava/đèn mất cạnh vì trắng cháy; vùng tối không đọc được đường đi |
| Texture | Ảnh 1080 và motion | Sai UV, texture kéo giãn, moiré/nhấp nháy làm khó theo dõi |
| Chữ | Ảnh thẻ dài nhất và clip đổi thẻ | Mất dấu, tràn, font không hỗ trợ, quá nhỏ, chốt câu xuất hiện sớm |
| Đồng bộ | Timing audio và frame hiển thị | Lệch mốc đoạn >1 frame do code, câu chốt đổi sai, audio bị cắt |
| Audio | File giải mã tốt, đo loudness/peak; đánh giá nghe nếu khả dụng | Im tiếng, clipping rõ, cắt âm cuối, mất đoạn; không được ghi đã nghe khi chưa nghe |
| Coverage | Manifest 0–1086, không trùng/hở | Thiếu frame, frame đen/hỏng, sai thứ tự hoặc trộn fingerprint |
| Media cuối | ffprobe + decode + xem thành phẩm | Sai fps/resolution/pixel format, đuôi tiếng bị mất, freeze không chủ đích |
| Tính thật của báo cáo | Link run/commit/artifact và trạng thái rõ | Gọi bản nháp là final, gọi cấu hình mục tiêu là số đo, JSON PASS thay cho xem hình |

Tiêu chí số học chỉ là một phần. Nếu hình thực tế trông sai, phải sửa dù script báo đạt. Ngược lại, không mở rộng kiểm thử không có mục đích sau khi các rủi ro cụ thể đã được giải quyết; chuyển sang hoàn tất sản phẩm.

## 10. Kế hoạch thực hiện và thông tin cần cập nhật

### Giai đoạn A — khóa nội dung và khung sản xuất

Đã có phân tích video nguồn, bản chép chữ, tám đoạn đọc, voice và timing local thực tế. Tổng hiện tại 1.087 frame; khóa production theo artifact audio của GitHub trước full. Tài liệu này xác định chất lượng cần đạt và những điều chưa được bằng chứng xác nhận.

### Giai đoạn B — dựng và kiểm hình

Scene procedural đã có bản v3 và năm canary local có thẻ thật đã được xem. Cần kiểm clip hai giây, các frame còn rủi ro và runtime GitHub; sửa điểm tối/cháy/góc khuất hoặc chuyển động nếu có. Mọi sửa đổi quan trọng lưu cùng source/config fingerprint mới.

### Giai đoạn C — kiểm trên GitHub và mở full

Chuẩn bị nhánh riêng, source, workflow pinned, request và receipts. Chạy canary/clip theo adapter đã mô tả, tải kết quả về và xem. Lập báo cáo duyệt có bằng chứng trước full chunks; chọn giới hạn đồng thời từ pilot và tình trạng chạy thật, mục tiêu tối đa sáu job.

### Giai đoạn D — ghép và bàn giao

Tải đầy đủ chunk đúng danh tính, kiểm coverage, compositing chữ theo audio_timing, thêm giọng, encode MP4. Đo và giải mã media, xem các đoạn nhảy/đổi chữ/câu chốt và toàn bản cuối khi khả dụng. Bàn giao cùng file kiểm chất lượng nêu rõ bất kỳ phần còn pending.

Không cam kết tổng thời gian render từ suy đoán. Sau canary GitHub, lấy thời gian setup, thời gian/frame thực tế và mức song song thật để dự báo phần còn lại. Dự báo phải tách setup, render và tải/ghép; nếu một job lỗi thì cập nhật theo phạm vi phục hồi, không mặc định chạy lại toàn bộ.

## 11. Trạng thái khi viết tài liệu

**Đã xác minh:** định dạng và nội dung hình nguồn; các mốc mở chữ nguồn; script tám đoạn; TTS mới đã tạo có timeline 36,233333 giây/1.087 frame; target repository và khả năng connector; gói hướng dẫn V11 có V10 source lock; bản scene v3 có geometry 3D thật; năm canary local có text đúng timeline đã được xem; WAV local đã đo −16,14 LUFS và −1,50 dBTP.

**Chưa được tài liệu này xác nhận:** video cuối đã render; mọi đoạn camera đã đạt; canary GitHub đã đạt; 1080p final đã đạt; số loudness của mix MP4 cuối; chất lượng nghe đã được duyệt; đầy đủ artifact/run cuối. Những phần đó chỉ được chuyển trạng thái sau khi có bằng chứng thật trong báo cáo QA, không do việc hoàn thành bản đặc tả.
