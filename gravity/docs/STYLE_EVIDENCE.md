# V1 — Nghiên cứu bằng chứng phong cách và chuyển động

Ngày nghiên cứu: 2026-12-13. Phạm vi: tài liệu do người dùng cung cấp trong `GRAVITY_V1_CHAT_HANDOFF(1).zip`; không dùng V2, không dùng ảnh AI, không render Blender cục bộ.

## 1. Kết luận có thể dùng để quyết định kỹ thuật

Video tham chiếu có **hình khối, phối cảnh, lớp che khuất và chất liệu được cách điệu**, đồng thời sử dụng **biểu cảm, nét vẽ, sơ đồ, impact frame và hạt sáng mang tính 2D rõ rệt**. Tái tạo toàn bộ bằng một hệ contour cố định trong tọa độ màn hình sẽ buộc mỗi góc và tư thế phải được thiết kế lại. Tuy nhiên, bằng chứng hiện có **không xác nhận** tác giả dùng một phần mềm, renderer hay pipeline 3D cụ thể, và không đủ để kết luận mọi nhân vật là model 3D.

Hướng tái tạo nên kiểm chứng là **nền tảng không gian/rig 3D có kiểm soát phong cách, kết hợp lớp hình vẽ theo nhân vật và theo sự kiện**. Đây là quyết định kỹ thuật đề xuất cho sản xuất V1; không phải tuyên bố đã truy ra công nghệ gốc. Phần 2D có giá trị của V1 vẫn dùng cho biểu cảm, sơ đồ xương, nhãn, speed lines, impact frames và shot thực sự phẳng. Không cần biến mọi nét vẽ thành khối 3D.

Một shader cel đơn giản chưa đủ: tham chiếu pha mảng bóng sắc cạnh, chuyển sắc mềm, rim light có chủ đích, nét ngoài đậm/nét trong mảnh, vết xước và độ mờ theo lớp. NPR là một hệ thống gồm hình khối + vật liệu + nét + ánh sáng + camera + hậu kỳ, không chỉ một node màu.

## 2. Bằng chứng đã thực sự kiểm tra

- Đã đọc `STYLE_RESEARCH_SPEC.md`, `HANDOFF_PROMPT.txt`, README và checkpoint trong gói.
- Đã giải nén, xem đủ 34 frame qua cả bốn bảng ảnh; xem riêng full resolution F68, F188, F518 để kiểm đường viền, mảng bóng, bàn tay và vật liệu.
- Đã xem chuỗi frame của hai clip bằng Video Tool: Weights 0–2.05s tại 2 fps; 3.2–5.5s tại 6 fps; 5.4–7s tại 4 fps; 17–19s tại 4 fps. Phân tích chuyển động dựa trên những mẫu liên tiếp này và 34 frame gốc, không tự nhận đã xem từng frame ở 30 fps.
- Đã xem `GRAVITY_ORIGINAL_STYLE_REFERENCE.jpg`, `GRAVITY_V1_R11_STYLE_COMPARISON.jpg` và chuỗi R11 0–2s tại 4 fps. Một ảnh trả về 0.75s vượt giới hạn output, nên không dùng ảnh đó làm bằng chứng riêng.
- Cả 11 file trong `FILES.sha256` khớp hash. Bảng kiểm lưu tạm ở `style_research_frames/handoff_hash_check.json`.
- Các clip Weights và R11 được tool báo không có âm thanh. Không có kết luận nghe/đánh giá soundtrack.
- Full Gravity đúng SHA chưa nằm trong gói này. Bảng ảnh Gravity là bằng chứng tĩnh và ba cặp R11 là bằng chứng đối chiếu ở thời điểm ghi trên bảng; chúng không thay thế full MP4 cho motion QA hoặc kiểm thời gian cut.

Đường dẫn bằng chứng trong gói:

