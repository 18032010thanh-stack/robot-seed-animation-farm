# Gravity V1 — kiểm toán nền tảng tại commit 66919c6

## Phạm vi và mức độ xác minh

Đã đọc `HANDOFF_PROMPT.txt`, `STYLE_RESEARCH_SPEC.md`, `AGENTS.md`, `gravity/AGENTS.md`, skill `blender-animation`, checkpoint/README/production/control, cấu hình và driver render, mã geometry/material/pose/camera/FX/cache được yêu cầu, các hồ sơ QA liên quan và toàn bộ 16 bản đồ phân đoạn dưới dạng JSON. Chỉ kiểm toán nhánh `gravity-full-native-20261213` tại commit `66919c6b417b478e23499519acc365c55aa505f3`; không đọc V2, không dùng lại source của dự án khác, không sửa repo và không render trong kiểm toán này.

Đây là kết quả kiểm tra mã và bằng chứng đã lưu. Những nhận xét hình ảnh của R11 bên dưới được gắn với hồ sơ QA gốc; không được coi là việc người kiểm toán đã xem lại toàn bộ 60 cặp frame hay nghe audio. Việc kiểm tra ảnh/video mới do nhánh nghiên cứu hình ảnh thực hiện riêng.

## Kết luận kỹ thuật

V1 hiện có một **bộ máy xuất hình vẽ theo góc thành mesh Blender thực**, cùng nhiều dữ liệu đối chiếu, timing và kiểm soát render có giá trị. V1 chưa có một nhân vật với thể tích giải phẫu và armature dùng được qua các góc, cũng chưa có căn phòng 3D để camera orbit đúng nghĩa. Có mesh và dùng Cycles không làm cho cấu trúc nhân vật trở thành một model có thể tích. Bằng chứng trực tiếp nằm ở đường tạo vertex, hệ camera và cách pose được đánh giá.

Hướng nâng cấp hợp lý là giữ nguyên lịch sử và các thành phần hạ tầng/quan sát đã kiểm chứng; xây thêm một nhánh triển khai geometry/rig không phá bản cũ; dùng chung thông số nhận diện, timing, màu và đồ họa 2D phù hợp. Chỉ chuyển các shot sang hệ mới sau khi scene thực, chuyển động, contact và góc nhìn đều có bằng chứng đạt. Không có cơ sở để gọi một phương án mới là tốt hơn chỉ vì dùng armature, NPR hoặc 3D.

## 1. Trạng thái thực tế đã kiểm tra

| Thành phần | Bằng chứng | Kết luận |
|---|---|---|
| HEAD bàn giao | `66919c6b417b478e23499519acc365c55aa505f3` | Trùng HEAD trong gói bàn giao |
| Cảnh final | `CHECKPOINT.json`: `visual_final_scenes=0` | Chưa có cảnh final |
| Full video | `full_video_rendered=false`, `full_video_qa_passes_completed=0` | Chưa render/QA toàn phim |
| Render R11 | `qa/github_motion_r11.json`, run `49035705925`, commit `a1adb472145b183bcd09d53e55674460f772e8d0` | 60 PNG, 60 native receipt, F8058–8117, 30 FPS, 1920×1080, MP4 2 giây không audio, PASS kỹ thuật |
| Chất lượng R11 | Ba review `wide_r11_overall_actual_review`, `wide_r11_body_motion_actual_review`, `rise_r11_motion_actual_review` | Có sai lệch đồ họa và lifecycle FX; không PASS hình ảnh/chuyển động toàn cảnh |
| Sửa mới hơn | N3 head/cache, F contact, R12b/c, FX O/P/Q, insert N9 | Là các ứng viên/phần sửa riêng; không có quyền kế thừa motion PASS từ R11 |
| Runtime đang dùng | `render-project.json`, `render_config.json` | Blender 4.3.2 Linux x64, Cycles CPU, 16 samples, Standard/None, seed871; không phải EEVEE |
| Chỉ mục | Kiểm tra trực tiếp 16 file JSON, SHA256 và interval | 892 phân đoạn bao phủ đủ F0–34014, 0 gap, 0 overlap; 7.563 frame đã ghi nhận quan sát |

