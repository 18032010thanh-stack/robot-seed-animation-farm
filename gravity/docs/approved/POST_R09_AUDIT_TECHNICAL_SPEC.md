# GRAVITY V1 — KIỂM TOÁN SAU R09 VÀ PHỤ LỤC ĐẶC TẢ NÂNG CẤP ĐỀ XUẤT

Trạng thái: nghiên cứu để người dùng đánh giá. Không phải prompt bàn giao, không thay thế đặc tả A+B+C+D đã duyệt, không thay đổi source hoặc khởi chạy render.
Canonical HEAD: 57649abc8ce4c46cadb0dc9007fc11c17db03812.
Repository: https://github.com/18032010thanh-stack/robot-seed-animation-farm/tree/57649abc8ce4c46cadb0dc9007fc11c17db03812/gravity

## 1. Phạm vi, bằng chứng và giới hạn
Tái sử dụng hồ sơ R01–R09 gồm 149 ảnh native và hai clip R05 đã kiểm toán. Bổ sung 13 delivery MP4 proof (143 frame, 82 frame nguồn khác nhau); kiểm tra SHA256 từng proof, lock_id với kế hoạch, số frame giải mã, nguồn MP4 đúng SHA256 b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b. Frame zero-based; t=F/30. Bộ ảnh ghép này sử dụng frame giải mã MP4 1920x1080, giảm kích thước mỗi bên còn 1280x720 để dễ xem; KHÔNG phải PNG render nguyên bản mới. Các proof lấy mẫu thưa không được tính là video liên tục. R10M gồm toàn bộ 60 frame F8058–8117. Đã đối chiếu chuỗi R10M bằng contact sheet và các key đại diện của tất cả nhánh; không tuyên bố đã kiểm tra mọi pixel, nghe âm thanh hay xem chuyển động full R10E/Office R15.
Danh mục frame, checksum và đường dẫn: MANIFEST.json, PAIRS.csv. 143 ảnh ghép trong pairs/, các bảng so sánh trong boards/, 13 proof nguyên byte trong proofs/.
Checkpoint còn 889/892 phân đoạn chưa có route triển khai, 0 cảnh/frame final. GitHub SUCCESS không thay thế G1 đồ họa, G2 motion/contact/camera và G3 full film.

## 2. Đánh giá revision
- R10 (11 frame): garment kinematic tiến bộ so với cloth R09, nhưng CUP có lỗi root/hướng mặt và tay, RISE vẫn thiên về model 3D thô.
- R10B (9): CUP F7990 trở về góc mặt đúng hơn; bát quá lộ, ngón tay cứng. RISE lấy lại thẩm mỹ vector R11 trên support 3D. Đây là bước tiến thị giác lớn hơn các lần sửa sau.
- R10C (3): sửa trùng nét mặt và nối cổ–vai. Giữ các thành quả, không quay lại model 3D thuần.
- R10M (60): có full2s RISE liên tục của R10C, workflow failure không phủ nhận 60 ảnh được delivery xác nhận. Chuỗi biểu cảm, xương, x50 xuất hiện; sai lệch đầu/thân, bóng sàn, gấu áo, FX vẫn rõ. Không đại diện cho R10E.
- R10D (6): đầu, hem, bóng tiếp xúc được sửa một phần. Hình học và sắc độ phòng vẫn sai.
- R10E (9): finite return plane/gấu áo, bề mặt sàn bớt hạt; không đồng nghĩa toàn diện. Viền vàng F8066/8070 quá sáng và dài, vùng nối vai chưa đúng, vật liệu phòng còn đều. QA chính thức HOLD full60; kiểm lại F8098/99,8107/08.
- CUP frozen F7975 (1): giải pháp rigid palm/fixed link đã vượt kiểm tra giao cắt ở frame này, nhưng ảnh vẫn sai thẩm mỹ: đầu có bậc bóng lớn, cổ vai rời khối, ngón dài/tách, bát và ánh vàng chưa hòa vào cơ thể. Không đạt G1; F7962/7969 và full41 chưa được chứng minh.
- OFFICE base (3): dựng không gian 3D cơ bản đúng hướng, thiếu nhân vật và nhiều đạo cụ/ánh sáng.
- OFFICE R11 (5): có actor, city, bố cục và light nhưng cột che nhân vật, ánh sáng phẳng.
- OFFICE R12 (5): chỉnh staging/visibility, geometry; vẫn sai tỷ lệ gần, hiệu ứng yếu. Workflow failure nhưng delivery 5/5.
- OFFICE R13 (8): bố cục/thời điểm actor và shot chuyển tiếp tốt hơn; mảng sáng quá cứng, nội thất giản lược.
- OFFICE R14 (11): cải thiện phòng, cột, camera, đèn, actor/FX. So F330 và F350, source vẫn giàu chi tiết và điều tiết sáng tối hơn.
- OFFICE R15 (12): cải thiện onset ánh sáng và contact, các lớp floor/event; F315 đường speed-line phân bố đều cứng khác impact nét cọ nguồn, F316/321/335/354 kính và vùng sáng khác, F326 thấy dải slab phía trên khung khác nguồn, F332 ghế/bàn/vách/cây và mảng màu thiếu chi tiết. F350 actor/đồ vật còn sai tư thế/nhận diện. Chưa có full46.

