# 100× GRAVITY — KIỂM TOÁN ĐỘC LẬP R01–R09 VÀ ĐẶC TẢ PHƯƠNG PHÁP TIẾP THEO

## 0. Phạm vi và kết luận
Chỉ V1, không dùng V2. Repo https://github.com/18032010thanh-stack/robot-seed-animation-farm; nhánh gravity-full-native-20261213. HEAD kiểm tra d75a2008c647b1094f0f3bed31282b3d6c998abe; R09 render commit 0252d50a2ad89fe32faa5a27cbd10627a3e46907. MP4 nguồn 399638028 bytes, SHA256 b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b, 34015 frames 30fps 1920x1080. F zero-based, t=F/30. 18m53.9s kể cả audio tail. 
Đã tải 149 PNG có receipt riêng và hash đúng (143 ảnh từ các run thành công; 6 ảnh R02 hủy, 5 trong batch chưa hoàn tất). Trong số 143 có 101 frame chuyển động R05 và 42 probe. 101 frame nguồn duy nhất. Hai MP4 R05 đúng hash trong completion manifest, không âm thanh, 41 + 60 frames. 149 cặp full-resolution được tạo, 22 bảng đối chiếu gồm 2 bảng legacy R11. R11 chỉ lấy từ MP4 kiểm chứng cũ, không gọi các frame giải mã của nó là native PNG. 
Kiểm toán trực quan tập trung tất cả mốc probe hợp lệ, những chuỗi lấy mẫu và các vùng rủi ro dày của R05; cặp ảnh và clip đủ thời lượng để tiếp tục rà từng frame. Không đánh giá nghe âm thanh hoặc tuyên bố đã trực tiếp phát video ở tốc độ bình thường. Không thực thi Blender, không sửa repo, không tạo ảnh AI. Không có cảnh final. 
Kết luận: giữ thể tích 3D, rig xác định được, khuôn mặt vẽ bám bề mặt, camera 3D và dữ liệu đã học; nhưng R09 quá lệ thuộc mô phỏng vật lý và fitting từng chi tiết. Tại F8058/F8117 legacy R11 (vector 2.5D cũ) có silhouette, nếp áo, viền vàng, dáng người gần nguồn hơn R09. Không quay lại nền tảng phẳng; lấy legacy làm chuẩn thẩm mỹ phụ, nguồn MP4 là chuẩn duy nhất. Phương pháp đề xuất: stylized 3D + nét vẽ 2D có chủ đích, kiểm chứng bằng hình và chuyển động, không chốt công nghệ tác giả gốc.

## 1. Lịch sử kiểm chứng thực tế
| Revision | Run | Native PNG | Kết luận từ ảnh và hồ sơ |
|---|---|---:|---|
| R01 | 49066849418 | 1 | Khối cơ thể và pose chưa giống, nền sàn mất nét; proof 3D cấu trúc, không phải style pass. |
| R02 hủy | 49067915628 | 6 | Lỗi cập nhật ma trận rig phụ thuộc lịch sử; chỉ dùng chẩn đoán, không dùng xác nhận motion. |
| R02b | 49068192228 | 10 | Rig deterministic; F8058/F8117 thân và đùi dày, cổ áo dạng V, thiếu đường sàn. |
| R03 | 49069546521 | 6 | F8058/8117 khôi phục nét sàn; F7954/7969/7994 lộ phần ngoài phòng, áo/khớp tay cứng, bát và ánh sáng lệch. |
| R04 | 49071672584 | 6 | Mặt và rig tiến bộ; cận cảnh còn như mô hình đồ chơi, sau đầu tối/trống, ngón tay rời, bát lộ. |
| R05 probe | 49072835743 | 1 | F7969 bớt vòng đen ở cổ tay, tường phía sau đầy hơn. |
| R05 motion | 49073866398 | 101 | Hai clip thực tế; F8061–8064, F7990 xuất hiện spike đen; sai grasp, chuyển động, hình khối áo, bóng và timing biểu cảm. |
| R06 | 49074607755 | 4 | Bàn tay liền cẳng tay và cổ–thân tiến bộ; steam có thứ tự che khuất đúng hơn. Ngón vẫn dài, cứng, bát lộ; vùng đùi và áo vẫn sai. |
| R07 | 49076349723 | 4 | F7990/8064 không còn spike lớn, quần liền hơn, sàn không còn dải đen lỗi; gấu áo vẫn nằm sau đùi. |
| R08 | 49077122034 | 3 | F8087 mắt và lông mày xa ít bị nén; giữ sửa chart. Silhouette, tay, gấu áo chưa đạt. |
| R09 | 49078740594 | 7 | Shared garment cache kỹ thuật PASS; áo nhăn và gấu áo/ống tay sai. Head pigment giảm sai màu trong ROI nhưng biên sáng/tối sai. Không approve toàn revision. |

