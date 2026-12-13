# Private candidate: cảnh nằm và camera pullback Gravity

**Phạm vi lượt này:** camera và support geometry có điều kiện cho F6857–6892, cùng một kế hoạch rig nằm dựa trên các mốc nguồn. Chưa có actor đã giải rig, render hoặc kiểm định chuyển động. F6807 chưa có calibration được chấp nhận và module cố ý từ chối frame này. Không chỉnh các module hoặc snapshot R04 đang render.

Nguồn là đúng ba PNG F6807/F6857/F6892 đã ghi trong `gravity/qa/chamber_pullback_camera_targets.json` và `gravity/qa/chamber_pullback_pose_targets.json`. SHA video chuẩn: `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`. Chỉ dùng mốc hình học đo từ ảnh để phân tích; không dùng pixel nguồn làm render.

## 1. World gauge nhất quán

| Thành phần | Candidate trong world | Căn cứ và giới hạn |
|---|---|---|
| Trục | X theo chiều ngang slab, Y dọc slab từ đầu gần ra xa, Z thẳng đứng | Một hệ tọa độ chung, không theo camera từng frame. |
| Gray slab | Rộng 2,7839 m, dài 6,6997 m, mặt trên Z=0,18 m | Chiều rộng/dài từ rectangle fit F6857; kích thước tuyệt đối dùng head radius chung làm gauge. Đây không phải kích thước gốc đã biết. |
| Gold pad | X=[−1,2805;1,2051], Y=[0,34795;1,44833], mặt trên Z=0,31 m | Fit ba góc nhìn thấy ở F6857; residual khoảng 0,16–1,47 px. Pad riêng nằm ở đầu slab. |
| Head | Radius mesh 0,57 m, outline radius 0,597 m | Tái sử dụng đầu hiện có. Tâm camera-fit (−0,67613;1,57500;0,88). |
| Contact đầu | Hạ tâm khoảng 0,0143 m để tiếp xúc đúng mép pad | Không dịch camera để giấu sửa contact. Tâm đã sửa còn chiếu F6857 khoảng (476,57;466,34), r=153,00, nằm trong uncertainty 5 px của mốc đầu. |
| Lens | 24,7014 mm trên sensor 36 mm | Một seed suy ra với principal point (960,540), pinhole và slab chữ nhật. Lens không được phục hồi duy nhất. |

`support_geometry()` trả về primitive slab/pad có độ dày thật. Có thể dựng box bevel trong Blender rồi tái dùng palette/material V1. Không tạo mặt phẳng ảnh hoặc billboard. Environment đầy đủ chưa được fit; cần kiểm tra các wall/bench/window landmarks riêng trước khi gộp vào chamber hiện có.

## 2. Camera mid/final đã giải được phần nào

| Key | Camera world | Fit quan sát được |
|---|---|---|
| F6857 | (2,1929;−2,9619;2,7563) | Bốn góc slab được khớp bằng construction. Head trước sửa contact chiếu (476;463), r≈153,19. |
| F6892 | (27,4392;−22,8357;14,7034) | Fit chung slab và đầu: sai lệch từng thành phần góc slab tối đa khoảng 2,36 px. Head trước sửa contact chiếu (768,20;560,33), r≈20,12 so với nguồn (772;558), r=22,5±2,5. |

Camera cuối rất xa so với head gauge; chưa được chứng nhận phù hợp geometry toàn bộ phòng. Không coi camera range này là kích thước chamber gốc. Cần kiểm tra camera không bị các tường thật che khuất khi có environment đầy đủ.

`chamber_state(frame)` hỗ trợ F6857–6892, nội suy position và basis bằng một smoothstep có ghi trạng thái candidate. Chưa có bằng chứng rằng vận tốc này giống nguồn. Camera basis trực chuẩn được kiểm tra đủ 36 frame. Không có render local hoặc GitHub trong lượt này.

## 3. Một held pose chưa khớp actor nguồn

Các điểm F6857 được giao với tên **source-mapped landmarks**, không được gọi là bone centres. Chúng đến từ việc cắt tia camera với các độ cao volume/support được ghi rõ. Chiếu nguyên các world points này sang F6892 cho các sai lệch đáng kể:

| Mốc | Nguồn F6892 | Held mapping chiếu F6892 | Sai lệch x/y |
|---|---:|---:|---:|
| Near wrist | (792;578) | (777,22;581,02) | (−14,78;+3,02) px |
| Near elbow region | (816;580) | (792,80;586,43) | (−23,20;+6,43) px |
| Hip seam | (825;571) | (809,60;580,96) | (−15,40;+9,96) px |
| Ankle cuff | (846;573) | (831,65;585,96) | (−14,35;+12,96) px |
| Toe | (857;577) | (836,28;591,13) | (−20,72;+14,13) px |