## 3. Nguyên nhân kỹ thuật được xác định từ code
A+B — RISE: volumetric/illustration.py build_frame giới hạn 8058–8117. _AuthoredCanvas dựng mesh artwork cho từng frame, _lift_object chiếu lên nonplanar support và inverse skin. bake_illustration tạo trạng thái mesh riêng mỗi frame, visibility_keys bật đúng frame và tắt các frame khác; construction rig 58 xương vẫn cung cấp shadow/contact. Có depth và phản ứng xương thật nhưng không phải nhân vật hình họa tái sử dụng cho góc nhìn bất kỳ. Không vứt bỏ pipeline đang tạo hình đẹp; khóa clip riêng, tách phần có thể dùng lại khỏi phần phụ thuộc shot.
CUP — research/cup_construction_r10d/CAUSAL_REPORT.md: các điều khiển độ sâu/điểm tiếp xúc rời rạc phá rigid MCP và làm sai hình dạng khi nối palm/thumb, tăng giao cắt. 82 neutral fresh constructions không self crossing, nhưng animated grasp không đạt; F7975 frozen entry chỉ cho phép một frame. 23 controls/hand, fixed link 0.62/0.49 m; native gap 3.72–4.81 mm của một số pad không chứng minh dáng vẽ đúng. Đổi mục tiêu từ giải hình học từng điểm sang pose/grasp hoàn chỉnh rồi mới clean-up nét vẽ.
Trang phục — volumetric/garment_kinematic.py là tiến bộ đáng giữ: topology, ports, weights cố định, pose-corrective shape keys thay cloth mặc định. Không triển khai lại cloth cho toàn phim. RISE cần giữ art của hem và ownership đường viền.
OFFICE — research/office_r15_joint_surface và office_r15_canary/entry.py: bake tất cả46 authored poses, 31 visible surface states, 15 hidden Basis; tái sử dụng C1/RMF swept arm, clear base geometry. Các test tại half frame qua cut F315.5 và ink-hull intersection còn giới hạn. Gold piping cũ có 79/98 mẫu bên trong arm, median -37.04mm trong nghiên cứu cũ; sửa nét theo ngữ nghĩa, không cố di chuyển từng vertex để hiện vàng. Không coi clearance base là ink/visual PASS.
D — office_r15/event_fields.py: native receiver light/shadow fields, key theo thời gian, tách onset F329 khỏi fracture F331; đúng về nguyên lý event-driven. Nhưng render F330 fan còn giống các dải đèn cứng; F315 impact quá đều, pane/fracture thiếu phân cấp. Cần thiết kế hình ảnh hiệu ứng trước khi viết solver.
Hiệu suất — R10E QA timing: 9 frame, render 38.80–70.36s, median55.18s; mean58.12s. Mean build34.22s; mean build+render92.34s. Floor shader 1913 nodes; F8098 render E/D=1.687, không đủ chứng minh shader là nguyên nhân vì phần cứng/batch không được kiểm soát. Nếu ngoại suy phi thực tế cùng chi phí cho 34.015 frame: 872.5 runner-hours (không phải dự báo wall-time). Cần benchmark theo nhóm cảnh và tách build/cache/render.