Tất cả 16 SHA256 của bản đồ khớp `shotmap_index.json`. Có 12 ranh giới partition là continuation, không phải 12 cut mới. 892 là số phân đoạn lập chỉ mục, không phải số cảnh đã dựng hoặc số shot độc lập đã xác minh hoàn chỉnh. 7.563/34.015 là khoảng 22,23% số frame được nêu rõ là đã quan sát trong chỉ mục; một số review bổ sung nằm ngoài con số bảo thủ này.

## 2. Geometry và camera thật sự hoạt động như thế nào

### Native Canvas

`native_canvas.py` mô tả rõ tọa độ canvas x-phải/y-xuống, chuyển thành `(x, -y, depth)` dưới camera trực giao. `Canvas._emit()` tạo mọi vertex của mỗi mesh ở `(x, -y, 0)` rồi gán `obj.location.z` bằng thứ tự vẽ nhân `layer_step`. Mỗi phần tô/nét là một mặt phẳng đã triangulate; Z phục vụ thứ tự che phủ, không phải chiều sâu giải phẫu hay bề dày của vật thể. Đường Bézier được flatten thành polygon; stroke thành tam giác, clipping cũng diễn ra trong 2D.

Đây là native mesh hợp lệ, không phải Cairo raster hoặc reference image plane. Cần giữ phân biệt đó: tính hợp lệ của Blender renderer đã đạt, còn khả năng đổi góc không đi theo tự động. Hệ thống hiện thiếu mặt sau/mặt bên, topology liên tục, hướng pháp tuyến theo bề mặt và occlusion theo không gian của một actor có thể tích.

### Driver và camera

`build_scene.py` đặt camera `(480,-270,1000)`, rotation `(0,0,0)`, `ORTHO`, scale960. Camera thực không được orbit theo scene; tuple từ `wide_camera()` được áp thành transform 2D lên canvas. F8058–8117 chủ yếu dịch nhẹ và zoom cuối shot; nó chưa kiểm được disocclusion/parallax của một căn phòng 3D.

`build_closeup.py` cũng dùng camera trực giao scale960 cố định. Tác giả đã phải vẽ lại phối cảnh của insert trong một module khác. Điều này tạo được một ảnh chiếu riêng nhưng chưa chứng minh cùng một actor giữ hình khối khi thay camera.

### Rig và animation

`CONTROL_Skull`, `CONTROL_Hip`, `CONTROL_Knee*`, `CONTROL_Foot*` được tạo sau khi geometry hoàn tất, dưới dạng Empty để hiển thị tọa độ. Role ghi rõ `procedural contour control`. Chúng không là armature, không có deform modifier, vertex weights, IK/FK, joint limits hay contact solver.

`character_native.py:wide_layout()` và `draw_character()` nội suy landmark màn hình, trừ camera 2D, rồi warp contour theo nhóm `left/right/torso/junction`. `_contour_keys()` và `_keyshape_delta()` yêu cầu các path có cùng cấu trúc control point. Dữ liệu load F8099/F8108 và đầu/tay/hem tách kênh là nghiên cứu timing đáng giữ; nó không phải phép đo giải phẫu 3D.

Driver reset scene bằng `read_factory_settings` và dựng lại geometry từng frame. File `.blend` hiện lưu ở frame đầu là snapshot chỉnh sửa được của frame đó, không phải file chứa một rig và animation đầy đủ để scrub toàn đoạn. Source Python mới là nơi đánh giá chuyển động. Đây là hạn chế cấu trúc quan trọng khi mở rộng hàng trăm shot.

### Vật liệu và ánh sáng

`Canvas._material()` dùng Emission + Transparent qua Mix Shader. Màu, gradient và độ trong được lập trong CanvasUV; `room_native.py` thêm noise/pigment và trường chiếu sáng từ tọa độ vẽ. Nét rim, shadow, crease chủ yếu là các mặt màu được vẽ thêm. Chúng có thể tạo cảm giác khối và có chất lượng riêng, nhưng không nhận ánh sáng hay thay đổi theo pháp tuyến như model 3D.