| Mã | Tài nguyên |
|---|---|
| W0 | `01_RESEARCH/WEIGHTS_00s_to_07s_STYLE_EXCERPT.mp4` |
| W17 | `01_RESEARCH/WEIGHTS_17s_to_19s_STYLE_EXCERPT.mp4` — thời gian tool 0–2s tương ứng nguồn 17–19s |
| WF | `01_RESEARCH/WEIGHTS_34_REFERENCE_FRAMES.zip` / `frames/` và `contact_sheets/` |
| G | `01_RESEARCH/GRAVITY_ORIGINAL_STYLE_REFERENCE.jpg` |
| C | `02_V1_RENDER/GRAVITY_V1_R11_STYLE_COMPARISON.jpg` |
| R | `02_V1_RENDER/GRAVITY_V1_R11_GITHUB_PROOF.mp4` — thời gian clip 0s tương ứng Gravity F8058 / 268.6s |

## 3. Ma trận 34 frame Weights

Độ chắc chắn dưới đây áp dụng cho **hiện tượng nhìn thấy**; không áp dụng cho suy đoán phần mềm dựng.

| Frame nguồn / giây | Quan sát | Điều có thể suy ra | Giới hạn / mức chắc chắn |
|---|---|---|---|
| F8 / 0.267; F22 / 0.733; F38 / 1.267; F52 / 1.733 | Đĩa tạ có nhiều lớp dày; mặt tròn chiếu thành ellipse; trục và vòng hãm có mặt bên; vết xước/rỉ/sáng viền; nền kéo vệt dài và các đường tốc độ độc lập. Góc nhìn tương đối của đĩa thay đổi. | Khối tạ cần bề dày, tọa độ bề mặt và phép chiếu ổn định; phải tách motion blur nền, nét tốc độ và vật liệu tạ. | Cao với hình khối; không đủ tách toàn bộ chuyển động camera khỏi vật tạ do nền mờ mạnh. Không chứng minh nhân vật3D. |
| F60 / 2.000 | Camera/đối tượng rất gần mặt tạ, bề mặt bị crop; bu lông, cạnh và trục còn đọc được. | Cần model/asset chịu được chuyển cỡ và close-up; texel/detail không chỉ tồn tại ở một tỷ lệ ảnh. | Cao; đây còn là cuối shot tạ, không nhầm thành pose của vận động viên. |
| F68 / 2.267; F75 / 2.500; F82 / 2.733; F90 / 3.000 | Vận động viên có cơ vai/cánh tay, mũi, tai, râu, răng, bàn tay ôm trục. Mảng bóng sắc cạnh xen highlight mềm/nhạt; các hạt và tia sáng vàng xuất hiện rồi tan. Nét ngoài đậm hơn nét giải phẫu phía trong. | Hệ character cần anatomy, grip/contact và kiểm soát shading chủ đích; FX là lớp riêng, không khắc cố định vào vật liệu. | Cao về hình; khác biệt pose trong nhóm này nhỏ, nên không dùng nhóm này làm bằng chứng quay model toàn thân. |
| F98 / 3.267; F105 / 3.500; F112 / 3.733; F120 / 4.000; F128 / 4.267; F135 / 4.500 | Góc thấp; chân nhân vật tiền cảnh bên phải rất lớn; vận động viên ở giữa, khán đài phía sau và cỏ tiền cảnh. Vận động viên chuyển chân chịu lực, xoay thân/tạ; thành phần nền hầu như cố định trong cùng shot. | Có chuyển động pose/vật thể, không chỉ camera quay quanh một hình giữ nguyên. Cần giải được depth order, co ngắn chi và grip khi tạ xoay. | Cao về pose/object change. Không xác định là armature3D hay redraw/cutout nhiều góc từ output này. |
| F142 / 4.733; F150 / 5.000; F158 / 5.267 | Hai tay/trục/đĩa tạ đổi thứ tự che khuất và khoảng cách chiếu; thấy bề dày stack đĩa khi quay. Vai/áo/bụng thay hình chiếu; chân bước tới. Dải giấy/banner bay phía trước các lớp khác. | Một model tạ có thể tích và rig/body volume tái sử dụng sẽ giảm số contour sửa theo từng pose; FX cần có chiều sâu khi đi qua người. | Cao; kiểm grip và silhouette liên tục quan trọng hơn ảnh đẹp tại F150. |
| F165 / 5.500; F172 / 5.733; F180 / 6.000; F188 / 6.267 | Cut sang nhân vật đầu tròn đối diện camera; camera tiến gần, nhân vật lớn nhanh hơn kiến trúc xa. Khuôn mặt cố ý cực đơn giản; cổ và cánh tay có cơ/nét trong. Mảng tối trên đầu chuyển rõ. | Cần nhận diện hai cấp chi tiết khác nhau: head tối giản + cơ thể có anatomy. Cần phép chiếu và layer depth cho push-in. | Cao về camera push-in/lớp xa-gần; **không** coi tăng scale này là bằng chứng đầu xoay3D. |
| F195 / 6.500; F202 / 6.733; F210 / 7.000 | Cut về tương tác hai người; gương mặt vận động viên đọc được ở nghiêng; đầu tròn giữ icon facial features nhưng nhìn hơi lệch. Đĩa tạ/chuôi văng đổi góc, có smear/ghost và hạt sáng. | Tạo hình phải giữ nhận diện ở profile/ba phần tư; xử lý action, contact, biến dạng và smear theo sự kiện. | Cao về hình; chuyển góc qua cut không chứng minh chính một rig liên tục quay. |
| F510 / 17.000; F518 / 17.267; F525 / 17.500; F532 / 17.733 | Cận cảnh bàn tay đang mở nắm rồi buông vòng tạ có độ dày và bản lề; rõ lòng trong phản chiếu xanh, cạnh xám, vết rỉ. Hình người trắng dạng nét và hạt tan độc lập với tay và nền out-of-focus. | Rig ngón cái/ngón tay cần kiểm tiếp xúc và thứ tự che; prop có thể tích, bản lề; FX schematic2D/hạt là lớp riêng. | Cao; không cần mô phỏng chất lỏng/volume cho sơ đồ trắng vì output là nét/hạt. |
| F540 / 18.000; F548 / 18.267; F555 / 18.500; F562 / 18.733 | Toàn cảnh sân vận động góc cao; khán đài gần–xa, cột, đường chạy, dải bóng lớn, kiến trúc xa thay hình chiếu tương đối khi camera ổn định/lùi. Vòng tác động và đất đá lan trên mặt sân. | Không gian có nhiều depth planes; camera perspective và hệ3D môi trường hợp lý để tái tạo. Instancing crowd, ground-conforming FX và style shading cần tách riêng. | Cao về nhiều lớp sâu; trung bình khi diễn giải đường camera chính xác chỉ từ mẫu. Không khẳng định crowd thực sự được author bằng3D. |
| F570 / 19.000 | Cảnh đang whip/zoom, mờ chuyển động mạnh quanh bảng điểm/tường/track. | Camera blur và điểm cắt cần được map ở source FPS; không đánh giá geometry từ riêng frame mờ. | Cao về blur; pose/depth trong frame này kém tin cậy hơn frame rõ F555. |