Các run có thể mở theo URL https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/<run_id>.
Ảnh chính: F7954 (265.133s), F7969 (265.633s), F7994 (266.467s), F8058 (268.600s), F8064 (268.800s), F8087 (269.567s), F8117 (270.567s). So sánh từng frame, không dịch timing.

## 2. Vấn đề gốc và bằng chứng
- Nhân vật: F8058 bản gốc có thân cúi theo đường chéo, áo rộng có gấu rủ phủ phần hông/đùi, cánh tay gọn, bàn chân/ống quần rõ. R02b–R09 dựng đùi dạng khối quá dày, ngồi dạng ghế, gấu áo mất. Cổ dài hoặc chóp nối lộ ở cảnh cận F7954. Hình cầu đầu/face khá đúng hình thức nhưng shader làm mất cảm giác nét vẽ. Tại F8058/8117 R11 cũ trông gần bản gốc hơn; bằng chứng từ video R11 đã kiểm hash. Nhiều chi tiết R09 còn giống 3D thô thay vì minh họa.
- Bàn tay: F7958–7966 gốc tay xuất hiện trước má, nhận và đỡ bát; R05 tay đưa quá xa phía sau đường bao đầu. F7969/7974/7994 ngón dài tách thẳng như răng lược, lòng bàn tay quay ra, bát lộ miệng và thành quá nhiều. R06 nối liền mesh không tự sửa grasp. F7992–7993 nguồn có thay đổi gập ngón ngắn; R05 không tái hiện. F8058/8117 nắm tay và hướng cổ tay sai. Không thêm nhiều đốt nếu pose không đúng.
- Trang phục: R05 spike rõ ở F8064/F7990; R07 sửa even-offset Solidify có hiệu quả. R09 thay cage 410 vertex/372 quad, inverse skin, BVH clearance, 36 preroll/shot, bake 101 state vào absolute shape keys. Nguồn code và QA kết luận upper pattern sai, sleeve ports giao tay, soft pins kéo ống tay về vai. Tăng chất lượng bake/hard pin không sửa được hình học đầu vào. R09 có nếp nhăn vụn và mất silhouette; cần ngừng full cloth mặc định.
- Mặt: giữ nét vẽ bám đầu của face.py và chart R08, ưu tiên biểu cảm và đặc trưng nhận diện. F8087 brow xa cải thiện; R09 mới có 3 key rise đo màu, không chứng minh toàn đoạn. F7988 nguồn miệng chưa cười, F7989 bắt đầu; F7991 mắt đã nhắm cong, R05 đóng muộn một frame. Sửa track biểu cảm theo hành động, không thay hình dạng đầu để sửa sai timing.
- Shader: materials.py dùng world normal/palette/gradient/rim và không tự tạo cast/self shadow. Nguồn có mảng tối có hình rõ + gradient mềm + viền vàng sáng/lan sáng ở bát, cổ, vai và cánh tay. R01 bóng quá phẳng ở sàn; R09 đầu đôi lúc gần màu hơn nhưng mảng sáng/tối sai. F7994 nguồn ánh ấm từ bát hắt lên tay/mặt, steam cột mờ có quầng; R05/R09 chủ yếu viền mỏng, bát góc cạnh và dây hơi mảnh. Dùng nguồn sáng neo trong world, điều khiển màu theo scene; compositor glow có mask vật liệu; không cố khớp RGB trung bình bằng shader toàn phim.
- Phòng: environment.py chuyển pigment/geometry authored từ V1 lên mặt tường theo camera design, hiện chỉ góc hatch được dựng có bề dày/return/floor, không phải mô hình hoàn chỉnh của căn phòng. Receipt F7954 R09 báo 2643 mesh, 530038 vertices, 1273 nguồn mesh phòng và 2408 transferred meshes; đây là cấu trúc khá phức tạp nhưng hình bên phải vẫn thiếu vết bong tróc/cửa/hatch chi tiết, màu xanh/tím và chiều sâu nguồn. F7954–7994 nguồn có tấm tường cửa ánh vàng và chi tiết ốc cạnh, bản render chỉ đọc như khung cửa đơn giản và mảng tường phẳng. F8058 sàn gốc có vệt nứt, hõm và độ phản xạ ánh sáng; R09 sàn sạch và bóng dưới người quá tròn. Không cần phủ 3D vào mọi stroke. Kiến trúc chính thật 3D, pigment vector/texture hand-authored tái sử dụng trên UV bề mặt, geometry/instance cho cửa, bu lông, chi tiết có parallax; không project toàn cảnh từ camera cố định nếu camera đổi góc.
- FX: phấn x50, xương, mũi tên và hạt có cùng nhịp chính ở R05, nhưng vị trí neo theo xương/tư thế còn sai. Sửa pose trước rồi làm FX bám xương, độ dày nét/bụi, alpha/occlusion. Không dùng thêm particle physics khi stroke animation đủ.
- Motion: rig xác định được, nhưng pose landmark 2D suy ngược thiếu depth và đúng contact. Nguồn dùng squash/stretch, timing và dáng rất có chủ ý. Cần shot blocking + joint/contact constraints, biểu cảm độc lập và chuyển góc camera đúng, không lấy silhouette 2D làm joint thật.

