from plan import rows
from timing import schedule
def clock(t):return '%02d:%02d'%(t//60,t%60)
def stamp(j,n):return max(s[-1] for s in schedule() if s[1]==n)//25+j*14
if __name__=='__main__':
 print('''## R10 • Bàn tay và chuyển động nhóm

Hai tệp MP4 mở trực tiếp, 1920 × 1080, 25 hình/giây, có nhạc nền và mốc chương.

- **CANH_MOI_R10_03m16.mp4** gồm 14 tình huống bổ sung. Mỗi tình huống có một góc cận tay 3D nằm giữa hai cảnh rộng.
- **DEMO_R10_08m28.mp4** giữ bản R09 dài 5 phút 12 giây, xen các cảnh mới vào 14 vị trí. Dấu + đánh dấu chương bổ sung. Đây là bản luyện động tác. Một số tình huống do nhóm dựng phát triển thêm.
- **XUONG_R10.zip** chứa mã nguồn phần bổ sung, bối cảnh Blender, mô hình thân và 70 hình kiểm tra. Tệp ZIP không đặt mật khẩu.

| Đoạn mới | Bản đầy đủ | Cận tay trong bản đầy đủ | Động tác |
|---|---|---|---|''')
 for j,(n,k,a,b,ref,title) in enumerate(rows):
  v=stamp(j,n)
  print('| %s | %s | %s – %s | %s |'%(clock(j*14),clock(v),clock(v+a),clock(v+b),title))
 print('''
### Dựng lại

Giải nén gói nguồn, vào thư mục rig10 và chạy `bash rebuild.sh` trên Ubuntu với Blender, Python 3, NumPy, ImageMagick, G++, libcairo2, DejaVu và FFmpeg. Mã lấy bản R09 đã phát hành, kiểm tra SHA-256 rồi dựng 42 đoạn bổ sung. Có thể chạy từng nhóm ở thư mục riêng với N từ 0 đến 6 và TYPE bằng hands hoặc ensemble qua `bash make.sh`. Đưa các đoạn MP4 từ output vào parts rồi chạy `python3 edit.py`. Gói nguồn chứa sẵn các phông và mô hình cần để tránh phụ thuộc vào thời hạn lưu của GitHub Actions.

Blender tạo phông, mô hình thân và hình học ngón tay. Mã C++ và Cairo tạo nét, đổ bóng và ghép các lớp. FFmpeg ghép cảnh, thêm mốc chương và phối lại nhạc nền R09. Tệp plan.py ghi mốc gợi ý để tìm đoạn tham khảo gần nhất, không phải bản chép nguyên cảnh.
''')
