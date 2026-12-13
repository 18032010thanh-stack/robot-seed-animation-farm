# GRAVITY HYBRID ILLUSTRATION SYSTEM — ĐẶC TẢ NỀN TẢNG V2.0

**ĐÃ ĐƯỢC NGƯỜI DÙNG DUYỆT — 13/12/2026.** Bản này tổng hợp đặc tả 24 mục đã duyệt thành tài liệu thực thi. V2.0 là phiên bản đặc tả của AI V1, không phải AI V2 hoặc phương án video thứ hai. Chưa có triển khai hay kết quả R10 mới. Đọc cùng `../02_AUDIT/GRAVITY_V1_R01_R09_AUDIT_AND_R10_SPEC.md` để lấy bằng chứng, module và chi tiết frame. Nếu có mâu thuẫn, yêu cầu đã duyệt trong file này ưu tiên hơn phương pháp nghiên cứu cũ; dữ liệu nguồn và bằng chứng thực tế vẫn là chuẩn kiểm định.

## 01. Phạm vi và mục tiêu khóa cứng
- Chỉ tiếp tục AI V1 của What If You Grew Up in 100x Gravity; cấm dùng source hay phương pháp sản xuất từ AI V2 của Gravity. Không làm lại từ đầu, không đổi dự án, không tạo video mới tương tự, không chuyển mục tiêu thành demo hay Production Master.
- Full video: 34.015 picture frames, 30 FPS, 1920×1080, hình 1133,833333 giây, container nguồn khoảng 1133,900045 giây. Frame F zero-based, t=F/30. Giữ toàn bộ nội dung, timing, camera, action, hiệu ứng, nhịp kể và âm thanh hợp lệ. MP4 nguồn duy nhất đúng hash trong CHECKPOINT_HANDOFF.json.
- Mục tiêu giống y hệt video tham chiếu về mọi mặt có thể tái tạo; không hạ chuẩn hoặc bỏ chi tiết quan trọng để báo hoàn thành. Không tuyên bố giống tuyệt đối nếu không có bằng chứng. Chỉ Blender tạo hình/render, GitHub render; không ảnh AI, không frame nguồn làm texture/mặt phẳng giả render. Reference pixels/audio chỉ dùng riêng để nghiên cứu và đối chiếu. Không công khai tài nguyên bên thứ ba nếu thiếu quyền phân phối.
- Đã duyệt phương pháp dưới đây. Không viết lại toàn bộ đặc tả hay lặp nghiên cứu từ đầu. Chuyển trực tiếp thành plan thực thi, kiểm chứng các giả thuyết kỹ thuật còn thiếu bằng chính cảnh thật. Có thể đổi phương pháp triển khai nếu có bằng chứng tốt hơn, không thay đổi mục tiêu hay ràng buộc.

## 02. Bài học từ Dream House và V1
Dream House A+B sử dụng construction drawing và mannequin 3D để giải quyết tư thế, trước khi tạo nét vẽ final 2D. Kế thừa nguyên lý gesture, construction, anatomy, silhouette, pose-to-pose, gaze, contact, clean-up và nhận diện ngữ nghĩa; không áp đặt quyết định chỉ dùng nhân vật final 2D của Dream House lên Gravity. Môi trường Gravity cũng mang thẩm mỹ minh họa, khác môi trường thiên về chân thực của Dream House. Tài liệu Dream House đính kèm chỉ tham khảo phương pháp, không phải yêu cầu sản xuất dự án đó.

R11 vector 2.5D cũ sát nguồn hơn R09 ở F8058/F8117 về dáng, nét vẽ, nếp áo, viền vàng, nhưng yếu về góc nhìn. R01–R09 có rig và hình khối, nhưng mất chất lượng hình họa, quá nhiều mesh, mô phỏng vải, fitting và sửa triệu chứng. Giữ R11 làm bằng chứng thẩm mỹ phụ, giữ năng lực cấu trúc đã kiểm chứng của R01–R09, MP4 gốc là chuẩn duy nhất. Không coi R09 hay R11 đã final. Không dùng một ảnh đẹp để chứng minh motion hay khả năng xoay 360 độ. Độ dày nét viền không chứng minh công nghệ tác giả; Hybrid 2D/3D Illustrative Animation là phương pháp tái tạo đề xuất đã duyệt, không phải kết luận về pipeline gốc.

