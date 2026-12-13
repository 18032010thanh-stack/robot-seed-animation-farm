# R03: sửa nguyên nhân gốc sau kiểm định hình ảnh R02b

## Kết luận của vòng R02b

**Cả 10 key đã render trên GitHub đều FAIL về đồ họa đối chiếu.** Các key là F8058, F8066, F8074, F8083, F8087, F8093, F8098, F8103, F8110 và F8117, dùng chỉ số frame nguồn bắt đầu từ 0. Biểu cảm và các pha FX lớn xuất hiện ở key tương ứng, nhưng hình thể, trang phục, sàn, ánh sáng và một số vị trí khuôn mặt còn sai rõ. Không có điểm số tương đồng được tính trong vòng này.

Kiểm định cấu trúc `PASS_POSE_HISTORY_AND_BAKE` là một kết quả riêng: thứ tự gọi pose và tua action đã bake không làm đổi kết quả hình học trong phép thử 60 frame. Sai số lớn nhất là 1.1246 × 10⁻⁶, dưới ngưỡng 10⁻⁴. Kết quả này không chứng nhận pose giống nguồn, chuyển động đẹp hoặc đồ họa đạt. Xem [biên bản hình ảnh](../qa/volume_r02b_actual_review.json) và [biên bản pose/bake](../qa/volume_r02b_pose_history.json).

