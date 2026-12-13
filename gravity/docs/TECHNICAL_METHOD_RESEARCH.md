# GRAVITY V1 — phương án kỹ thuật có căn cứ, 2026-12-13

## Trạng thái và phạm vi kết luận

Tài liệu này nghiên cứu phương pháp tái tạo; chưa chứng nhận hình ảnh hoặc cảnh nào PASS. Đã đọc `HANDOFF_PROMPT.txt` và `STYLE_RESEARCH_SPEC.md`. Nhóm kiểm toán source và root xác nhận toolchain hiện tại là **Blender 4.3.2 chính thức, Cycles CPU, 16 samples, Standard/None, 1920×1080/30**, vật liệu emission, camera ORTHO 960 và geometry chủ yếu theo tọa độ hình. Báo cáo bằng chứng hình ảnh được lập riêng. Không nghiên cứu hoặc sử dụng V2. Không render local.

**Đề xuất triển khai đầu tiên:** giữ Blender 4.3.2/Cycles để kiểm chứng một character có thể tích, armature, tay và mặt thật, camera theo cảnh; dùng shading NPR theo normal và nét vẽ bám model. Những shot minh họa phẳng vẫn được giữ native contour nếu đạt hình ảnh. EEVEE/Shader to RGB, Line Art và Toon BSDF là những lựa chọn có điều kiện, không mặc định cần đổi toàn bộ renderer.

Không thể suy ra chắc chắn phần mềm hoặc pipeline tác giả chỉ từ nét vẽ và một frame. Chuyển sang 3D cũng không tự bảo đảm giống nguồn: tỷ lệ, silhouette, bố cục, pose, vật liệu và nhịp dựng vẫn phải đo từ dữ liệu Gravity đúng version. Bản MP4 chuẩn thiếu hoặc sai hash chặn việc chứng nhận đồng bộ/full final; vẫn có thể hoàn thành công việc cấu trúc độc lập và kiểm chứng trên dữ liệu tham chiếu đã xác minh.

## 1. So sánh các phương pháp

| Phương pháp | Cơ chế và giá trị | Rủi ro khi áp dụng Gravity | Quyết định/kiểm chứng |
| --- | --- | --- | --- |
| Native contour theo screen space | Điều khiển trực tiếp đường bao/đồ họa tại camera cố định; giữ được nét thiết kế 2D | Góc nhìn, foreshortening, tự che khuất, cơ thể và bàn tay phải vẽ lại; nhiều bản vá phụ thuộc frame | Giữ cho diagram/insert phẳng và shot cố định có bằng chứng; không dùng làm mô hình nhân vật chung |
| Stylized 3D với vật liệu thông thường | Mesh có thể tích, cùng rig qua nhiều góc, camera/parallax và contact có cơ sở hình học | Dễ thành nhựa/game/cartoon khác nguồn; ánh sáng liên tục làm mất mảng vẽ | Dùng cấu trúc 3D; chỉ chấp nhận shader nếu so khớp nguồn |
| Cel/Toon shading | Giảm hoặc điều khiển số miền sáng tối; phù hợp mảng bóng có ranh giới rõ | Hai màu cứng không đủ cho bóng/gradient phức tạp; outline đồng đều làm hình giống sticker | Palette nhiều miền, biên có độ mềm theo từng chất liệu; dùng cùng model/pose/camera để so shader |
| Painterly NPR | Texture/brush/gradient tạo cảm giác minh họa và giảm bề mặt CG | Noise chạy trên màn hình, nhấp nháy, thêm chi tiết không tồn tại; chi phí authoring lớn | Chỉ thêm hiệu ứng có bằng chứng; UV/rest-space và seed ổn định, kiểm clip liên tục |
| 3D-driven hybrid 2D/3D | Geometry/rig chịu trách nhiệm volume, pose, camera và occlusion; curve/GP xử lý nét, biểu cảm, FX và sửa theo góc | Lớp 2D không bám đúng vật thể sẽ trượt/float; khó quản lý nếu mọi sửa vẫn là tọa độ màn hình | Ứng viên chính; mọi lớp có anchor và phạm vi góc rõ ràng |
| Grease Pencil/Line Art | Nét vẽ trong không gian 3D, line extraction từ geometry thật; bổ sung hand drawn lines | GP không tự tạo giải phẫu/rig; API4.3 đổi lớn; quá nhiều modifier tính occlusion lặp lại | Dùng API4.3 đúng pin; một collection line system trước, đo chi phí và temporal stability |
| Cycles analytical normal NPR + curve lines | Giữ renderer V1; mảng sáng dựa trên normal biến đổi theo model; curves bám bề mặt | Shading normal không tự biết vật cản/cast shadow; outline hull có thể lộ nội bộ | Proof đầu tiên nhanh, nhưng bắt buộc shadow/contact riêng và không coi form shading là chiếu sáng đầy đủ |