`head_native.py:draw_head()` dùng một contour `_HEAD`, gradient nhiều mốc, ellipse/miếng crescent và các path khuôn mặt được đặt phía trước. Các state mặt theo frame là dữ liệu biểu cảm hữu ích, nhưng không có bề mặt đầu quay trong không gian hay hệ biểu cảm dùng cho nhiều góc. Chuyển nó lên sphere mà không hiệu chỉnh hình chiếu sẽ không tự giữ được style.

`room_native.py` có các tọa độ kiến trúc cụ thể (vault/window/wall corner/floor ellipse), noise native và 36 coefficient wall illumination. Đây là phép tham số hóa ảnh chiếu của góc tham chiếu. Không nên nhầm noise3D của shader với căn phòng 3D: input noise vẫn là CanvasUV của mặt phẳng.

## 3. Nguyên nhân gốc của vòng sửa kéo dài

| Nhóm lỗi | Cơ chế trong code | Biểu hiện/evidence đã có | Cách xử lý nền tảng |
|---|---|---|---|
| Rách junction hoặc thừa lobe | Các contour áo, cổ tay, bàn tay và shadow dùng warp/đường bao độc lập; cùng một cạnh có thể được vẽ nhiều lần | R12b upper-cuff gap/spur trong checkpoint; insert N7/N8/N9 giữ regression; `insert_hand_domain_reassessment.json` chuyển sang gray strips và explicit occluder | Geometry liên tục cho cơ thể/trang phục; một cạnh thấy được có một chủ sở hữu; correction phụ thuộc pose/góc, không patch opaque che lỗi |
| Nét sáng và bóng tách khỏi khối | Highlight dựng như path/field riêng, không suy từ bề mặt và ánh sáng | Sleeve H3/H4, ankle ridge, `_surface_reflection()` cần unsigned-distance guard để ngăn false zero crossing | Dùng mesh normals + art direction cho form lớn; chỉ giữ nét vẽ cho chi tiết có chủ đích, gắn vào bề mặt/rig |
| Phải vẽ lại khi cắt góc | Source lưu hình chiếu, không có geometry 3D làm nguồn chung | `closeup_native.py` có 1.735 dòng riêng và các key contour F8118/8130/8137/8139/8143; insert không phải crop của wide | Model/rig duy nhất, shot camera riêng; corrective shape theo góc chỉ khi source cần |
| Trôi tỷ lệ qua pose | Nội suy control point không bảo toàn chiều dài xương/thể tích hoặc bề mặt | `_keyshape_delta`, `upper`, `initial_upper`, `warp_group` và nhiều correction cho cùng nhóm chi | Bone length/volume có kiểm soát; IK contact và corrective deformation; dùng landmark đã đo để fitting render |
| Camera và actor dính nhau | Scene-wide 2D scale/translation ảnh hưởng mọi lớp; dữ liệu camera và pose cần liên tục trừ qua `_world()` | `wide_camera`, `_world`, load channels; cache flat-only | Camera giải riêng từ background; actor pose giải trong world space; xác minh feet/world anchors |
| Chỉnh một frame làm hỏng frame khác | Field alpha/topology/lifecycle có điều kiện cục bộ và nhiều onset/end cùng lúc | FX window child support hết trước/muộn khác source; N8 sửa early nhưng late chưa pass | Tham số event/key theo nguồn, kiểm cả onset/end/neighbors; cùng nguyên nhân xử lý như một nhóm |
| Tốn render/QA cho chi tiết quá sớm | Từng nhóm nếp áo/vết xước được làm khi model/camera/rig chưa có kiểm chứng tổng thể | 0 scene final dù có rất nhiều candidate archive và QA record | Khóa silhouette, topology, volume, camera, contact trước; rồi shader/line treatment; cuối cùng detail |

Không suy ra mọi việc vẽ 2D là sai. Với infographic, chalk, impact frame, speed line và shot thật sự phẳng, native contour/Grease Pencil vẫn phù hợp. Vấn đề là dùng biểu diễn chiếu một góc như nền tảng chung cho nhân vật và bối cảnh đòi hỏi nhiều góc.