## 3. Kiểm toán source
HEAD d75a2008c647b1094f0f3bed31282b3d6c998abe:
- gravity/volumetric/character.py: _rise_targets, _cup_targets, _skeleton, _hand_bones, build_actor, set_pose; chính file mô tả landmark là mục tiêu 2D, depth/proportion chỉ là ứng viên. Giữ topology/rig đã xác minh, sửa hệ thống target và character design.
- gravity/volumetric/hand_cage.py: mesh tay/cẳng tay nối port, weight diffusion; hand_skin.py: voxel union, barycentric transfer; phân biệt phương án nghiên cứu và đường code đang gọi, không chạy union lại mỗi frame. Chọn cage đã nối liền và thay shape/grip, tránh nearest-union.
- gravity/volumetric/garment_cage.py: xây pattern neutral, local clearance, inverse LBS; garment_bake.py: cloth collision+pin, self collision, preroll, embed absolute keys; garment_cache.py/prepare_garment.py: provenance và replay chính xác. Giữ cơ chế cache ở dạng tùy chọn, không coi garment bake là điều kiện mọi shot. 
- gravity/volumetric/face.py: vẽ paths, tessellate, surface anchors, group theo expression; giữ đường nét và chart, đơn giản hóa về semantic expression controls.
- gravity/volumetric/materials.py, rise_head_style.py, cup_lighting.py: shader có form shading, rim, palette và field theo cảnh; chưa đủ shadow-boundary và warm spill. 
- gravity/volumetric/environment.py, camera.py, cup_stage.py: room transfer, ray/plane, camera fit; cần solve world geometry/camera path trước pose. 
- gravity/build_volume.py: scope gate, cache hiện bắt buộc nếu dùng garment branch; thay thành profile garment kinematic hoặc cloth hợp lệ, rõ dependency/hash; không bypass visual gate.
- gravity/CHECKPOINT.json và production_manifest.json: 889/892 segments chưa triển khai, 0 approved frames. R05 101-frame diag, không phải video final. 
- QA: gravity/qa/volume_r05m_actor_temporal_review.json; volume_r07_actual_review.json; volume_r08_actual_review.json; volume_r09_actual_review.json; volume_r09_integration_audit.json; gravity/docs/VOLUME_R09_GARMENT_HEAD_GATE.md.