## 4. Phương pháp nâng cấp: A+B+C+D, không đổi bản chất đã duyệt
A. Hình họa làm chuẩn: Character Bible theo giai đoạn tuổi và view families, đo tỷ lệ từ source, đường hành động, silhouette, mắt/mồm/eyeline, garment contours, hand clusters. Dữ liệu pose/appearance tách nhau; key pose theo action beat. Không chọn một số pixel hoặc RGB trung bình làm toàn bộ tiêu chuẩn.
B. Rig 3D dùng chung, pose/contact trước clean-up; giữ rig và root đã kiểm chứng. Tạo view-aware reusable art components (head, face glyphs, sleeve, limb silhouette, hands, shirt/pants), hỗ trợ đường nét bằng curve/control points hoặc skinned mesh ổn định. Với hình vẽ thay đổi topology/occlusion, dùng biến thể theo pose hoặc view, key riêng ở những chuyển trạng thái cần thiết. Không nhân bản toàn bộ mesh art mỗi frame làm mặc định. RISE đã dựng là ngoại lệ giữ lại theo shot cho đến khi có proof tốt hơn; không tự thay source. Tái sử dụng support và geometry 3D thực cho góc máy mới. Thử ngay một cảnh source có góc thay đổi, không demo ngoài phạm vi.
C. Môi trường 3D minh họa, kiến trúc shell/props native dùng lại, độ chi tiết theo screen size, vật liệu/texture do Blender hoặc nguồn asset được phép (không source raster). Giữ 3 tầng OFFICE và camera đã xây dựng, bổ sung terminal furniture, screens, back panels, lamp pools, bảng số, cây, city/cloud silhouettes. Không dựng phần không cần cho camera/ánh sáng/bóng/phản chiếu.
D. Nét và ánh sáng: outline nhân vật đậm, nét trong tay/áo mảnh màu nâu-xám, cạnh môi trường mảnh theo material, chi tiết bề mặt bằng texture/paint fields. Owner rõ cho từng đường biên, không outline đôi. Rim, form shadows, receiver spill và glow theo nguồn sáng; không thay tất cả bằng ramp bậc. Hiệu ứng tách semantic event track: onset, peak, decay, reset, occlusion. Xử lý cut độc lập, không nội suy qua cut.

## 5. Đặc tả sửa từng hệ thống và cảnh

### CUP: khóa bố cục và thẩm mỹ bàn tay trước solver
1. Cùng hệ tọa độ bát-local và world: lấy hình chiếu bát, hai palm patch, wrist/elbow, silhouette đầu/neckline từ F7954,7962,7969,7975,7988–7994. Phân biệt marker ước lượng với quan sát; kiểm camera và root trước.
2. Định nghĩa grasp pose: open -> approach -> grip -> settle. Một rigid palm chart mỗi tay; thumb và các nhóm ngón cùng hệ palm, link length bất biến. Grasp anchors là tiếp xúc vùng chứ không ép từng điểm ảnh. Kiểm không xuyên bát/đầu/tay đối diện; nếu contact solver làm hỏng silhouette thì quay lại staging/pose, không thêm penalty vô hạn.
3. Art: nhóm ngón nhìn thấy, nếp gập và nét nội bộ có chọn lọc. Tận dụng nguyên lý A+B Dream House và artwork RISE: nếu mesh đầy đủ vẫn xấu, dùng hand clean-up 2D bám support 3D với occlusion/shadow proxy; chỉ những phần cần. Nét tay nâu xám, không outline đậm mọi ngón.
4. Áo cổ và vai: dùng kinematic/corrective, chỉnh cả đường hành động cẳng tay và vai. Head chart: giữ form bóng và gradient mịn, tránh các dải bậc trên F7975; mắt theo hướng bát và biểu cảm đúng timestamp. Nguồn sáng bát hắt đến bàn tay, cổ, mặt, áo; phối hợp steam/glow, tránh chỉ viền vàng mỏng.
5. Gate: 3 key F7962/69/75 kiểm construction, pose, silhouette, contact; thêm F7990/94 kiểm ánh sáng/biểu cảm. Sau khi sửa P0/P1 chính, render full41; không dùng một F7975 sạch triangle để đánh dấu đạt. Nếu hai vòng không có tiến bộ rõ ở mục tiêu hình ảnh, chọn cách thể hiện hand khác, lưu cả proof.

