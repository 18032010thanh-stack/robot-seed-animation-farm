# Gravity V1 — đặc tả nâng cấp nền tảng và kế hoạch thực thi

Ngày 2026-12-13 (Asia/Bangkok). Mục tiêu không đổi: toàn bộ 34.015 frame, 1920×1080, 30 FPS; hình 1133,833333 s, audio tail tới 1133,900045 s. Đây là đặc tả triển khai, không phải chứng nhận cảnh final.

## 1. Cơ sở và quyết định

Source V1 được bảo toàn tại commit `66919c6b417b478e23499519acc365c55aa505f3`. MP4 đầy đủ đã được khôi phục từ file người dùng, 399.638.028 byte, SHA-256 `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`, khớp source.json. Không thay baseline. Handoff 11/11 checksum hợp lệ. Chỉ mục 892 phân đoạn bao phủ toàn bộ frame không gap/overlap; con số này không phải cảnh đã dựng.

Đọc ba hồ sơ có phạm vi riêng: [bằng chứng hình ảnh](STYLE_EVIDENCE.md), [kiểm toán source](V1_FOUNDATION_AUDIT.md), [nghiên cứu kỹ thuật và nguồn chính thức](TECHNICAL_METHOD_RESEARCH.md). Chúng tách quan sát, giả thuyết công nghệ tác giả và lựa chọn tái tạo. Chưa biết phần mềm/pipeline gốc. Weights chỉ phục vụ nghiên cứu; không dựng lại Weights.

Quyết định kỹ thuật: geometry/armature có thể tích cho actor và vật thể đổi góc; môi trường 3D cho camera có parallax; curve/mesh/Grease Pencil cho đường nét, biểu cảm và graphic event thích hợp. Giữ native contour V1 cho diagram và thiết kế theo góc có chủ đích. Không ép mọi hình phải 3D; impact/speed lines có thể thuần 2D. Không chuyển sang style nhựa/game hoặc mặc định anime.

Giữ Blender4.3.2/Cycles CPU/Standard trước để kiểm representation độc lập với renderer. Shader to RGB là EEVEE-only; proof Cycles dùng normal-based palette có giới hạn shadow rõ. EEVEE là nhánh benchmark sau, không tự nhận tăng tốc hay hạ chất lượng.

## 2. Hợp đồng tài sản nhân vật

### Thiết kế và đơn vị

Protagonist là đầu tròn lớn, một lọn tóc xoắn, mắt/mày/mồm graphic; không thêm mũi/tai/hàm kiểu người thật khi nguồn không có. Cơ thể, khớp và bàn tay phải có cấu trúc giải phẫu phù hợp phong cách nguồn. Các nhân vật người có mũi/tai/hàm được xây theo family riêng; không nhân bản protagonist để thay mọi người.

Lưu thiết kế bằng đơn vị model và camera projection targets. Với proof rise: đầu radius khoảng57 đơn vị trong bố cục960×540; head centre source8058 khoảng(526.5,181.5); hip(449,313), knees(399,288)/(531,294), feet(409,349)/(482,349). Đây là landmark ảnh V1 đã đo, không phải joint3D chân thật. Dùng world X ngang, Y chiều sâu, Z lên, quy ước actor hướng -Y; hình source dùng riêng để fitting. Biên/độ dài và depth được suy giải nhất quán từ các góc liên tiếp.

### Mesh, áo và topology

Đầu là khối kín có shading normals ổn định; mặt là geometry/curve bám bề mặt cùng head bone. Thân có tiết diện chest/waist/pelvis; tay/chân có tiết diện đổi theo chiều dài và các vòng ở khớp. Bàn tay có palm, thumb opposition và bốn ngón phân đốt; bàn chân có ankle/ball/toe, không thay bằng giày. Áo, tay áo/cuff, quần và seam có mesh/ownership riêng rõ; đủ overlap trong chuyển động, không chữa khe bằng một miếng màu ở camera. Capsule chỉ là blockout kiểm cấu trúc, không được gọi model final.

Một asset id và rest topology dùng qua wide, closeup và góc khác; không vẽ một bàn tay mới cho mỗi insert. Các trạng thái tuổi, quần áo, damage là variants có controller chung; lưu provenance và phạm vi ảnh hưởng. Không tự thêm chất liệu vẽ tay/noise nếu nguồn không chứng minh.

### Armature và animation

Rig tối thiểu: root, pelvis, spine/chest, neck/head, clavicles, upper/lower arms, wrists, palm và các phalanges, thigh/shin/ankle/ball/toe. Skin weights hợp lệ; Preserve Volume khi có ích; corrective shapes cho khuỷu, nách, cuff, gối. IK/FK hoặc analytic joint solving phải có pole và contact schedule. Không dùng scale chi để giấu camera sai; nếu cần stretch nghệ thuật phải ghi rõ bằng chứng nguồn.