## 4. Phương án R10 đề xuất — 3D có rig + thẩm mỹ minh họa có điều khiển
Không reset V1, không quay lại screen-space 2D. Tạo revision/candidate độc lập từ HEAD, bảo toàn R09. Dùng cùng rig và scene, thay từng nhóm lỗi có nguyên nhân rõ. Mục tiêu là hình ảnh gần nguồn hơn, không tăng chỉ số kỹ thuật vô nghĩa.

### A. Khóa nhận diện và silhouette (P0)
Tạo character bible từ các góc và pose thực trong Gravity (các giai đoạn tuổi khác phải phân nhóm về sau). Đo tương đối: head contour, cổ/độ dài, shoulder span, đường thân, chân, ratio trong khung. Chốt thiết kế đầu–cổ–vai–thân, cánh tay, quần, gấu áo. Xây neutral shape theo kiểu dáng nguồn và skin weights; đánh giá ở F7954/7969/7994/8058/8117. Đo landmark để chẩn đoán, không dùng một điểm 2D để biến thành chiều dài xương cứng. 
- Tách pose target thành root/pelvis, chest, head, elbow/wrist, knee/ankle và sole; giữ bone-length hợp lý, dùng pole, IK hoặc solver hiện có. Giữ contact local với nền/prop; đặt thân theo pose thật trước khi làm chi tiết.
- Dùng cùng mesh và rig trong các góc thực sự có trong clip; cho phép squash/stretch và pose correctives có kiểm soát. Không dùng planar billboard toàn nhân vật; nét mặt/stroke nội bộ được 2D bám bề mặt.
- Tiêu chuẩn: silhouette và tư thế source đọc rõ, không đùi phồng, không hở cổ/khớp, không xuyên sàn, camera thay đổi không làm đổi nhận diện. Đối chiếu native frame, crop và clip thật.

### B. Trang phục kinematic có corrective shape keys (P0)
Tạm loại bỏ default full-shot cloth R09. Tạo áo có neckline tròn hợp nguồn, opening đúng, upper garment cùng vai/tay áo và gấu áo theo kiểu dáng, quad loops tại vai/armhole; kiểm tra evaluated post-subdivision mesh.
1. Fit neutral trên thân, bảo đảm sleeve port không xuyên, tạo vertex groups semantic và weight hợp lý. Không tăng clearance hàng loạt.
2. Armature deformation cho vai/thân, pose-corrective shape keys cho cúi thấp, quỳ, nâng bát, gập tay và vai; dùng driver từ góc khớp hoặc state chuyển động, không vẽ từng frame.
3. Gấu áo tạo lớp nằm đúng trước hông/đùi khi pose quỳ; vài nếp lớn là hình khối/normal + curve/stroke bám bề mặt. Giữ nét vẽ nguồn, không tăng nếp nhăn vật lý. Solidify bounded như R07, kiểm outline trên geometry cuối.
4. Chỉ thêm secondary cloth nếu source thật có chuyển động vải độc lập và kinematic không đủ; bakes theo shot được phép khi pattern đã pass. R09 cache/provenance giữ lại, không dùng cache đã lỗi về thẩm mỹ.
5. Gate: F7954/7969/7994 và F8058/8064/8117; kiểm toàn chuỗi các frame liền kề spike trước đây F7989–7991/F8060–8065, không thể chỉ kiểm ảnh đầu/cuối.