## 03. Kiến trúc A+B+C+D (một hệ thống, một video)
A — Hình họa 2D xác định hình ảnh cần đạt: gesture, construction, nhận diện, tỷ lệ, giải phẫu cách điệu, silhouette, nét vẽ, biểu cảm, mảng màu.
B — Cấu trúc 3D giải quyết model/mannequin, rig, trọng tâm, camera, phối cảnh, contact, biến dạng và chuyển động.
C — Môi trường 3D minh họa: kiến trúc, đạo cụ, world-space layout, vật liệu, chiều sâu.
D — Tích hợp nghệ thuật: hệ thống đường nét, ánh sáng, đổ bóng, hiệu ứng, compositing và occlusion. Mỗi hệ thống có nhiệm vụ rõ, không phát triển thành 4 video hay 4 nhánh độc lập. Dùng chung Character Bible, Visual Bible, shotmap và dữ liệu pose.

## A. HÌNH HỌA 2D
### 04. Quy trình tạo hình
Gesture -> Construction -> Clean-up -> Rendering. Từ action nguồn xác định đường hành động, hướng lực, góc đầu/thân, độ nghiêng và trọng tâm; khối đầu, ngực, hông, limb/khớp; silhouette, đường bao, nét nội bộ và quần áo; cuối cùng ánh sáng và sắc độ. Chuyển thành dữ liệu điều khiển và thư viện, không chỉ tài liệu. Không sửa shader để che tư thế sai, không kéo méo hình vẽ cũ để giả góc nghiêng. Soi ngữ nghĩa từng hình (bộ phận tay, cổ áo, nếp vải, đạo cụ) trước khi dựng.

### 05. Character Bible / Visual Bible
Phân nhóm các phiên bản tuổi, cơ bắp, chiều cao, trang phục thực sự trong 892 phân đoạn đã index. Đo tương đối tỷ lệ đầu–thân, vai/hông, chiều dài chi, nhận diện đầu/tóc/mắt/brow/miệng, giải phẫu và bảng màu từ nguồn. Chọn các góc front, 3/4 trái/phải, profile, back, high/low-angle thực sự xuất hiện, không tạo hàng trăm góc vô ích. Semantic expression: neutral, cười, mệt, gồng, đau, các khẩu hình nguồn cần. Hướng đầu, camera, trục mặt, gaze và biểu cảm là tham số độc lập. Tạo style sheet và landmark/pose anchors cho mỗi family; dùng lại phần đã đạt. Tỷ lệ/độ dày nét/màu chính xác phải đo từ nguồn, không lấy số minh họa trong chat làm thông số thật.

### 06. Line system
- L1 silhouette ngoài nhân vật: đậm, tối, mềm, đọc rõ ở kích thước cuối.
- L2 cấu trúc cơ thể và trang phục: mảnh hơn, chọn cạnh chồng lấp và nét cần cho tư thế.
- L3 tay/mặt: nét ngón, mắt, miệng và nếp áo mềm, màu theo vật liệu/ánh sáng, không viền mọi cạnh. Tạo thuôn nét và giản lược chi tiết theo góc.
- L4 cạnh môi trường: mảnh, sắc độ gắn vật liệu, không dùng độ đậm nhân vật.
- L5 chi tiết vật liệu: chủ yếu mảng màu, texture, pigment; không biến mọi vết xước thành geometry.
- L6 ánh sáng và FX: nét vàng, phấn trắng, đường lực có chức năng kể chuyện.
Dùng Line Art/Freestyle/outline phù hợp cho silhouette; curve Bézier/Grease Pencil/stroke bám bề mặt cho nét nội bộ. Tận dụng native_canvas.py và nét vẽ V1 cũ. Kiểm soát thickness theo screen size, view/occlusion, taper, temporal stability, material/collection; không vẽ xuyên và không rung nét khi camera hoặc pose đổi. Benchmark chi phí số lớp, không mặc định bật mọi công nghệ.