Nguồn video có SHA-256 `b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b`. Các PNG R02b đến từ [GitHub run 49068192228](https://github.com/18032010thanh-stack/robot-seed-animation-farm/actions/runs/49068192228), commit `27ed7b06f75dd87b1415e84e5b4da5eb4751f7fe`, mã nguồn render SID `4934eec02b6ba78686d83831056cf4a68b3d298579daf16d0311a7f14bb1a21d`. SHA của video và SID của mã render là hai loại định danh khác nhau. Byte hash của cả 10 PNG đã khớp receipt từng frame. Hai bảng đối chiếu được xem đủ 10 hàng; F8058 và F8117 còn được kiểm tra ảnh toàn độ phân giải.

## Nhóm sửa, phạm vi và cách kiểm chứng

| Nhóm | Bằng chứng và nguyên nhân | Phương pháp R03 | Điều kiện kiểm chứng |
|---|---|---|---|
| Lớp sơn sàn, vòng và vết nứt | Geometry còn tồn tại nhưng nền đục order 1105 che các stroke phía sau. Hai tia vết nứt đo được stroke nằm sau nền khoảng 96 và 98 µm. | Thay dịch từng vertex theo tia đã chuẩn hóa bằng phép co giãn đồng tâm camera, giữ từng mặt phẳng phẳng và song song. Giữ ánh xạ UV thuần nhất đúng độ sâu mới. | Kiểm tra thứ tự ray-layer; render canary thực và đối chiếu vòng/vết nứt, alpha, contact. Kết quả hình học chưa phải chứng nhận compositing Cycles. |
| Tâm đầu và rig mặt | F8117: tâm đầu render (1095.74, 454.03), mục tiêu nguồn (1087, 443.5); lệch +8.74 px ngang, +10.53 px dọc. | Fit một control đầu 3D vào tia camera sau phép `_source_point`, tại độ sâu đầu đã chọn. Giữ mesh đầu và rig mặt dùng chung. | Tâm đầu phải chiếu đúng mục tiêu; xem lại cả key đầu đoạn và cuối đoạn. Chưa sửa `face.py` để tránh bù cùng một lỗi hai lần. |
| Trang phục, thân và contact | Torso/neck quá dựng, hem tạo góc rơi giữa hai gối, khoảng lộ cổ và chồng lấp tay/áo khác nguồn. Các lỗi tồn tại dù pose-history đã ổn định. | Sửa cấu trúc gốc garment và quan hệ với skeleton, sau đó mới xử lý nếp/vật liệu. Công việc của chủ sở hữu character đang chờ kết quả thực. | Đối chiếu silhouette thân/hem/collar ở nhiều key và tương tác bàn tay/đầu gối/sàn; không dùng một ảnh riêng để duyệt cả garment. |
| Rim, shading và nét | F8117: vùng trong mép phải có trung vị RGB nguồn (180,168,174), render (136,130,146). Rim đỉnh đầu nguồn khoảng 5–6 pixel sáng ấm; render khoảng 2 pixel. | Điều chỉnh hệ ánh sáng/vật liệu và độ dày nét theo nguyên nhân riêng. Không dịch nét mặt để chữa lỗi shading. | So sánh mảng sáng/tối, rim và nét ở cùng góc và nhiều key; giữ nhất quán khi camera/đầu đổi góc. |
| Biểu cảm và FX | Các pha pant → grit → weary, particles → chalk bones/×50 có mặt, nhưng overlay đang phủ một cơ thể còn sai hình. | Giữ hệ biểu cảm/FX tái sử dụng; đánh giá lại registration và occlusion sau sửa đầu/thân. | PNG đúng pha chỉ chứng minh trạng thái tại key. Clip liên tục mới kiểm tra chuyển pha, jitter và timing. |

### Phép sắp lớp đã kiểm tra và biến thể neo ở mặt trước

Với camera thiết kế `C`, vị trí gốc `P`, thứ tự lớp `o`, hệ số `k = 3e-6` và `M` là order lớn nhất của Canvas hiện tại, dùng:

```text
s(o) = 1 + (M - o) * k
P' = C + (P - C) * s(o)
```

Phép biến đổi giữ nguyên hình chiếu từ camera thiết kế và tính phẳng của mỗi lớp. Lớp order cao nhất nằm đúng mặt vật lý; lớp thấp hơn ở phía sau. Đây là điều cần cho hatch thật gắn vào tường không bị chồng sơn đẩy ra trước che khuất. `design_depth` và UV nhân độ sâu phải được cập nhật sau biến đổi.

Phép thử hình học trong bộ nhớ trước đó dùng `s_old(o) = 1 - o*k`. Bốn tia đã trở về thứ tự mong muốn; hai vết nứt ở trước nền khoảng 675 và 699 µm, độ lệch mặt phẳng tối đa khoảng 4.13 × 10⁻⁷ m. Biến thể neo mặt trước cộng cùng hằng số `M*k` vào mọi scale, nên giữ nguyên chênh lệch khoảng cách và thứ tự các lớp trên cùng tia trong số học chính xác. Biến thể neo này được suy ra từ phép thử; không ghi nhận thêm một lượt render hoặc build đầy đủ trong biên bản này. Chỉ tăng 30 lần độ dịch theo tia chuẩn hóa cũ sẽ không loại nguyên nhân gây đảo lớp.

### Không bù tâm đầu bằng sửa từng nét mặt

Sau phép fit tâm đầu, mô hình chiếu dự đoán phần lệch dọc còn lại khoảng 4 px ở mắt và 7 px ở miệng, riêng brows còn khoảng 6–9 px. Đây là ước lượng hình học, chưa phải số đo R03 render. Cần kiểm tra pitch/góc đầu và hình dạng từng nét sau khi có ảnh mới. F8058 đã có giọt mồ hôi và quan hệ nét tốt hơn R01; một phép dịch toàn bộ semantic anchors theo F8117 có thể làm hỏng key đầu đoạn và nhân vật dùng chung ở cup.

## Chứng minh đổi góc và tương tác bằng cảnh cup thật

Candidate cup dùng cùng đầu/rig, camera phối cảnh, chuyển động quay/lùi, tay với rồi nắm, và bát loe thật. Nguồn cho thấy bát đã ở cạnh ô tường trước khi tay đi vào; sau đó bát hạ xuống ngực. Hatch cần khung, chiều sâu recess, pane, bốn bolt và aperture xuyên lớp sơn phòng. Hình chiếu cũ ở góc rộng không chứng nhận hình học close-up này. Các mốc đo và độ chắc chắn nằm trong [cup projection targets](../qa/cup_projection_targets.json).

Độ sâu actor/camera/prop còn là suy luận; tâm tay bị che và tiếp xúc ngón/bát cần kiểm tra thực. Sai lệch cạnh hatch ở key cuối khoảng 42 px đã được ghi nhận. Cần PNG GitHub cùng frame ở các pha quay, nắm và hạ, rồi clip nguồn-aligned liên tục để kiểm tra mặt, contact và parallax. Chưa có visual PASS cho cup trong vòng R02b.

## Các cổng còn mở

R03 phải được kiểm tra bằng render GitHub thực sau khi các thay đổi đã tích hợp. Chưa có kiểm định clip R02b liên tục, âm thanh hoặc toàn bộ phim. Số frame được duyệt là final vẫn là **0/34.015**; ba vòng kiểm định cuối theo yêu cầu chưa hoàn tất. Các phép đo ở đây giúp chọn và kiểm chứng sửa nguyên nhân, không thay thế các cổng chất lượng đó.