## 4. Quyết định giữ, nâng cấp, thay thế

| Hệ thống | Quyết định | Phạm vi sử dụng và điều kiện |
|---|---|---|
| `control/` freeze/plan/run/receipt/assemble/recovery | Giữ | Đã có đường GitHub chạy và thu artifact thật; rebind dependency cho source mới, không viết controller khác |
| 16 shotmaps + bridge + source identity | Giữ | Dùng làm chỉ mục đầy đủ; kiểm thêm motion/cut đúng những nơi sản xuất cần |
| Palette, tỷ lệ silhouette, layout, timing, expression events đã đo | Giữ/chuyển đổi | Dùng làm mục tiêu fitting world-space; không coi landmark2D là joint3D |
| `native_canvas.py` | Giữ như module vẽ phẳng | Chalk, diagrams, overlays, view-dependent details; không ép làm toàn bộ actor multi-view |
| FX/chalk reveal order | Giữ phần đã chứng minh | Giữ onset8071, circle closure8092, x→5→0; sửa morphology/lifecycle còn sai đúng cửa sổ |
| Room material/wear nghiên cứu | Nâng cấp | Chuyển màu/procedural scale/chi tiết qua object/surface coordinates; xây geometry cần cho camera thật |
| Nhân vật/hand/body lõi | Thay cách biểu diễn, bảo toàn code cũ | Tạo geometry có thể tích và deform rig; giữ biểu cảm/nét 2D cần thiết; không loại bỏ các reference target đã đo |
| Áo, sleeve, wrist và seam | Nâng cấp cấu trúc | Geometry/weights liền, correctives theo pose; một shared boundary; hạn chế lớp alpha chồng |
| Camera chung | Thay bằng camera shot thực khi cần | Phối cảnh/orthographic phải theo bằng chứng shot, không bắt buộc perspective cho tất cả |
| EXR room W5/N3 | Giữ làm artifact cũ, hạn chế reuse | Chỉ hợp lệ trong phạm vi camera/source/runtime đã bound; không dùng cho orbit/perspective/new room |
| `.blend` cũ | Bảo toàn snapshot | Có giá trị edit/debug/provenance; không giả là rig animation library |
| Candidate thất bại | Bảo toàn với nhãn rejected | Tránh lặp lại cùng nguyên nhân; không nâng thành baseline |

## 5. Hai phát hiện tích hợp cần chặn ngay

### Mở rộng range hiện tại không tự dùng insert đã sửa

`build_scene.py` chỉ gọi `draw_character()` và FX mới ở `frame<=8117`. Với frame lớn hơn, nó gọi `legacy_contours/weight.py:press()`. Insert sửa mới chỉ được gọi từ `build_closeup.py`, phạm vi F8118–8143. Vì vậy thay `[8058,8117]` thành `[8058,8265]` trong manifest hiện tại sẽ không tích hợp hệ insert mới; nó dùng lại đường vẽ legacy cho phần sau. Cần dispatcher/manifest shot-specific hoặc driver chung đã kiểm chứng, không dựa vào tên range.

### Cache phòng không mang theo được camera mới

`native_room_cache.py` kiểm CyclesCPU, runtime, dependency hashes, image hash, mesh count1274, ortho camera scale960, camera location và zero rotation. Consumer chặn roll/tilt, chỉ cho phép F8058–8117 và viewport nằm trong cache coverage. EXR 3840×2160 có provenance Blender hợp lệ, không phải reference pixels; nhưng nó vẫn là ảnh chiếu phẳng. Dùng cho camera orbit/perspective hoặc sau khi đổi room/shader phải tạo cache khác phù hợp hoặc render geometry thật. Không gỡ các guard để “cho chạy”.

Cache N3 mới có pixels tuyến tính trùng W5 theo record `qa/cache_head_n3_r12.json`, nhưng byte hash/runtime/cache identity khác với cloud R11. Không trộn ba danh tính này: local W5/N3, cloud R11 và source mới là các evidence scope khác nhau.

## 6. Các cảnh Gravity thích hợp để kiểm chứng phương pháp mới