## B. HÌNH KHỐI VÀ CHUYỂN ĐỘNG 3D
### 07. Ba chế độ biểu diễn trong cùng hệ thống
2D Illustration: cảnh minh họa phẳng hoặc góc cố định mà contour art đạt tốt hơn. Hybrid (ưu tiên nghiên cứu): khung/rig 3D và lớp nét vẽ/geometry cách điệu; có thể render hình họa 2D dựa trên pose 3D. 3D NPR: model có thể tích cho cảnh thay đổi góc, chuyển động và tương tác phức tạp. Không bắt buộc mọi model hỗ trợ xuất hiện trong final. Mỗi chế độ giữ cùng nhận diện, palette, nét, shading và continuity; quyết định dựa trên render cùng frame + motion, không chỉ tên công nghệ. Không làm 3 video test độc lập; tái sử dụng cảnh thật đạt chuẩn.

### 08. Pose, rig và contact
Giữ armature 58 xương và semantic controls nếu kiểm tra hiện tại đạt kỹ thuật. Sửa neutral design, tỷ lệ, pose, trọng tâm trước khi tăng rig/topology. World-space solve: root, pelvis, chest, head, elbow/wrist, knee/ankle, sole; camera trước fitting actor; IK/FK/pole khi cần, contact local với prop/sàn. Không lấy landmark 2D đơn lẻ làm chiều dài xương hoặc depth thật. Giữ bone-length và thể tích, cho phép squash/stretch cách điệu có kiểm soát. Pose-to-pose: key, breakdown, in-between, holds/cuts đúng nguồn; không tự nội suy qua hành động không tồn tại. Kiểm posture quỳ/gồng ở F8058/8117, đùi quá phồng, gấu áo, trục thân, chân trụ và hướng lực. Cùng model/rig phải giữ nhận diện qua các góc cần thực hiện. Nếu hình họa 2D là final, dùng pose 3D và dữ liệu depth/occlusion hỗ trợ.

### 09. Bàn tay và đạo cụ
Trước tiên xác định prop transform/size, palm orientation, wrist, elbow, ngón thấy được từ camera, rồi giải contact. Giữ topology nối tay/cẳng tay nếu đúng; chỉnh tỷ lệ palm/fingers và silhouette. Dùng semantic grasp library theo hành động thật (relax, fist, support bowl, curl/release, chống đất và các nhóm khác cần thiết). Điểm contact trên surface bát, lòng tay/ngón đỡ thành, ngón cái đối lực; tránh nearest-union vô danh, không lặp voxel union cho từng frame. Giải đồng thời bát + tay + khuỷu + thân; không chỉ tối ưu ngón. Kiểm ngón cái xuyên, gap, ngón dài tách như răng lược, pose, độ che bát, trượt contact. Nét ngón có chọn lọc, không tạo thêm ngón/đốt/nét không thấy. Kiểm F7958–7966, F7969, F7974, F7990–7994 và F8058/8087/8117. Bát có hình khối đúng, rim đúng góc, không thay kích cỡ để che lỗi.

### 10. Trang phục theo pose
Giữ R07 sửa spike/Solidify và R09 cache/provenance, nhưng tạm loại full-cloth bake mặc định. Garment mesh đúng kiểu áo nguồn, neckline, sleeve ports, vai và gấu; weight theo semantic, kiểm evaluated post-subdivision surface. Armature + corrective shape keys/driver theo pose cho quỳ, cúi, nâng bát, gập tay; gấu áo phủ đúng hông/đùi. Nếp lớn mô tả lực kéo/nén bằng geometry/normal, nét vẽ bám mặt cho chi tiết. Không nhăn vụn toàn áo; không dùng hard pin hay tăng clearance để chữa sai pattern. Kiểm intersection, normal, modifier, gấu áo và cổ tay. Secondary cloth chỉ khi chuyển động vải độc lập thật sự cần và garment design đã đạt. Giữ cache tùy chọn, không dùng cache lỗi. Soi F7989–7991, F8060–8065 và key F7954/7969/7994/8058/8117.