Pose, camera và vật liệu tách rời. F8058–8117 giữ timing/head/load đã nghiên cứu; fitting landmarks không cho phép biến từng contour vertex thành animation primitive. Pose hold/impact có interpolation tương ứng nguồn, không làm mượt mọi chuyển động. `.blend` mới phải giữ mesh/rig/keyframes có thể scrub hoặc handler/driver tái tạo xác định có tài liệu; snapshot đơn frame phải ghi đúng nhãn.

Contact record: frame bắt đầu/giữ/nhả; body/prop id; anchor, normal và local space. Chân giữ world anchor khi chịu tải; tay nắm cốc giữ cup-local anchor; cổ tay không trượt khỏi cuff; xuất residual/flags hỗ trợ QA. Corrective theo pose/góc phải dùng tham số có nghĩa và dùng chung, không thêm nhánh frame tự do sau mỗi lỗi.

## 3. Shader, nét và ánh sáng

NPR proof: Geometry.Normal world-space → dot với hướng key world-space → palette nhiều bậc/chuyển biên hẹp → emission kiểm soát. Các vật liệu dùng palette da/áo/quần/xanh tím phòng từ V1. Rim có hướng và độ rộng theo nguồn. Form shading không phải cast shadow: bóng chân/prop cần geometry/light/receiver thật hoặc shadow pass cùng camera và frame. Không gọi Is Shadow Ray là phép tìm bóng; không coi AO là bóng directional.

Outline dùng màu ink tím đen và độ dày theo shot. Proof hull phải bỏ front contribution, không phát bóng/GI, không lộ đường nội bộ giả. Nếu lỗi qua hai vòng chuyển sang Line Art4.3/GP có bake và camera identity. Nét mày/mắt/miệng/nếp áo dùng curve/surface geometry; phải bám model qua pose và không tự phóng to theo zoom sai.

Palette nhập đúng sRGB→linear, giữ Standard/None, exposure0/gamma1. Painterly wear dùng UV/rest/object coordinates ổn định, cùng seed; không thêm texture từ video nguồn. Bụi/spark có lifecycle start/peak/retire và seed xác định; clip liên tục kiểm nhấp nháy/pop.

## 4. Bối cảnh, camera và asset

Căn phòng: floor/contact basin, hai mặt tường/panel, vault có độ sâu, cửa sổ/vent/slats/pipes, floor rings/cracks. Tách thành architecture gần tương tác, midground và background. Chỉ dựng phần mặt khuất cần cho góc thật, shadow hoặc reflection. Reuse màu/tỷ lệ/layout và authored wear V1; không dùng cacheEXR cũ cho camera mới. Native image cache chỉ được dùng trong projection/source/runtime đã bound, giữ nguyên guard.

Camera được solve từ room landmarks trước, sau đó fit actor. Góc phối cảnh cần vanishing/parallax/foreshortening; ORTHO vẫn hợp lệ cho shot đồ họa nếu nguồn hỗ trợ. Perspective mới không được gọi là chính xác chỉ vì có chiều sâu. Một thay đổi camera invalidates projection cache. Rim/lighting rig và environment variant khóa theo shot family.

Asset phức tạp dùng model có licence sử dụng và public redistribution phù hợp; phải match hình nguồn, import/test topology/material/scale/origin và ghi register trước ASSET_READY. Không tải asset hàng loạt hoặc đưa tài nguyên không có quyền lên repo. Proof đầu tận dụng geometry/design đã author V1, không cần dependency bên ngoài. Reference/video/audio riêng tư không commit public.

## 5. FX 2D/3D, dựng và âm thanh

Chalk x50/bones/arrows là infographic, không bắt buộc trùng vị trí joint giải phẫu. Anchor theo world/model/camera được khai báo; giữ exact event timing và source frame zero-based. Impact silhouette/flash là mode đồ họa riêng; depth/trail/debris có space và lifecycle rõ. Hậu kỳ không dùng ảnh nguồn làm render/texture/background.

Âm thanh nguồn có hồ sơ packet/PCM/timestamp; giữ nguồn riêng tư và không công khai lại. Final cần nội dung audio được phép, tail đầy đủ, đồng bộ cut/action/SFX. Technical decode/hash không thay nghe; nếu model không nghe được phải ghi gate listening chưa thực hiện.

## 6. Cảnh proof bắt buộc và không gian ảnh hưởng