### C. Tay và đạo cụ (P0)
- Giữ topology nối liền arm-hand nếu kiểm chứng được. Giảm tỷ lệ ngón, thiết kế lòng tay/cartoon theo mẫu. Knuckle, nail, silhouette có chủ đích. Khi cầm bát, dựng grasp pose và các điểm tiếp xúc cụ thể trên surface bát: local patch lòng tay, ngón đỡ thành, thumb đối lực. Giải vị trí bát và wrist/elbow cùng nhau, ưu tiên no penetration + đúng occlusion. Không tối ưu khoảng cách nearest-vertex vô danh.
- Pose library: relax, fist, support bowl, curl/release; dùng blend/driver hoặc FK/IK ngón, giữ topology. Thử ở đoạn thật 7954–7994, đặc biệt 7958/7962/7966/7969/7974/7992/7993/7994. F8058/8087/8117 kiểm nắm tay.
- Bát có thành/lòng thật, tỷ lệ và góc rim đúng source; target là tay che bát đúng mức, không mở rộng vô lý. Không render một turntable riêng nếu không có ích cho shot.
- Gate: ngón cong/đan đúng, không ngón cái xuyên, không lộ khối tách rời, không trượt contact trong chuyển động.

### D. Mặt và NPR (P0/P1)
- Giữ R08 chart trên head 3D; semantic eyebrow/eyelid/mouth state và controls gaze, biểu cảm theo timeline. Kiểm F7988–7994 và F8080–8090; không sửa từng stroke frame nếu không có lỗi.
- Một material family theo palette, light direction theo world/shot, threshold + gradient mềm. Ưu tiên shape của vùng sáng/tối, không chỉ RGB. Tách rim dựa hướng sáng/view, inner strokes từ mesh/curve, specular/ambient fill có chủ đích. Dùng Cycles hiện có; benchmark Eevee/Line Art hoặc Freestyle chỉ trên chính một cặp cảnh khi lợi ích rõ. Không giả định Shader to RGB chạy trong Cycles.
- Source ánh vàng mạnh ở bát và vùng tiếp xúc: tạo local light neo vào bát, hắt vào tay/cổ/mặt, emission pass giới hạn, compositor glow/mist. Steam là curve/strip mềm có alpha, theo bát và đúng che khuất. Không overexpose toàn khung.
- Kiểm F7954, 7969, 7974, 7994, 8058, 8087, 8117; độ dày nét và stroke nội bộ, rim, tonal separation, shadow boundary, không game-like, không bị mặt phẳng.

### E. Môi trường, camera, FX (P0/P1)
- Xây room shell 3D nhất quán: sàn, tường, góc, cửa tròn/hatch, cột/dầm/khung. Đo điểm tụ, tương quan cửa/camera ở các frame thực; giữ camera timeline và motion riêng từng shot, không counter-rotate actor để giả camera. Chuyển V1 room art đã đạt sang UV/pigment, geometry cho vật cần depth; cửa/rim/ốc/chốt có thể instancing. Không build vùng không thấy nếu không ảnh hưởng bóng/reflection/occlusion.
- Restore chi tiết màu xanh, tím, vật liệu sờn, floor lines/nứt/hõm, ánh phản xạ; cast/contact shadow riêng cho actor. Ưu tiên world-space backdrop tái sử dụng, camera-specific cache chỉ nếu hash/camera/lighting đúng.
- FX x50/phấn/xương từ rig/curve; phối lại thời gian và mật độ theo source; giữ asset FX đã đạt, không mô phỏng đắt tiền nếu vẽ nét/particle nhẹ đã đủ.
- Kiểm chứng ngoài hai cảnh đã làm bằng cảnh camera thay đổi thật F8266–8315 (chỉ dùng đúng frame nguồn khi xác nhận shot boundary), chính mục tiêu chứng minh không gian 3D. Không thêm demo ngoài timeline.