### Phát hiện không nằm trong 34 frame tĩnh

Video Tool ở **Weights 6.400s** cho một impact frame với vận động viên thành silhouette đen, nhân vật đầu tròn vàng nhạt, nền tối và hàng loạt tia 2D hội tụ vào điểm va chạm. 6.650s và 6.900s trở lại cảnh màu với người, tạ có khối, cỏ/khán đài và vệt chuyển động. Vì vậy cần hệ thay chế độ render/composite theo event. Nếu dùng một shader3D cố định xuyên suốt, phần này sẽ sai bản chất đồ họa. Không đưa frame này vào video Gravity; chỉ học nguyên tắc kết hợp lớp.

## 4. Phân biệt camera, pose và authoring

**Weights 3.2–5.2s là bằng chứng tốt nhất về pose/object change trong gói.** Cột khung tập, đường ngang tường, khán đài và chân nhân vật tiền cảnh ít thay bố cục; vận động viên đặt/chuyển chân, vai–thân thay hình chiếu, trục tạ đổi hướng và đĩa tạ đổi bề dày nhìn thấy. Một phép pan/zoom toàn ảnh không giải thích được thay đổi nội tại đó.

**Weights 5.4–6.267s phù hợp camera push-in qua không gian.** Đầu nhân vật phóng lớn nhanh, kiến trúc phía sau thay ít hơn; mặt gần như giữ hướng. Điều này hỗ trợ nhu cầu depth/camera nhưng không thể chứng minh head rig xoay.