Các mô tả sau lấy từ source index; phải xem lại MP4 đúng hash trước khi triển khai và trước khi gọi motion/góc nhìn là đã xác minh trong phiên này.

| Cảnh / frame | Nội dung theo bản đồ nguồn | Năng lực kiểm chứng | Vì sao ưu tiên |
|---|---|---|---|
| G_RISE_WIDE_A/B + LEGS_CLOSE, F8058–8265 | Crouch/load, insert chân, đứng lên và biến cố tiếp theo | Nhận diện, pose, hand-knee/foot contact, deformation, continuity qua cut | Có dữ liệu V1 dày; trực tiếp tận dụng thành quả |
| PART04_032, F7954–7994 | Trẻ nhận/nâng cốc tới miệng rồi hạ; mặt từ bên sang trước; hai tay ôm cốc | Head/face nhiều góc, rig bàn tay, grip, elbow/shoulder, prop contact | Cùng nhân vật/khung cảnh gần đoạn rise; tránh dựng demo tùy ý |
| PART04_012, F6807–6892; dense F6848–6878 | Từ nhân vật nằm trên pad, camera kéo/orbit lên toàn buồng | Volume, camera vs actor, parallax/disocclusion, room scale | Cùng resource family; camera khác thực sự |
| PART02_004, F2173–2266; dense F2190–2210 | Camera quanh giọt nước từ trên cao xuống góc thấp; 200KM/H + chalk | Room camera, particle/object depth, kết hợp2D/3D | Ít nhân vật, tách lỗi camera/environment khỏi rig |
| OPEN_001, F0–59 | Hero bay, orbit phía sau/trên cao và reveal mái nhà | Hero volume/cape, city depth, continuous camera | Hữu ích sau khi actor/room foundations ổn; nhiều asset mới nên không phải test đầu rẻ nhất |

Một frame đẹp hoặc quay turntable ngoài phim không thay các gate này. Rise một mình chưa đủ để chứng minh camera thay góc vì wide A chỉ dùng một move2D nhẹ.

## 7. Quy trình triển khai cụ thể đề nghị

1. Đóng băng source cũ tại commit nêu trên và giữ nguyên archive/manifest. Không xóa candidate có giá trị.
2. Xác minh MP4 gốc SHA256 `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`, decode/frame count/audio timing. Nếu hash khác chưa được xác minh, không đổi source.json.
3. Tách dữ liệu mục tiêu từ V1 (tỷ lệ, landmark, timing, màu) khỏi cách vẽ; tạo module actor/rig, chamber, camera, material và overlay riêng. Bắt đầu bằng protagonist/phòng thật cần dùng, không model nội thất vô hình.
4. Chọn nguyên tắc shader/render, pin identity. Cycles analytic normal-based NPR có thể giữ backend; EEVEE ShaderToRGB là thay renderer và phải benchmark trên runner, không kế thừa R11 speed/quality.
5. Kiểm chứng frame rủi ro của rise + cốc + camera room. Ghi rõ model/rig source identity và reason của corrective nào theo góc.
6. Render clip liên tục thật ít nhất2giây theo skill/control; thời lượng source có thể nhiều shot đúng cut, không chèn turntable. Xem clip và các key đã định.
7. Sau hai vòng không tiến bộ, dừng chỉnh từng path/field và xem lại representation/fitting/rig. Không cứ thêm hệ vật liệu để che silhouette/contact sai.
8. Chỉ nhân rộng resource family đã pass, rồi hoàn thiện từng shot, coverage/audio/continuity3 vòng. Không đánh dấu full complete khi chỉ có index.

### Gate đề nghị

- G1 graphics: đúng frame nguồn, silhouette, face/curl, hand anatomy và grip, chân/áo/liên kết, camera, vật liệu/ánh sáng; crop vùng quan trọng nhưng phải xem toàn frame để không sửa lệch context.
- G2 motion: 30FPS cùng source index, contact không trượt/tách, volume qua góc, facial feature/line không “bơi”, held pose đúng nhịp, đoạn cut wide→insert→wide cùng actor; kiểm normal-speed thực tế và không tự nhận đã nghe.
- G3 full: mọi interval đã pass, không missing/duplicate frames, decode34015pictureframes, 1920×1080/30FPS, đúng audio tail1133,900045s, continuity/effects/audio complete. Ba vòng QA không đòi render toàn bộ ba lần.
- Tách automated pass khỏi visual pass. Sai lệch nghiêm trọng về nhân vật/action/góc/rig/contact là blocking, dù artifact hợp lệ và workflow xanh.