## 5. Kế hoạch triển khai và chống sa lầy
Stage 0: checkpoint nguyên trạng, restore đúng source/rig/camera/room/art cache; lập patch plan với các module A–E. Không tải lại tất cả tài nguyên cũ nếu không cần.
Stage 1: sửa character pose/silhouette, garment kinematic, grasp. Render tối thiểu các key có giá trị trong hai cảnh hiện tại, crop từ 1080p khi cần; kiểm cùng F source. Nhóm độc lập: môi trường/camera và shader nghiên cứu song song, không sửa cùng file.
Stage 2: khi key đạt, kiểm chuyển động liền mạch 41 frame cup + 60 frame rise, sau đó camera shot 8266–8315 đủ khoảng thật. Sửa lỗi spike/hand/expressions/lighting theo nhóm. Một ảnh đẹp không phải G2. Không mở full render 34015 frame.
Stage 3: khi các nền tảng đạt và có chứng cứ ở nhiều góc, phân 892 segments theo 25 resource groups/23 content blocks trong production_manifest. Kiểm các nhóm khác (nhân vật ở độ tuổi/góc, bối cảnh, FX khác) bằng chính cảnh đại diện; những cảnh độc lập được triển khai song song. Không lấy 3 shot làm bằng chứng toàn bộ video; không tạo demo thêm. 
Stage 4: tiến hành production theo cụm scene/resource, khóa phần đã pass, kiểm từng scene trước đánh dấu final, update manifest có range contiguous. Chạy chunk thích hợp GitHub, check risk trước, cache đúng dependency, phục hồi job lỗi; chỉ rerender phần bị ảnh hưởng. Không busy-poll. Lưu kết quả thực tế ngay và gửi người dùng.
Stage 5: ghép full 34015 frame + nguồn âm thanh được phép (đúng timing). 3 QA rounds: đồ họa/tiểu tiết, motion/tương tác, toàn video/âm thanh. Kiểm MP4 duration, codec, frame coverage/duplicates, AV sync. Final chỉ khi pass thực tế; nếu blocker thật lưu checkpoint. 
Quy tắc chuyển stage: P0 (sai nền tảng, biến dạng, sai action/contact) chặn phần phụ thuộc; P1 (sai lớn style, camera, ánh sáng) phải sửa trước scene final; P2 (tiểu tiết có giá trị) gom nhóm để không lặp render. Không tuyên bố PASS dựa trên ngưỡng số tùy tiện. Hai vòng không tiến bộ phải đánh giá lại phương pháp theo bằng chứng và đổi giải pháp, không đổi tên revision. Giữ raw/paired/provenance, scene/asset/license; không commit reference pixel/audio hoặc tài nguyên không có quyền phân phối.
Chỉ benchmark renderer và cache khi cần. R05 motion batch wall-time tổng 5163.7 giây/101 frame ≈51.1 s/frame (gồm xây dựng/ghi output, chưa gồm các job khác). Nếu áp máy móc cùng mức cho toàn 34015 frame thì ~483 runner-giờ, không phải wall-clock hoặc chi phí thật; các nhóm cảnh khác có thể khác đáng kể. R09 single-frame batch total 572.5s/7≈81.8s/frame; không so tốc độ trực tiếp với batch 101 frame. Đo throughput trên các nhóm thật trước dự báo, tách build, bake, render và assemble. Không đổi chất lượng để tăng tốc.

## 6. Tài liệu kỹ thuật tham khảo (không xác nhận pipeline tác giả)
Blender 4.3 Shape Keys: https://docs.blender.org/manual/en/4.3/animation/shape_keys/introduction.html
Blender 4.3 Cloth Shape: https://docs.blender.org/manual/en/4.3/physics/cloth/settings/shape.html
Blender 4.3 Cloth Collisions: https://docs.blender.org/manual/en/4.3/physics/cloth/settings/collisions.html
Blender 4.3 Cloth Examples: https://docs.blender.org/manual/en/4.3/physics/cloth/examples.html
Blender 4.3 Line Art: https://docs.blender.org/manual/en/4.3/grease_pencil/modifiers/generate/line_art.html
Đây là phương pháp được đề xuất từ kiểm toán, chưa được thực thi hoặc chứng minh bằng R10. Không cam kết giống tuyệt đối hoặc công nghệ authoring gốc.