**Weights 18.0–18.75s hỗ trợ môi trường có chiều sâu.** Hàng khán giả gần, cột quanh sân, bảng điểm/tường xa không biến đổi y hệt nhau. Đường chạy và mặt sân giữ phối cảnh; hiệu ứng nằm trên sân. Một cảnh3D với vật thể/plane2D ở chiều sâu thích hợp là giải pháp tái tạo hiệu quả, nhưng ảnh output không xác định duy nhất scene graph của tác giả.

**Không thể xác định chắc công nghệ tác giả chỉ qua output.** Vẽ tay theo pose tốt, 2D rig nhiều góc, model3D NPR, render3D vẽ đè hoặc hybrid đều có thể tạo nhiều dấu hiệu tương tự. Quyết định sản xuất nên dựa vào bài kiểm tra cùng rig/cảnh thật, chất lượng và chi phí sửa thực tế, không phải nhãn “anime”, “vector” hay “3D”.

## 5. Điều nhìn thấy trong Gravity và R11

### Giá trị có thể giữ

R11 đã giữ khá sát các thành phần nhận diện ở F8058/F8087/F8117: cánh cửa tròn bên trái, panel kim loại, cửa sổ/ô tường, thanh ngang và khăn bên phải, bảng màu xanh tím, nhân vật đầu tròn ở pose squat, outline tối, rim sáng và hệ chữ/xương/hạt. Đây là thành quả có thể chuyển hoặc giữ theo phạm vi. Không có cơ sở xóa toàn bộ môi trường hay facial system.

R11 MP4 có biến đổi biểu cảm, bob/pose và tiến trình hạt→sơ đồ xương→nhãn x50. Hệ event/timing và các đường vẽ FX có giá trị; chúng chưa phải bằng chứng motion matching vì thiếu clip source cùng khoảng để kiểm đủ30fps.

### Sai khác thấy được, cần gom theo hệ

| Nhóm | Bằng chứng | Lỗi nhìn thấy / hệ quả | Cách kiểm nên dùng |
|---|---|---|---|
| Camera + mặt sàn | C ở cả ba cặp | Hình chiếu vòng sàn, vết nứt và dải sáng khác; R11 sàn rộng, trơn/mềm hơn, quan hệ nhân vật–vùng tiếp xúc khác. | Fit đồng thời đường chân tường, vòng sàn, điểm tiếp xúc, kích thước nhân vật; không chỉ dịch đầu/tay. |
| Mật độ/độ tương phản bề mặt | C F8058/F8087 | R11 panel, đường viền, đường nối sáng/rõ đều hơn; nguồn có ánh sáng/texture biến thiên phân bố khác, sàn có chi tiết chặt hơn ở vùng actor. | So dải tần và tương phản theo vùng, matte từng vật thể, độ sáng tương đối; không tăng noise toàn ảnh. |
| Silhouette/body volume | C F8058/F8117 | Hình vai/cổ, khối áo, đầu gối và độ dày các chi chưa trùng; có cảm giác mảng ghép phẳng ở vài chỗ. | Landmark anatomy + silhouette từ cùng source frame; thử góc thật tiếp theo bằng cùng rig, không vẽ lại mỗi ảnh. |
| Contact và hand/foot | C và R | Bàn tay/fist, mép tay áo và chân/tấm sàn khác; vùng bóng đen phía trước actor góp phần làm actor như nhấc khỏi sàn. Đây là cảm nhận từ ảnh; chưa xác nhận contact drift theo source motion. | Bật marker3D bàn chân/bàn tay và mặt tiếp xúc; duy trì anchor qua chuỗi; so cả clip gốc. |
| Bóng/rim vs form | C | R11 đã có rim tốt về ý tưởng, nhưng chỗ chạy viền và độ mềm không trùng; gradient dễ tạo “mặt cầu trơn” trong khi nguồn có mảng tối có chủ đích. | Render riêng base/shadow/rim/ink, so đối chiếu; dùng mask local-space/normal chỉnh được, không chỉ một đèn vật lý. |
| FX/label | C F8087/F8117 | Sơ đồ, hạt và x50 gần đúng loại hình nhưng vị trí/độ dày/độ tập trung khác. | Dùng event registry và local actor coordinates; đo anchor với body; không đặt cứng vào screen sau mỗi sửa pose. |