Các sai lệch này vượt uncertainty của actor nhỏ cuối cảnh. Vì vậy **camera/support fit không duyệt actor**. Chưa thể phân biệt các khả năng: pose hoặc độ sâu actor thay đổi; giả thuyết camera/support hoặc vị trí internal joints chưa đúng; hoặc nguyên bản dùng deformation/art direction phụ thuộc góc nhìn. Ba still key không xác định được công nghệ gốc và không chứng minh actor là 2D hay 3D.

## 4. Kế hoạch skeleton nằm có thể triển khai

Tạo một target function riêng `reclining_targets`, dùng chung armature, mesh, materials, face và pose conversion đã sửa của V1. Không gọi `_cup_targets`, không xoay toàn bộ standing rig để làm tư thế nằm.

| Hệ | Constraint và cách dựng | Cổng cần kiểm tra |
|---|---|---|
| Head/neck | Đầu tựa mép pad theo contact ở trên. Dùng roll nhìn thấy −61° đến −64° như constraint hình ảnh, chưa coi đó là world Euler. Fit face/curl khi có rig. | Chiếu đúng vùng đầu; không nổi hoặc xuyên pad; bề mặt mặt vẫn bám head 3D. |
| Trunk/pelvis | Spine chạy gần theo slab X; hip seam là vùng quần/áo, không phải pelvis joint chính xác. Fit chest và pelvis trong volume áo, giữ support dưới thân. | Tư thế nằm, neckline và ngực theo nguồn; cloth không giữ hình áo standing. |
| Near arm | Shoulder region → elbow thấp → wrist quay về má; near hand cuộn. Giải two-bone với bone lengths đang dùng, cho phép joint nằm bên trong contour. | Mapped upper/fore segments chưa bằng lengths 0,62/0,49; phải báo residual IK và source reprojection, không silently stretch. |
| Far arm | Tay duỗi qua đầu và nhô ra phía trái. Far shoulder bị che; solve amodal shoulder/clavicle và elbow cùng fixed lengths. Far hand mở/relaxed độc lập near hand. | Wrist/fingers ở close/mid key; không suy ra hidden shoulder từ mép đầu hoặc ép limb lên cùng một plane. |
| Legs/feet | Một chân hiện rõ, chân kia bị che. Hip/cuff/toe là các vùng nguồn; knee depth còn chưa biết. Giải chiều dài 0,84/0,72 và giữ cả hai chân. | Không delete chân bị che. Không coi stitch quần là knee. Kiểm tra foreshortening, pad/floor contact và penetration. |
| Garment | Dùng topology và deformer V1 hiện có, thêm trạng thái reclining và support sag cần thiết. | Tránh việc cả shirt xoay rigid cùng standing skeleton; xem close/mid trước khi duyệt wide. |

API private cố ý trả `rig_pose_ready=False`. Những điểm world hiện có là đầu vào cho solve anatomy, không phải rig hoàn tất. Trước khi claim một góc nhìn thứ ba đạt, phải kiểm tra actor thật với camera phù hợp, mesh/skin, biểu cảm, các contact và chuyển động — không chỉ camera/slab.

## 5. F6807: nhánh đã bác bỏ và blocker rõ ràng

F6807 có head bị crop và pad bị che. Correspondence của góc gold nhìn thấy chưa chắc chắn. Đã thử hữu hạn các cách gán góc đối với cùng slab/pad/head:

- Fixed lens candidate tốt nhất vẫn cho head radius≈311,7 px so với 351±12 và sai body projection lớn.
- Cho phép focal length tự do trong một thử bounded không sửa được các constraint: nghiệm chạm lower bound 10 mm, camera Z≈0,094 m thấp hơn mặt pad 0,31 m, head radius≈276,3 px và y≈205,4 so với y=280.

**Nhánh này bị bác bỏ.** Không dùng nó làm camera đầu shot, không thêm các bù contour nối tiếp. `chamber_state(6807)` chủ động báo lỗi để tránh vô tình render một shot đã có calibration sai.

Bước tiếp theo cho cảnh này là xác minh correspondence/transition của pad và camera bằng clip liên tục, rồi giải actor pose/depth cùng các constraint support. Root đang ưu tiên bằng chứng liên tục của cup/rise trước khi triển khai scene này; không cần thêm một vòng search vô hạn ở bản private.

## Files và trạng thái

- `chamber_stage_candidate.py`: module stdlib, không nhập bpy/ảnh; camera/support và pose constraints cho mid/final.
- `private_structural_check.json`: 36 camera basis checks, contact geometry và hai key states.
- `chamber_pullback_calibration.json`: số liệu mid/final fit.
- `chamber_pullback_first_view_fit.json`: các giả thuyết correspondence bị giới hạn.
- `chamber_pullback_first_zoom_fit.json`: nhánh lens 10 mm bị bác bỏ.

Toàn bộ nội dung là **candidate/diagnosis**, không phải final approval, không có ảnh AI và không có source V2.