Shader to RGB được tài liệu Blender xác định là EEVEE-only, thường dùng BSDF→ColorRamp cho toon; không thể đặt node này vào Cycles rồi coi tương thích. Toon BSDF của Cycles là một lựa chọn khác, có Size/Smooth và diffuse/glossy components. [S1][S2]

## 2. Nguyên nhân cấu trúc của sửa từng tiểu tiết

Đây là phân tích cơ chế; kết luận cụ thể về file/module phải ghép với kiểm toán source hiện tại.

1. **Đường bao 2D không có lời giải duy nhất trong 3D.** Một contour đúng ở camera A không quy định mặt bên, độ dày, hướng ngón tay hay bề mặt khuất. Đổi pose hoặc camera cần thêm dữ liệu hình học. Extrude cả silhouette chỉ biến nó thành miếng bìa có độ dày, chưa tạo anatomy.
2. **Tọa độ màn hình trộn model, pose và camera.** Sửa vị trí cổ tay có thể đồng thời thay tỷ lệ cẳng tay, contact, độ sâu và chiều rộng đường viền. Không có xương có chiều dài ổn định để bảo vệ ràng buộc.
3. **Độ sâu layer không thay thế cơ thể liên tục.** Tăng/giảm depth có thể sửa một giao cắt nhưng gây sai occlusion ở frame khác. Cổ tay, cổ áo và nách cần quan hệ topology/skin/collision.
4. **Mảng bóng tách rời bề mặt.** Bóng/nếp áo vẽ riêng theo frame không biết normal, xương, bề mặt hoặc hướng sáng; mỗi pose khiến chúng cần sửa tiếp.
5. **Thiếu đơn vị sửa dùng chung.** Nếu tay trái, tay phải, closeup và medium shot dùng các contour không cùng hand model/rig, sửa một bản không tự sửa các bản kia.
6. **Cache theo camera bị nhầm với không gian.** Một nền EXR có provenance vẫn chỉ hợp lệ với các điều kiện đã tạo nó. Camera mới, parallax hoặc shadow interaction mới cần dữ liệu scene phù hợp.

Hướng xử lý: tách **thiết kế tài sản → topology/rest pose → rig → animation → camera → shader/line → compositing**. Dữ liệu đo 2D cũ vẫn hữu ích làm projection targets/landmark và design constraints, không tiếp tục dùng tất cả contour vertex làm primitive animation.

## 3. Shader NPR khả thi trên Cycles 4.3.2

### 3.1 Form shading theo normal

Một node group chung cho da, áo, quần, kim loại và môi trường; mỗi material có palette và vùng bóng riêng:

`Geometry.Normal → Normalize → Dot Product(N, L) → remap/clamp → ColorRamp → controlled gradient/detail → Emission → Output`.

`L` là hướng từ điểm đang shading đến key light trong world space; dùng một vector cố định cho directional key, hoặc `normalize(light_position - Geometry.Position)` cho point-like key. Với vector cố định, camera quay không tự làm hướng sáng quay. Hướng camera chỉ tham gia rim/line logic khi nguồn có hiệu ứng này. Geometry.Normal và Position là world space theo tài liệu; Vector Math có Dot Product/Normalize. [S3][S4]

Đề xuất authoring ban đầu là 3–5 miền màu với transition hẹp thay vì ngẫu nhiên thêm hàng chục patch. Đây là tham số thử nghiệm, không phải khẳng định nguồn dùng 3–5 màu. Palette, ranh bóng, độ mềm và hue của shadow phải đo tại shot thật. Giữ smooth normals ở phần mềm; hard edges/chỉnh normal có chủ đích ở xương hàm, crease cần thiết. Một bề mặt có normal sai không thể cứu chỉ bằng ColorRamp.