### RISE: bảo toàn thành quả, sửa gọn
1. Giữ head track R10D, pose/contact, nét RISE R10E, finite return/hem và floor gain đã thấy. Không sửa chung tất cả actor. Đối chiếu glint F8058/8066/8070 với R10D và source: seam vàng ngắn/yếu khi bị che, không giữ dải U sáng liên tục. Vẽ lại owner front/neck/shoulder và mảng bóng chung, không chỉnh per-frame intensity tùy tiện.
2. Kiểm F8098/99 và8107/08: return plane và lip vẫn liên tục khi bị hem che; xem clip, không suy từ endpoint travel đơn lẻ. Floor: khôi phục vị trí/độ nét đường vòng, vết nứt, shadow vùng chân; seam wear theo mảng có chủ đích. Tách shader floor thành map/procedural đơn giản hơn, chỉ khi A/B cùng frame chứng minh không mất hình ảnh.
3. Render bounded risk keys đúng ảnh nguồn; nếu không thoái lui, full60 F8058–8117 của bản đã sửa, so với R10M và source. Kiểm motion biểu cảm đầu, chân, xương, x50 và hạt. Không mở 60 frame R10E nguyên trạng khi glint regression còn rõ.
4. Khóa cảnh đạt làm production route và tái sử dụng tài nguyên; candidate view-aware artwork generalization kiểm riêng trên một cảnh thật khác, không làm RISE chờ hệ thống tổng quát vô hạn.

### OFFICE: hoàn thiện C+D và actor trong không gian đã có
1. Giữ world-space shell, camera/visibility, 3 floor, swept arm và stage2. Xác định source cut F313–315 và F316, slab che F336–340, các family floor; tách pose/camera/event ở ranh giới thay vì nội suy xuyên cut. F326 kiểm cạnh slab/dải tối trên đầu khung.
2. Bố cục: lấy trực tiếp F309/330/332/350/354; chỉnh nhóm furniture/vách bàn/màn hình/ghế/đèn/cây, độ sâu và tỷ lệ; bảng số 40 tối rõ, chữ/khung đúng; đèn trần có vùng sáng mềm, đèn bàn tạo vùng sáng trên worktop, foreground shadow đúng. City layer tạo mật độ và silhouette có biến thể; cloud art không lặp cứng. Giữ asset/modules phổ thông, không dựng từng món mới vô ích.
3. F315 impact: silhouette nhân vật và tâm va chạm đúng, nét nổ chính dạng mảng nhọn bất đối xứng, phụ stroke mảnh khác độ dài/bề dày; không dùng quạt đường thẳng đều. F316/321/332/335/350/354 kính: state nứt bám pane, gãy mảng lớn/nhỏ theo event, opacity/depth, hướng bay theo source; tránh mesh wireframe đồng đều. R15 tách onset ánh sáng và fracture là cơ sở giữ; sửa hình dạng, độ mềm, vùng receiver và palette; ánh sáng phải hắt lên tường/sàn/đồ vật, không chỉ dải màu trên trần.
4. Actor: silhouette tay ôm/giữ, góc đầu, gaze, suit, gold cuff/piping theo source; toàn bộ section binding giữ ổn định. Ở góc xa, nét vẽ/pose quan trọng hơn micron. Không chấp nhận arm/head xuyên hoặc outline nhảy, nhưng chỉ test subframe khi frame/motion blur thực sự nhìn thấy; cắt clip đúng nguồn. 
5. Gate: dùng 12 key R15 hiện có, chỉ render lại key bị ảnh hưởng + lân cận cần thiết; đối chiếu source, R14, R15. Sau đó full46 F309–354. G2 kiểm camera, sự xuất hiện/biến mất, impact insert, event order, receiver lighting và silhouette. Khóa environment family và các route đã đạt.