## C. MÔI TRƯỜNG 3D MINH HỌA
### 11. Dựng thế giới nhất quán
World Geometry (sàn/tường/trần/cột/hatch/khung), Props, Surface Illustration, Environmental Lighting. Khôi phục chi tiết phong cách từ V1 cũ; dùng UV/pigment/texture tự tạo cho mảng sờn, vết nứt, bong sơn, không tạo hàng nghìn mesh không mang giá trị. Tạo geometry/instance cho cửa, khung, ốc, vật cần depth/parallax/occlusion/shadow. F7954–7994: tường xanh tím, hatch/cửa ánh vàng, ốc, vết tróc, góc tường và bóng; F8058: sàn có nét nứt/hõm, ánh phản xạ, bóng contact không tròn giả. Office khoảng 0:11: chiều sâu hàng cột/cửa kính/bàn ghế/trần đèn, màu xanh lạnh–vàng ấm, nội thất trung tính, nét cạnh mảnh. Cảnh phải đọc rõ các lớp gần/trung/xa. Không dùng projection từ camera cố định cho cả không gian thay góc. Không xây nội thất/mặt khuất vô ích ngoài phạm vi camera, shadow, reflection và tương tác thực tế.

### 12. Asset và tự build
Kiến trúc đặc thù/địa điểm trọng lực: tự build/kitbash khi cần. Bàn, ghế, thiết bị, máy móc, cây/xe/nhà phụ chỉ khi cảnh cần: ưu tiên asset free phù hợp, đã xác minh import/geometry/texture/scale/origin/license, được chỉnh sửa. Tái sử dụng/instance phần lặp. Đưa tất cả về cùng palette, NPR, độ chi tiết và line profile; không ép asset photoreal lệch style. Không tìm asset vô hạn hay thu thập asset chưa có nhu cầu; phân biệt quyền sử dụng và quyền đưa source/asset lên repo công khai.

### 13. Camera
Xác định shot boundary, điểm tụ, vị trí tương đối tường/sàn/đạo cụ, lens/camera motion, actor root và screen scale. Giải world geometry/camera trước actor fitting. Không counter-rotate actor để giả camera; không nhầm camera move với model turn. Check parallax, foreshortening, visibility, occlusion và liên tục đúng timing. Chọn camera perspective/ortho theo đúng shot. Không yêu cầu turntable ngoài timeline; đủ các góc thật cần thiết, không tự khẳng định nguồn xoay đủ 360°.

## D. TÍCH HỢP NGHỆ THUẬT
### 14. Shader và ánh sáng
Một material family: base palette -> form shadow bands -> controlled gradient -> line art -> rim light -> local light spill -> compositor. Ưu tiên hình dạng biên bóng và độ tương phản, không chỉ RGB trung bình. Giữ cast/self/contact shadow có chủ đích. F7990/7994: nguồn sáng vàng vùng bát hắt lên tay/cổ/mặt/trang phục, mảng tối trên đầu, chuyển sắc mềm, viền vàng sáng, hơi nóng và glow, môi trường xanh tím. Light neo prop trong world; mask emission/glow, kiểm cả shadow/occlusion. Steam bán trong suốt, không dây sáng cứng; không overexpose cả khung. Giữ chart và biểu cảm R08, sửa biên màu R09 và timing F7988–7994; F7989 bắt đầu cười, F7991 mắt đã nhắm cong theo nguồn. Nét mặt bám đầu, không trượt. Giữ Cycles làm đối chiếu, Eevee/Shader to RGB chỉ benchmark nếu lợi ích rõ, Shader to RGB là Eevee-only. Không đổi renderer toàn dự án khi chưa có proof. Dùng render passes nếu giúp tái sử dụng/kiểm định hiệu quả, không tạo pipeline đắt chỉ vì có tính năng.

### 15. Compositing 2D/3D
Mọi lớp cùng camera, hệ tọa độ, timing, ánh sáng, depth/occlusion. Có geometry hỗ trợ depth/shadow hoặc mask theo vật thể cho tay che bát, vật đi trước nhân vật, cửa che người, bóng tiếp xúc, ánh sáng hắt. Không ghép nhân vật như sticker luôn trước background. Nếu cache backdrop, chỉ dùng output Blender do dự án tạo, hash đúng camera/lighting/material/dependencies, invalidate khi thay đổi. Kiểm frame đầu/cuối và giữa đoạn, không để nét hoặc mặt nạ nhấp nháy, alpha sai.

### 16. FX và nhịp kể
Xương, chữ x50, mũi tên, nét phấn, đường lực, steam, glow, hạt và biến đổi cơ thể theo đúng ý nghĩa nguồn. Neo vào rig/world/contact đúng action; FX follows pose, không dùng hiệu ứng che lỗi. Geometry/curve/Grease Pencil/text/compositor hoặc phương pháp nhẹ đủ chất lượng. Không mô phỏng particle/cloth phức tạp nếu stroke animation giải quyết tốt hơn. Bảo toàn cut, timing, nhịp thông tin, chuyển trạng thái và đồng bộ hình-âm thanh.