Không nên gọi R11 “đã đạt môi trường” hoặc “đã đạt nhân vật”; cũng không nên gọi mọi khác biệt là do thiếu3D. Color management, lens/camera fit, mật độ texture, landmark geometry và mask shading đều có thể góp phần.

### Gravity cho biết không nên sao chép nguyên palette Weights

Gravity G có ít nhất các ngôn ngữ cảnh: ngoài trời tối/sét/đổ nát (3s,12s,59s), phòng áp lực vàng (120s), phòng thép xanh tím (269.933s,270.6s), cảnh nhân vật thoại sáng trung tính (300s), nội thất nâu (480s), tối xanh có rim/hiệu ứng trong suốt (700s), màn hình live trong kiến trúc (1100s). Học cấu trúc NPR từ Weights; ánh sáng, vật liệu, thời điểm và thiết kế của từng cảnh vẫn lấy Gravity làm chuẩn.

## 6. Chọn phương pháp theo thành phần

| Thành phần | Đề xuất kiểm chứng | Vì sao phù hợp bằng chứng | Không được ngầm giả định |
|---|---|---|---|
| Cơ thể nhân vật lặp lại nhiều góc | Mesh có thể tích, armature, IK/FK, corrective deformation; tách quần áo và các form anatomy quan trọng | Giải co ngắn chi, occlusion, grip và đổi góc bằng cùng dữ liệu | Không bắt nhân vật trông photoreal/game; không coi default human model là đáp án tạo hình |
| Đầu tròn/facial features | Head volume tùy góc cần thiết; eyes/brows/mouth là curves/mesh nét bám local head surface, shape keys/pose library; corrective theo góc có giới hạn | Mặt biểu tượng rất đơn giản, đầu vẫn có khối/shadow/rim | Không biến mắt thành eyeball3D hiện thực; không để facial nét trôi trên screen |
| Người phụ giải phẫu chi tiết | Mesh tạo hình đúng tỷ lệ + face planes/shape keys, line features và controlled shading | Profile, mũi/tai/râu, bàn tay và cơ vai hiện rõ | Không thay bằng generic muscular avatar cùng màu |
| Tay/nắm đạo cụ | Palm volume + finger chains + thumb opposition; pose library theo grip; constraints tới prop/contact | Bằng chứng F68 và F510–532: thumb/finger overlap, release, prop thickness | Không fake toàn bộ grip bằng một đường nắm cố định nếu góc/contact thay |
| Đạo cụ quay | Model3D có profile/bevel đúng; vật liệu NPR kết hợp vết bề mặt gắn tọa độ vật thể | Tạ/cuff có mặt trong, độ dày, bản lề và đổi hình chiếu | Không ép một texture frame nguồn lên mặt phẳng |
| Phòng/kiến trúc | Metric scene hoặc 2.5D có camera calibration, geometry đủ cho parallax/shadow/contact; phần xa phẳng có thể giữ native contour | Phối cảnh sàn–tường, vật che nhau, nhiều góc camera | Không cần dựng nội thất/mặt sau không xuất hiện hoặc không ảnh hưởng ánh sáng |
| Nét ngoài/nét trong | Silhouette line theo camera + artist curves/nét điều khiển; lớp màu và độ dày khác nhau | Nét ngoài đậm, nét anatomy mảnh, nét sáng hỗ trợ form | Không dùng cùng độ dày đen trên mọi cạnh hoặc bật wireframe |
| Màu/bóng/chất liệu | Cel bands với transition lựa chọn; mask bóng chỉnh theo form; soft gradient theo shot, rim riêng; grime/scratch object-space | Bằng chứng vận động viên, head, cuff, tạ và phòng Gravity | Không phân loại toàn video là “2-tone toon” hay painterly phủ noise |
| Sơ đồ, chữ, hạt, impact | Curves/Grease Pencil/geometry overlay có anchor; compositor/event layers | Weights6.4s,17s và Gravity x50/x-ray style | Không phải mọi FX đều cần volume3D; phải kiểm occlusion khi scene yêu cầu |

