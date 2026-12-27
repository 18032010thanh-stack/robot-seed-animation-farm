# Chapter, set, cut-in, cut-out, original study window, new action
rows=[
(3,'w',4,10,'00:13','Mẹ lấy nét hai bà cháu'),
(6,'w',5,10,'00:48','Đón gấu bông'),
(7,'v',3,9,'03:10','Đổi tay quét lá'),
(8,'y',4,11,'01:10','Bà chỉ cách đổi tay trên dây'),
(10,'v',5,11,'04:10','Chuyền khay ở bàn chung'),
(13,'v',4,10,'06:30','Đổi người xách xô'),
(14,'g',4,9,'07:08','Đường bóng giữa hai đội'),
(15,'g',4,10,'07:30','Huấn luyện viên bấm giờ'),
(16,'v',4,9,'08:20','Bạn bè xem tin nhắn'),
(17,'g',3,10,'10:28','Xoay tay rồi chạm nắm đấm'),
(19,'t',4,10,'14:10','Trao gậy tiếp sức'),
(20,'t',3,8,'14:30','Trọng tài hạ cờ vượt rào'),
(21,'t',4,11,'16:40','Đổi tay kéo bánh xe'),
(23,'v',5,10,'18:28','Huy hiệu của đội cứu hỏa')]
if __name__=='__main__':
 with open('plan.h','w') as f:
  print('int cuts[][2]={'+','.join('{%d,%d}'%(a,b) for n,k,a,b,*_ in rows)+'};',file=f)
  print('const char *venues="'+''.join(r[1] for r in rows)+'";',file=f)