## E. KHẮC PHỤC LỖI VÀ SOURCE
### 17. Error ledger bắt buộc
Đọc bảng lỗi chi tiết và ảnh/clip trong 02_AUDIT. Các mốc: F7954 (đầu–cổ–vai, phòng); F7958–7966 (tay nhận bát sai); F7969/F7974 (grasp, bát lộ, ngón); F7988–7994 (timing biểu cảm, gập ngón, steam, ánh vàng); F7990/F8060–8065 (spike đã từng xuất hiện, kiểm regression); F8058 (hông/đùi/thân, gấu áo, sàn); F8087 (far brow/eye, giữ chart R08); F8117 (pose, nắm tay, FX); 0:11 (office nhiều lớp). Không chỉ sửa ví dụ: rà các cảnh thực tế chịu chung nguyên nhân, tìm thêm lỗi. Mỗi lỗi ghi source frame/range, evidence, nguyên nhân, fix, module/dependency, tiêu chuẩn PASS, regression và hash/commit. Lỗi đã sửa phải xác minh, không lặp lại vô ích.

### 18. Module map tại checkpoint đã kiểm toán
- `gravity/volumetric/character.py`: giữ rig, sửa pose/character design; `hand_cage.py`, `hand_skin.py`: chọn topology liền, giảm xử lý lặp, explicit contact.
- `face.py`: giữ nét bám đầu và chart, semantic expression/gaze; `garment_cage.py`: sửa neutral pattern và weights; `garment_bake.py`, cache/prep: chuyển tùy chọn, dependency đúng.
- `materials.py`, `rise_head_style.py`, `cup_lighting.py`: NPR, shadow, gradient, rim/spill/glow; `environment.py`, `camera.py`, `cup_stage.py`: không gian và camera trước pose.
- `gravity/native_canvas.py`: tận dụng đường nét cũ ở phạm vi phù hợp; `gravity/build_volume.py`: profile kinematic/cloth, tích hợp và gate đúng, không bypass.
- Dùng các file module hiện có, không bắt buộc đổi tên hay viết lại. Cập nhật CHECKPOINT, production_manifest, QA và docs hiện hành, không tạo trùng tài liệu. Kiểm HEAD mới hơn nếu có, giữ commit lịch sử và baseline.

## F. TRIỂN KHAI, KIỂM ĐỊNH VÀ MỞ RỘNG
### 19. Các cảnh thật để khóa nền tảng
- CUP: F7954–7994, 41 frame (1,367 giây). Hình họa, bàn tay, biểu cảm, áo, bát, ánh sáng.
- RISE: F8058–8117, 60 frame (2 giây). Silhouette, pose/trọng tâm, trang phục, nét vẽ, FX.
- OFFICE: cảnh khoảng 0:11, xác minh boundary thực trong shotmap; kiểm world 3D minh họa, line hierarchy, camera và tích hợp.
- CAMERA: chỉ bổ sung nếu nhóm trên chưa chứng minh đủ đổi góc; ứng viên F8266–8315 trong checkpoint, xác minh boundary/ý nghĩa trước khi triển khai. Không cố định thời lượng thử vô lý; đủ clip hành động thật. Các cảnh đạt đưa trực tiếp vào final, không bỏ đi để làm demo khác. Ba nhóm không chứng minh mọi kỹ thuật 892 đoạn; bổ sung cảnh đại diện khi phát hiện family/kỹ thuật quan trọng chưa kiểm chứng.

### 20. Gate kiểm chứng
So sánh nguồn | bản tốt nhất cũ ở cùng frame (R11/R08/R07 tùy thành phần có bằng chứng) | bản mới. Cùng F, kích thước và crop không dịch timing; xem clip liên tục ở FPS gốc, kiểm cut/pose/contact, đặc biệt frame rủi ro giữa các key. G1: thiết kế, silhouette, tỷ lệ, nét, vật liệu, ánh sáng, môi trường, góc nhìn. G2: motion, continuity, contact, rig và biến dạng, nét ổn định, FX/timing. G3: cảnh hoàn chỉnh, tích hợp, hậu kỳ và audio ở đúng giai đoạn. Nếu repo có định nghĩa G1/G2/G3 khác, dùng đúng schema repo, giữ toàn bộ tiêu chí này, không tự ghi PASS sai. Không dùng số xương/mesh, chỉ số overlap/RGB hoặc workflow SUCCESS để thay visual review. Chỉ cho phép APPROVED/final khi evidence thực sự đạt; giữ nguyên chứng cứ FAIL/diagnostic.