**Giới hạn bắt buộc ghi rõ:** `N·L` biết hướng bề mặt, không biết một cánh tay khác đang chắn sáng. Emission cũng không tiếp nhận shadow của light. Vì vậy phải bổ sung một trong các đường sau cho những shot cần nó:

- Shadow receiver/Shadow Catcher từ geometry và light thật, composite vào background tự render của Blender; ghi manifest chung camera/geometry/light. Cycles có Shadow Catcher pass, và kết quả phụ thuộc việc bật pass. [S5]
- Contact AO ngắn có kiểm soát, chỉ ở vùng cần; không coi AO là directional cast shadow. AO shader có chi phí đáng kể trong Cycles, cần đo trước khi phủ toàn scene. [S6]
- Với tự đổ bóng động phức tạp, thử Cycles Toon BSDF ở cùng shot. Không nối Shader to RGB vào Cycles. Nếu Toon BSDF không giữ palette, tách shadow pass từ render geometry của cùng shot rồi composite có kiểm chứng, hoặc mở nhánh benchmark EEVEE có identity riêng.

Nếu dùng emission để giữ màu nguồn, phải tránh vô tình làm nhân vật phát ánh sáng lên bối cảnh: quản lý camera/non-camera contribution bằng Light Path hoặc ray visibility. Light Path phân loại ray; **Is Shadow Ray không phải phép hỏi một điểm có đang nằm trong bóng hay không**. [S7]

Giữ Standard/None hiện tại cho phép so sánh trước/sau mà không thay thêm biến. Palette trong node phải được nhập đúng linear/sRGB; khóa exposure/gamma/view transform trong manifest. Không đổi AgX hoặc tăng saturation để che lỗi geometry.

### 3.2 Nét viền và chi tiết

- Outline ngoài là một hệ riêng với nét nội bộ. Ban đầu dùng dark hue của từng nhóm vật liệu, không mặc định toàn bộ pure black.
- Chi tiết lông mày, mí mắt, nếp áo, cơ bắp dùng Bézier/mesh strokes trong local surface coordinates, parent/skin với cùng rig; taper theo chiều dài. Blender curves hỗ trợ bevel, taper và radius; điều khiển độ dày phải xét khoảng cách camera. [S8]
- Silhouette có thể dùng Line Art4.3; chỉ bật contour/silhouette và edge marks thực sự cần. Collection filtering không tự loại chi phí occlusion cả scene. Không tạo một modifier riêng cho từng ngón tay. Camera changes yêu cầu tính lại/bake mới. [S9]
- Hull đảo normal là phương án dự phòng, không phải bằng chứng chất lượng. Shell phồng sau deformation, near backfaces transparent, far faces dark và bị model thật che phần trong. Tắt bóng/đóng góp GI của hull. Phải test khe ngón tay, collar, nách và chân giao nhau; nếu xuất hiện nét nội bộ giả thì không tiếp tục vá bằng depth tùy tiện.
- Solidify làm độ dày theo local coordinates; non-uniform scale gây độ dày không đều, nên apply scale ở rest asset trước khi author shell. [S10]

### 3.3 Painterly detail và hiệu ứng 2D

Mỗi detail phải thuộc loại rõ: gắn bề mặt, gắn world hoặc gắn camera. Vết áo/da dùng UV hoặc rest coordinates; speed line dùng layer camera theo shot; bụi/đá tương tác dùng world particles/geometry. Không sinh lại random khác ở mỗi frame. Tài liệu Texture Coordinate mô tả Generated coordinates lấy từ undeformed mesh để giữ texture bám mặt khi animation. [S11]

Painterly không đồng nghĩa cộng noise toàn ảnh. Chỉ thêm brush/hatching nếu hình nguồn chứng minh; đánh giá cả không gian và thời gian. Nghiên cứu Real-Time Hatching là ví dụ phương pháp đưa phong cách nét vẽ lên model3D, không chứng minh video tham chiếu dùng phương pháp đó. [S12]

## 4. Nhân vật, anatomy, rig và animation

### Geometry và identity