| Cảnh | Frames | Hệ thống cần chứng minh | Điều kiện |
|---|---:|---|---|
| Rise wide A |8058–8117|identity, anatomy, pose/load, hands-on-knees, foot contact, palette, lines|cùng frame nguồn; 60frame liên tục30fps trước batch lớn|
| Rise insert|8118–8143|cùng actor qua camera thấp/cận, chân/toes/cuff, chalk|driver mới hoặc build_closeup đã sửa; không đi nhầm legacy|
| Rise return|8144–8265|đứng dậy/biến dạng và continuity|nối đúng cut, không giảm nội dung|
| Cup|7954–7994|mặt side→front, hai bàn tay, cốc và contact|cùng head/hand asset, không turntable ngoài phim|
| Chamber pullback|6807–6892|camera/parallax và không gian phòng|xem đoạn thực, fit camera, không tự orbit tùy tiện|

Proof đầu chạy 10 frame rủi ro đã chọn từ những cảnh trên, không full19phút. Lỗi foundation được sửa trước mở rộng; mọi frame output giữ nhãn CANDIDATE/NOT_FINAL cho tới review. Nếu phương pháp cần thay, giữ source và receipts cũ.

## 7. Triển khai và hợp đồng module

Thêm `volumetric/` cạnh source cũ, không ghi đè canvas/character/room gốc. `materials.py`: palette/NPR/outline; `character.py`: mesh/armature/pose; `face.py`: facial surface/expressions; root driver: camera/environment/shot routing/export/receipts. Driver giữ cùng global frame, native image-input guard, pinned Cycles settings. Root chịu trách nhiệm integration, hash closure và render manifest.

Không sao chép controller: reuse `control/` freeze/plan/run/assemble. Mọi module mới, source dữ liệu kế thừa, shader/config phải nằm trong dependency hash. Không mix artifact từ hai source identities. Bắt đầu một runner, chỉ mở parallel sau đo thực; timeouts theo p75/batch. Failed job transient mới retry riêng; lỗi deterministic sửa source trước.

## 8. Kế hoạch toàn phim theo dependency

1. Khôi phục/verify input và preserve source/history: đã có đúng hash; decode toàn video/audio đang kiểm.
2. Chốt research/spec và baseline interface; kiểm chỉ mục đầy đủ; ghi manifest production gồm từng phân đoạn, resource dependencies và trạng thái thực.
3. Implement actor/NPR/camera/chamber proof ở source Gravity. Render risk keys GitHub, review đồ họa. Sửa nhóm lỗi chung. Không mở full batch khi chưa pass.
4. Render continuous rise/cup/orbit như cần để kiểm đúng các năng lực. Sửa contact, occlusion, curve attachment; hai vòng không tiến bộ phải đổi giả thuyết.
5. Khi foundation đạt, ưu tiên family chamber/child/medical trước; rồi adult/city/hero/crowd/ruins/broadcast theo resource graph của23content blocks. Mỗi shot có asset version, action, camera, FX, range, QA; reuse chỉ sau gate.
6. Wave rendering dùng phạm vi shot/bake đúng, tái render affected ranges; không split stateful simulation khi chưa bake. Mọi output đo thời gian, bytes, renderer, source identity và run id.
7. Assemble đủ34.015frame, mux âm thanh có quyền, kiểm cut/continuity/audio tail và full decode; gửi VIDEO_FINAL chỉ khi ba vòng chất lượng có bằng chứng đủ.

## 9. Ba vòng kiểm định và tiêu chuẩn mở rộng

G1 graphics: ảnh toàn frame/crop đối chiếu cùng F; actor identity, silhouette, giải phẫu, áo, tay/chân, scene perspective, lighting/material, outline, chi tiết. Sai lớn ở các nhóm này là FAIL dù SSIM đẹp.

G2 motion: clip liên tục đúng30fps; pose/holds/contact/grip, bone length/volume, expression, tự che khuất, camera, FX onset/retirement. Không suy ra motion PASS từ key stills. Cùng actor phải tồn tại qua các góc thực.

G3 full: mọi shot G1/G2 đạt, toàn34.015frame không gaps/duplicates, cut/continuity và âm thanh đầy đủ, playback, metadata, hash/source closure. Workflow SUCCESS chỉ là pass kỹ thuật. Hiện chưa có G3 hoặc scene final.

Sau hai vòng sửa cùng root cause mà không có tiến bộ đo/nhìn thấy, ghi quyết định thay representation/fitting/asset hoặc shading; không nối tiếp patch vô hạn. Không dừng các phần độc lập vì một chi tiết chưa xong, nhưng không nhân rộng foundation lỗi.

## 10. Bằng chứng và tính trung thực

Public Git lưu code, tài liệu, manifest, research findings, source identities và QA; binary render/.blend qua Actions artifact có digest/expiry, không commit media vào git. Original source media và side-by-side có reference giữ riêng tư. Mỗi deliverable mới phải có artifact thật đã tải và kiểm; báo rõ renderer/run/commit, scope, các fail còn lại. Không tuyên bố giống tuyệt đối, final hoặc nghe audio khi không có bằng chứng.
