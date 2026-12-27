"""Index the six parts of the animation system. Never store frames from the reference here."""
from timing import schedule
from pathlib import Path
import json
names=[s.split('  ',1)[-1] for s in Path('chapters.txt').read_text().splitlines() if s.startswith("title=")][1:]
cues=[149,590,820,1259,1587,1707,2100,2341,2653,3080,3460,3629,3997,4304,4596,5162,5488,5567,6051,6303,6546,7092,7189,7688]
reference=[0,8.6,13.2,19.2,24,48.4,53,130.5,251.2,256,267.4,335.8,397,428.2,458.3,577.7,628.3,730.6,758.4,859,1037.2,1042,1108,1156.4]
tests=[
 'Ngón cái nằm ngoài ngón trỏ của bà trước lúc khép.',
 'Đầu ngón che lần lượt, cổ tay giữ trục khi siết.',
 'Thấy màn hình, người quay và nôi cùng phía khi đổi góc.',
 'Theo dõi đồng hồ và cổ tay khi xoay.',
 'Kiểm tra khoảng hở khi bé nhả tay.',
 'Thỏ trắng rơi, tay trống, thỏ nâu bay tới, bé đón rồi chuyển lại cho bà.',
 'Mỗi bước có một chân trụ, kiểm tra độ tuổi và độ dài chân.',
 'Dây và tay cùng dịch chuyển. Ánh sáng trên tay áo chuyển liên tục.',
 'Bà đỡ đến khi hai tay cháu ở dưới khay.',
 'Chân trụ trên bậc, mặt khay giữ ngang.',
 'So điểm tì và chủ thể đỡ khay ở hai phía cú cắt.',
 'Vật nằm trên lòng bàn tay, ngón cái đọc rõ.',
 'Trọng lượng xô dồn vào quai, thân đổi hướng khi nâng.',
 'Tách hướng nhìn, đổi người đỡ bóng, kiểm tra lúc bóng chạm nền.',
 'Hai tay giữ mốc trên sàn trong lúc thân hạ xuống.',
 'Ai cầm máy và màn hình hướng về ai khi chuyển tay?',
 'Nối tư thế mở tay với biểu cảm của hai người.',
 'Kiểm tra gấu nằm trên tay ai trước và sau góc cận.',
 'Gậy tách khỏi mặt và đầu gậy có điểm chống.',
 'Mũi giày phải vượt vật cản khi nhấc chân.',
 'Đối chiếu vị trí nút dây với cả hai bàn tay khi đổi góc.',
 'Các ngón ôm qua mặt trước sợi dây.',
 'Ánh mắt dẫn theo hướng ngón chỉ.',
 'Sau góc cận vẫn còn một ngón đi ngang, ngón cái khép từ dưới.']
cached=list(schedule())
def at(f):
 for i,n,k,a,b,u,v in cached:
  if a<=f<b:return u+round((f-a)*(v-u)/(b-a))
def build():
 parts={'Character':['cast.h','volume.h','form.py','chart.h'],'Motion':['rig.h','arm.h','stage.cpp'],'Hand':['hands.h','nursery.h','cast.h','segments.py'],'Interaction':['catch.h','court.h','phone.h','nursery.h','stage.cpp'],'Camera':['stage.cpp','timing.py','nursery.h'],'Environment':['wide.py','kitchen.py','yard.py','plates.yml']}
 index={'parts':parts,'fps':25,'scenes':[]}
 for n in range(1,25):
  shots=[dict(keep=bool(k),source=[a,b],output=[u,v]) for i,j,k,a,b,u,v in schedule() if j==n]
  entry='nursery' if n<=5 else 'practice' if n<8 else {8:'well',9:'carry',10:'carry',11:'carry',12:'token',13:'bucket',14:'basket',15:'press',16:'phone',17:'react',18:'token',19:'balance',20:'balance',21:'pull',22:'pull',23:'album',24:'react'}[n]
  index['scenes'].append(dict(id=n,title=names[n-1],entry=entry,reference_sec=reference[n-1],review=tests[n-1],cue=at(cues[n-1]),shots=shots))
 return index
if __name__=='__main__':Path('TECHNIQUE_REGISTRY.json').write_text(json.dumps(build(),indent=2,ensure_ascii=False))