Xây một rest asset có volume theo từng character family/giai đoạn tuổi; dùng profile parameters có căn cứ về tỷ lệ. Đầu phải có hộp sọ, hàm, mũi, tai và khoảng đặt mắt; tay có lòng/bàn tay, khớp ngón và ngón cái đối diện; áo có lỗ cổ/tay và thickness đủ tránh lộ khe. Cơ thể ghép nhiều capsule chỉ được coi là blockout để kiểm projection, không là model final.

Giữ design data của V1: bảng màu, tỷ lệ quan sát, hair curl/silhouette, dấu nhận diện, bố cục, nhãn. Thay representation khi dữ liệu đó đang nằm trong path screen-space. Một rig chung không yêu cầu cùng mesh cho mọi độ tuổi; dùng mesh variants có cùng tên controller để tái sử dụng action khi phù hợp.

### Armature và deformation

Rig tối thiểu gồm root/COG, pelvis, spine, chest, neck/head, clavicle, upper arm, forearm, wrist, hand; thigh/shin/ankle/ball/toe. Thêm twist bones nếu quan sát thấy xoay cẳng tay gây mất thể tích. Hand rig gồm palm, bốn ngón có phalanges, thumb với opposition; closeup phải dùng chính hand asset này thay vì một contour riêng.

Mesh cần edge loops quanh vai, khuỷu, gối và miệng. Dùng vertex weights xác định rõ và kiểm tổng weight; Armature Preserve Volume có thể giảm collapse khi xoay nhưng không tự sửa topology/anatomy. Corrective shape keys xử lý những vùng gập thật sự sai. Shape keys đặc biệt phù hợp biểu cảm và corrective rig; ổn định topology trước khi tạo chúng. [S13][S14]

Pose phải tách khỏi camera. Chuyển landmark2D V1 thành mục tiêu projection để fit camera và rig; giữ bone length/ground constraints. Khi fit một frame có nhiều lời giải depth, chọn nghiệm nhất quán với frame trước/sau, occlusion và contact. Không animate từng contour vertex để mô phỏng xương.

### Contact và bàn tay

Tạo contact schedule theo source frame: start/hold/release, prop/body surface, contact point và normal. Foot/hand IK target được khóa trong world/prop space trong thời gian giữ; pole targets tránh đảo khuỷu/gối. IK bone chain có chain length và pole target; constraint order đặc biệt, không đặt một constraint sau IK rồi mặc định nó chạy sau. [S15]

Sử dụng Child Of/inverse khi đổi space/parent, bảo toàn world transform tại switch. Shrinkwrap có thể trợ giúp đặt origin lên mesh, nhưng bản thân không giải quyết va chạm cả bàn tay/ngón; không dùng nó như solver contact đầy đủ. [S16][S17]

Giữ cổ tay trong cuff, đủ overlap lúc gập; nếp áo được điều khiển bởi pose parameters hoặc corrective shape, không tọa độ frame tự do. Một sửa cuff phải tác động cùng family shot, không mỗi shot một bản vá.

## 5. Camera, môi trường, cache và pipeline shot

Camera matched shot-by-shot: projection type, focal/sensor hoặc orthographic scale, pose và keyframe. Ảnh có cảm giác chiều sâu không buộc camera perspective; orthographic vẫn nhìn thấy volume. Chỉ chọn perspective khi foreshortening, vanishing lines/parallax hoặc độ lớn theo depth đòi hỏi. Không dùng move camera để bù limb length sai.

Môi trường chia thành floor/contact surface, kiến trúc gần tương tác, trung cảnh tạo parallax và lớp xa. Chỉ dựng mặt khuất khi phục vụ góc nhìn, shadow, reflection hoặc interaction. Prop cần đổi góc phải có geometry; texture tham chiếu/plane chụp nguồn bị cấm. Asset ngoài phải có licence dùng và redistribution phù hợp; nếu topology/silhouette sai, không coi asset ready chỉ vì import được.

Cache key cần chứa tối thiểu Blender binary hash, renderer/config, source tree/asset hashes, geometry/material/light/camera, frame/time/state/bake và color management. Đổi character không bắt buộc rerender nền hoàn toàn độc lập, nhưng bắt buộc rerender shadow/contact của nó. Đổi camera làm invalid cache2D, dù file EXR có provenance thật. Giữ archive cũ bất biến.