### 21. Phân cấp lỗi và chống sa lầy
P0: sai hệ thống/giải phẫu/action/contact/pose/góc nhìn nghiêm trọng, chặn cảnh phụ thuộc. P1: sai phong cách, silhouette, bố cục/ánh sáng dễ thấy; sửa trước final scene. P2: chi tiết nhìn rõ và có giá trị, gom nhóm để render. P3: sai khác khó thấy, cân nhắc giá trị xử lý; không biến thành cớ bỏ chất lượng. Hai vòng sửa không tiến bộ rõ: xem lại nguyên nhân và đổi phương pháp, không lặp retry, không tăng độ phức tạp vô nghĩa. Cảnh độc lập vẫn tiến hành song song; phần phụ thuộc phải đợi nền tảng đạt. Không kiểm thử lại cái đã đạt nếu không bị ảnh hưởng.

### 22. Sản xuất toàn bộ 19 phút
Tận dụng 892 editorial/index segments, 23 content blocks, 25 resource groups trong manifest; đó là số đã index, không phải hoàn thành. 889 chưa triển khai, 3 legacy candidate, 0 final tại checkpoint. Phân nhóm character/motion/environment/camera/lighting/FX families; khóa phiên bản và dependency. Dùng spec này lập plan có owner/module, input/output, range, risk và gate. Benchmark chi phí xử lý trên scene thật khi cần (R05 khoảng 51,1 runner-giây/frame gồm build/ghi output, không phải render thuần hoặc wall-clock). Chỉ canary/risk frames cần thiết trước batch lớn, xác minh GitHub artifact download, runner/timeout, memory/disk; bake stateful trước chunk; split/recover đúng job lỗi và chỉ rerender affected ranges. Không dùng frame sai quality chỉ vì hash đúng. Không busy-poll hoặc tạo hồ sơ lặp; trong lúc render tiếp tục nhiệm vụ độc lập. Lưu source/artifact/license/manifest/checkpoint bền vững; gửi preview thật ngay khi có, không chờ người dùng duyệt.

### 23. Workflow thực thi
Tiếp quản -> xác minh video/source/checkpoint -> dùng đặc tả V2.0 đã duyệt lập plan -> sửa A+B+C+D theo dependency -> kiểm chứng CUP/RISE/OFFICE, camera khi cần -> render GitHub, đối chiếu và regression -> khóa các hệ thống đạt -> mở rộng các family và hoàn thiện từng cảnh -> kiểm đủ 34.015 frame, ghép audio đúng timing và quyền -> tối thiểu 3 vòng QA toàn video (hình ảnh/tiểu tiết; motion/tương tác; continuity/FX/âm thanh) -> VIDEO_FINAL.mp4 + đối chiếu, source, asset/scene, manifest và bằng chứng. Không đồng nhất 3 vòng QA với 3 lần full render; chỉ rerender phần ảnh hưởng. Kiểm duration, fps, frame coverage, codec, AV sync, không duplicate/missing ngoài holds nguồn. Không giả đã nghe audio nếu không kiểm được.

### 24. Điều kiện kết thúc
Không dừng ở plan, nghiên cứu, hình preview, clip ngắn hoặc render SUCCESS. Mục tiêu cuối là toàn bộ Gravity giống y hệt nguồn về chất lượng hình ảnh, chuyển động, bố cục, timing, hiệu ứng, âm thanh trong phạm vi có thể kiểm chứng. Tối ưu chi phí nhưng không hạ chất lượng. Không chờ phê duyệt từng bước, không yêu cầu nhắn tiếp; chỉ dừng chưa hoàn thành nếu gặp blocker thực sự không thể khắc phục, ghi đúng phạm vi thiếu, checkpoint đủ để tiếp tục. Tất cả phương pháp mới còn phải được chứng minh bằng Blender thật. Không giả định approval của đặc tả là approval kết quả render.