## 8. Đường render GitHub đang có

`.github/workflows/gravity-native.yml` đã có `push` đúng nhánh `gravity-full-native-20261213` với path `gravity/render-request.json` hoặc chính workflow. Vì vậy một commit source/manifest/request hợp lệ qua GitHub connector có thể kích hoạt run; không cần gh đăng nhập hoặc tool dispatch mới. Cần kiểm tra không có run trùng trước khi request.

Workflow đang dùng action pin SHA, checkout đúng `github.sha`, `persist-credentials:false`, `fail-fast:false`, max-parallel từ manifest, timeouts, upload artifacts ở `always()`, assembly kiểm coverage/hash và có cài FFmpeg nếu thiếu. Đây là cơ sở tốt để giữ lại. Các quyền repo không bảo đảm queue/runner hiện tại; phải xem run/job/artifact thật.

Manifest hiện chỉ có G_RISE_WIDE_A60frames, `stage:preview`,1runner,20s/frame estimate, startup220s. Hồ sơ R11 ghi render riêng 6,11–6,30s/frame (median6,17), tổng370,55s cho60frames, cache render136,91s; đó không là thời gian full pipeline và không dự báo model3D mới. Không mở full34.015frames trước khi đo cảnh mới và visual gate.

Artifact gồm PNG/scene/EXR/receipts qua GitHub Actions, không commit media binary vào git. Reference image/audio không đưa lên public repo. Source/research/spec/checkpoints có thể commit trên nhánh hiện có, các asset bên ngoài phải có giấy phép sử dụng và phân phối riêng rõ ràng.

## 9. Những việc chưa được kiểm chứng bởi audit này

- MP4 Gravity gốc chưa được audit này tải/giải mã; parent đang phục hồi.
- Không có model3D/rig mới, no new render, no new visual pass trong audit.
- Không đánh giá phần mềm authoring gốc của tác giả từ code V1. V1 chỉ cho thấy phương pháp tái tạo trước đó.
- Không claim nghe audio hay kiểm toàn bộ video ở normal speed.
- Một số JSON production status cũ (ví dụ timeline/asset register/issues) chậm hơn checkpoint; phải cập nhật thống nhất sau khi có evidence mới, không sửa thành PASS vì đã đọc.

## Bằng chứng repo chính

Mọi đường dẫn dưới đây thuộc `gravity/` của commit `66919c6b417b478e23499519acc365c55aa505f3` trừ khi ghi khác:

- `CHECKPOINT.json`, `README.md`, `docs/PRODUCTION.md`, `control/MASTER.md`.
- `analysis/source.json`, `analysis/shotmap_index.json`, toàn bộ16 `analysis/shotmap_*.json`, `timeline.json`.
- `build_scene.py`, `build_closeup.py`, `native_canvas.py`, `character_native.py`, `head_native.py`, `room_native.py`, `closeup_native.py`, `contact_native.py`, `rise_fx.py`, `native_room_cache.py`, `legacy_contours/weight.py`.
- `render_config.json`, `render-project.json`, `render-request.json`, `ASSET_REGISTER.json`.
- `qa/github_motion_r11.json`, `qa/wide_r11_overall_actual_review.json`, `qa/wide_r11_body_motion_actual_review.json`, `qa/rise_r11_motion_actual_review.json`.
- `qa/cloth_r08_actual_review.json`, `qa/far_sleeve_r11h4_actual_review.json`, `qa/insert_hand_domain_reassessment.json`, `qa/cache_head_n3_r12.json`, `qa/issues.json`.
- Workflow root `.github/workflows/gravity-native.yml` và repo-local `.agents/skills/blender-animation/SKILL.md`.