## 6. Tối ưu và tổ chức sản xuất
- Không tạo một đặc tả thay thế hoặc nghiên cứu lại toàn bộ 19 phút. Phụ lục này bổ sung thực thi của đặc tả V2.0.
- Tách asset/state/shot: Character library, pose tracks, view-aware art, environment module, event/lighting track, render metadata. Dùng chung 23 content blocks /25 resource groups theo manifest thực tế; không tự suy rằng 892 cut là 892 bối cảnh độc lập.
- Render cost: giữ shot/chunk state hợp lệ, tách prepare/build một lần theo dependency thực, reuse cache/native scene, không bake lại cả shot cho mỗi job một ảnh. Với lớp tĩnh có camera cố định có thể cache đúng Blender output và provenance; camera thay đổi phải render đúng góc. Đo median build, render, peak memory, artifact size trên cùng source keys/settings. Thử giảm shader nodes hoặc cache phù hợp, hoặc renderer tương thích NPR, nhưng không thay engine toàn dự án chưa có A/B thị giác.
- Dùng ngân sách thử nghiệm theo giá trị hình ảnh: sửa P0 và P1 trước; P2 gom nhóm; P3 đánh giá khi xem đúng resolution/FPS. Sau hai vòng không cải thiện rõ, thay phương pháp, không retry deterministic. Các nhiệm vụ độc lập triển khai song song khi được duyệt; không nhân rộng route chưa đạt.
- 3 vòng QA: hình họa + bố cục + chi tiết; motion/contact/camera/continuity; full AV decode và xem/nghe thực tế, mọi cut. Không yêu cầu full render 3 lần; sửa đúng vùng bị ảnh hưởng. G3 chỉ khi đủ 34.015 frames + âm thanh được phép. Phải lưu evidence trước/sau, commit, asset/license, checkpoint và nguồn đúng.
- Các package kiểm chứng trước tiên là RISE60, CUP41, OFFICE46 =147 frame liên tục (~4.9s), cộng cảnh camera đổi góc thật nếu cần. Đây là phạm vi validation còn thiếu, không phải rút ngắn mục tiêu 18:53.9. Khi nền tảng theo family đạt, đưa vào video chính và triển khai mở rộng theo manifest.

## 7. Kế hoạch ưu tiên để người dùng duyệt
1. P0: CUP pose/grasp + art; OFFICE event/cut/actor; RISE fix shared art ownership. Các nhánh độc lập có thể chạy song song; giữ freeze baseline và không mở full batch mù quáng.
2. RISE: fix glints/return, 7 key cần thiết, full60 nếu pass. CUP: 5 key rồi full41 nếu pass. OFFICE: key event/silhouette rồi full46 nếu pass.
3. Kiểm chứng view-aware art trên camera source thực sự chuyển góc. Xác định family dùng 2D illustration, hybrid, 3D NPR đúng theo cảnh. Không bắt buộc model 360 độ ở nơi không cần.
4. Kiểm chứng khả năng reuse ở 1–2 cảnh cùng family có thay đổi pose/camera/ánh sáng, dùng output cho timeline chính. Tách shared module khỏi shot-specific code.
5. Mở rộng sản xuất theo tài nguyên dùng chung, khóa route đã đạt, benchmark/dispatch/recovery GitHub. Không bỏ qua các đoạn chưa có route.
6. Render đầy đủ video 34.015 frames 1920x1080 30fps, ghép và kiểm định 3 vòng, bàn giao final khi thực sự đạt.

## 8. Source để kiểm chứng
- CHECKPOINT.json
- docs/approved/APPROVED_FOUNDATION_V2.0.md; docs/EXECUTION_APPROVED_V2.md
- volumetric/illustration.py (build_frame, visibility_keys, bake_illustration)
- volumetric/garment_kinematic.py
- research/cup_construction_r10d/CAUSAL_REPORT.md; research/cup_7975_canary_r10e/README.md, entry.py
- research/office_r15/CANDIDATE_METHOD.md; event_fields.py; research/office_r15_joint_surface/README.md; research/office_r15_canary/entry.py
- qa/r10e_render_cost_diagnostic.json; qa/r10e_rise_independent_actual_review.json; qa/r10m_rise_independent_motion_review.json
Tất cả đường dẫn tương đối theo thư mục gravity của commit đã nêu. Không dùng source AI V2. Kế thừa Dream House chỉ ở nguyên lý hình họa/construction/pose và phân loại asset, không bê nguyên phương án 2D-only vào Gravity.

## 9. Trạng thái
Chưa thực thi nâng cấp, chưa có render mới của giải pháp. Không công nhận G1/G2/G3. Chờ người dùng đánh giá đặc tả; không tạo prompt bàn giao tự động.