Grease Pencil là một ứng viên cho nét/FX/ảnh vẽ theo góc; nó không tự giải anatomy và volume. Cel/toon là cách tạo hình ảnh; không phải thay thế rig. Painterly texture chỉ bổ sung bề mặt; không sửa phối cảnh sai. Hybrid phải có ranh giới tọa độ rõ ràng giữa world, actor local, camera và overlay.

## 7. Bài kiểm chứng thật trong Gravity

### A. Đoạn đã có dữ liệu F8058–8265

Giữ target này vì đã có source/QA/asset V1; kết quả được nhập trực tiếp vào full timeline nếu đạt. Test cần bao phủ pose squat, thay biểu cảm, tay áo/tay/chân, contact, chuyển cơ thể/cận cảnh, x50 và FX, không chỉ render F8058 đẹp.

Ba lớp đối chiếu:

1. Hình: cùng zero-based F, cùng crop/kích thước; silhouette, form, face, hand, cloth, scene perspective, shadow/rim/material.
2. Motion: clip đầy đủ tại30fps; body volume/contact không giật, FX anchor giữ ổn định, camera/cut/biểu cảm trùng source.
3. Integration: đúng run/source commit/hash, không dùng reference texture; cảnh không mất màu/AA khi ghép; tài nguyên có manifest và dependency.

### B. Một đoạn có đổi góc thực sự của cùng nhân vật

Gói hiện có chưa đủ để chỉ định chính xác một đoạn Gravity liên tục chứng minh đổi góc; bảng ảnh 05:00 và11:40 cho thấy các góc hình cần tồn tại nhưng không chứng minh đường chuyển giữa chúng. Cần dùng full Gravity đúng hash hoặc shotmap gắn source để chọn đoạn tiếp theo, ưu tiên cùng round-head character, có xoay thân/đầu, tay che mặt hoặc camera đi qua một góc chéo.

Không dùng Weights để thay bài production test; không tự dựng turntable ngoài nội dung rồi đánh dấu PASS. Bài B chỉ PASS khi cùng asset/rig chuyển giữa các góc thật mà không thay bằng contour mới cho từng frame, giữ silhouette, expression và volume trong giới hạn đúng style.

### Điều kiện quyết định sau hai vòng

- Nếu camera/pose đã fit nhưng identity vẫn sai trên nhiều góc: sửa mesh/corrective, không tiếp tục dịch nét biểu cảm theo screen.
- Nếu mesh đúng nhưng bóng quá “game”: sửa shading/mask/line/composite, không tăng topology vô ích.
- Nếu contact/hand không bền khi đổi pose: sửa rig và constraint; không vẽ đè tiếp xúc từng frame.
- Nếu background chỉ sai ở camera khác: vô hiệu cache theo camera/geometry/light và tạo lại; không reuse cache để tiết kiệm giả.
- Nếu không cải thiện rõ qua hai vòng ở cùng nguyên nhân: ghi failure bằng frame/clip, thử phương án khác trên đúng shot; không nhân rộng lỗi sang toàn bộ892 segment.

## 8. Giới hạn kết luận và hành động kế tiếp

Đây là nghiên cứu bằng chứng thị giác và đề xuất kiểm chứng, chưa phải kết quả rig3D mới đã PASS. Nó không thay source audit, scene render hoặc QA toàn video. R11 đúng là render Blender có thực trong gói, nhưng không có cảnh final nào được chứng minh ở đây.

Root nên kết hợp kết quả này với audit code thực tại HEAD mới nhất, nghiên cứu tài liệu Blender chính thức, cùng full Gravity đã xác minh. Chỉ commit báo cáo/metadata/đặc tả vào repo công khai; giữ frame/clip reference ngoài repo công khai theo quy tắc bàn giao. Các path scratch ở đây dùng để truy xuất bằng chứng trong phiên, không phải đường dẫn persistent.