Giữ 892 editorial segments và số frame từ index; phân nhóm theo system dependency, không coi 892 index entries là cảnh đã hoàn thành. Mỗi shot phải chỉ rõ parent asset versions, source frame range zero-based, camera, action, FX, audio cues, QA evidence và final status. Cut-boundary frame được kiểm hai phía. Một frame dùng trong hai đoạn phải có ownership rõ để tránh duplicate/skip khi assemble.

## 6. Kiểm chứng và điểm dừng thay phương pháp

### Proof phải là nội dung Gravity

Ưu tiên F8058–8265 vì có nghiên cứu sẵn: body/room, closeup/head/hand theo shotmap thực tế. Cần thêm một đoạn Gravity có thay đổi góc liên tục đủ để thử chính model đó. **Không tự xoay camera ngoài nội dung làm turntable rồi gọi là scene đã PASS.** Nếu chưa có đoạn/góc chuẩn, ghi gate missing; chưa nhân rộng character library.

Render GitHub khoảng 10 frame rủi ro trước: extreme pose, contact entry/exit, occlusion, hand closeup, đổi camera/shot boundary. Sau structural pass, render clip liên tục tại30fps từ scene thật. Render tối thiểu một continuous interval chứng minh interpolation, không chỉ các keyframe đẹp.

### Gates

| Gate | Evidence phải có | FAIL điển hình |
| --- | --- | --- |
| Source identity | MP4 hash đúng manifest hoặc baseline replacement đã xác minh; frame/time mapping | Hash thiếu/sai chưa giải thích, frame count/timing lệch |
| Identity/geometry | Cùng rest mesh/rig qua góc nguồn, full frame + crop cùng thời điểm | Giải phẫu, silhouette, mặt/ngón tay hoặc trang phục khác rõ |
| Camera/space | Perspective/parallax/occlusion matched; ground và props tương tác | Sửa pose bằng camera, vật trượt layer, scale sai theo depth |
| Shading/line | Palette, miền sáng, nét ngoài/nội bộ và cast/contact matched | Normal-only được gọi là shadow đầy đủ, shader game, lines popping |
| Motion/contact | Clip liên tục30fps, pose landmarks/holds/release, volume ổn định | Trượt chân/tay, joint flip, scale drift, camera jitter |
| Production | Source commit, .blend/assets, runtime identity, hashes, artifact download verified | Chỉ workflow SUCCESS, source snapshot trộn version |
| Full video | 34.015 frame hình,1920×1080/30; cut/continuity/audio/frame coverage đầy đủ | Missing/duplicate frames, audio/FX thiếu, placeholder/frozen shot |

Đo projected landmarks và silhouette distance để tìm lỗi chung, nhưng không dùng SSIM hoặc một ngưỡng tự đặt để thay tiêu chuẩn user. Mọi ngưỡng pixel nội bộ là **ngưỡng phát hiện lỗi**, không là giấy chứng nhận giống tuyệt đối. So full frame để không tối ưu crop đẹp mà phá bố cục.

Sau hai vòng sửa không giảm rõ lỗi cùng nhóm, tạm dừng nhánh sửa đó và đổi nguyên nhân/phương pháp. Ví dụ: camera đúng nhưng bàn tay vẫn không nhất quán qua góc → sửa mesh/rig hoặc chọn reference-constrained asset, không chỉnh thêm20 contour. Các task độc lập có thể tiếp tục, scene phụ thuộc gate chưa đạt không được render hàng loạt.

Ba vòng QA là graphics/details, motion/contact/camera, full continuity/audio. Không có kết quả render trong nghiên cứu này; chưa được đánh dấu bất kỳ gate nào PASS chỉ từ tài liệu.

## 7. Version và chi phí render

Giữ4.3.2/Cycles CPU cho proof đầu để thay representation độc lập khỏi thay backend. Bắt đầu16samples như baseline chỉ để đo; tăng sample/AA/shadow quality khi clip cho thấy thiếu. Không hạ1080p hoặc bỏ motion để làm metric đẹp. Đo build time, render time/frame, peak RSS và archive/upload; extrapolate từ nhiều loại shot, không từ một frame phẳng.

Nếu mở thử EEVEE: đây là renderer migration có manifest riêng. EEVEE sử dụng graphics backend; CPU runner thường cần Mesa llvmpipe software OpenGL, không nên gọi là EEVEE CPU backend chính thức. Mesa xác nhận llvmpipe là software rasterizer đa luồng. Chỉ benchmark trên GitHub thực tế với scene thật rồi mới kết luận lợi ích. [S18][S19]

Grease Pencil4.3 đã đổi data/API; `GPENCIL`→`GREASEPENCIL`, stroke data qua drawings/attributes, modifiers dùng object.modifiers; file GP4.3+ không forward-compatible với4.2. Pin tooling trước khi viết generated rig/line scripts; không dùng snippet2.9/3.x như thể nguyên vẹn trên4.3.2. [S20]

## Nguồn kỹ thuật chính

Các link là tài liệu chính thức hoặc tác giả nghiên cứu; chúng chứng minh khả năng/giới hạn kỹ thuật, không chứng minh pipeline gốc của Gravity/Weights. Một số bản Manual được công cụ search trả về locale khác nhưng nội dung kỹ thuật là cùng tài liệu phiên bản chỉ định. Không quote dài.

- **S1** Blender Shader to RGB4.3: https://docs.blender.org/manual/vi/4.3/render/shader_nodes/converter/shader_to_rgb.html.
- **S2** Blender Toon BSDF4.3: https://docs.blender.org/manual/fi/4.3/render/shader_nodes/shader/toon.html.
- **S3** Blender Geometry Node4.3: https://docs.blender.org/manual/id/4.3/render/shader_nodes/input/geometry.html.
- **S4** Blender Vector Math4.3: https://docs.blender.org/manual/nl/4.3/render/shader_nodes/converter/vector_math.html.
- **S5** Blender Shadow Catcher/ray visibility4.3: https://docs.blender.org/manual/vi/4.3/render/cycles/object_settings/object_data.html; passes https://docs.blender.org/manual/en/4.3/render/layers/passes.html.
- **S6** Blender AO4.3: https://docs.blender.org/manual/fi/4.3/render/shader_nodes/input/ao.html.
- **S7** Blender Light Path4.3: https://docs.blender.org/manual/en/4.3/render/shader_nodes/input/light_path.html.
- **S8** Blender curves geometry4.3: https://docs.blender.org/manual/en/4.3/modeling/curves/properties/geometry.html.
- **S9** Blender Line Art4.3: https://docs.blender.org/manual/en/4.3/grease_pencil/modifiers/generate/line_art.html.
- **S10** Blender Solidify4.3: https://docs.blender.org/manual/en/4.3/modeling/modifiers/generate/solidify.html.
- **S11** Blender Texture Coordinate4.2: https://docs.blender.org/manual/vi/4.2/render/shader_nodes/input/texture_coordinate.html.
- **S12** Praun, Hoppe, Webb, Finkelstein, Real-Time Hatching,SIGGRAPH2001: https://gfx.cs.princeton.edu/proj/hatching/.
- **S13** Blender Armature/Preserve Volume4.2: https://docs.blender.org/manual/fi/4.2/modeling/modifiers/deform/armature.html.
- **S14** Blender Shape Keys4.2: https://docs.blender.org/manual/vi/4.2/animation/shape_keys/introduction.html.
- **S15** Blender IK4.2: https://docs.blender.org/manual/en/4.2/animation/constraints/tracking/ik_solver.html.
- **S16** Blender Child Of4.2: https://docs.blender.org/manual/id/4.2/animation/constraints/relationship/child_of.html.
- **S17** Blender Shrinkwrap Constraint4.2: https://docs.blender.org/manual/en/4.2/animation/constraints/relationship/shrinkwrap.html.
- **S18** Blender EEVEE limitations4.3: https://docs.blender.org/manual/en/4.3/render/eevee/limitations/limitations.html.
- **S19** Mesa llvmpipe: https://docs.mesa3d.org/drivers/llvmpipe.html.
- **S20** Blender developer GP4.3 migration: https://developer.blender.org/docs/release_notes/4.3/grease_pencil_migration/; compatibility: https://developer.blender.org/docs/release_notes/4.3/grease_pencil/.

Đây là báo cáo kỹ thuật trung gian để tích hợp vào tài liệu hiện có của dự án, không phải deliverable final của video.
