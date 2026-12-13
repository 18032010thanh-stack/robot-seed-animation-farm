"""Offline inspection document. The reference is decoded only for private QA."""
import subprocess,json,base64,pathlib,sys,os
from pathlib import Path
def pack(reference,study,output):
    frames=[*range(11,35),*range(53,68),*range(366,413)]
    sel='+'.join('between(n,%s,%s)'%p for p in ((11,34),(53,67),(366,412)))
    data=subprocess.check_output(['ffmpeg','-loglevel','error','-i',reference,'-vf',f"select='{sel}',scale=540:960",'-fps_mode','passthrough','-q:v','2','-f','image2pipe','-c:v','mjpeg','-'])
    def b64(d):return base64.b64encode(d).decode()
    pictures=[b64(x+b'\xff\xd9') for x in data.split(b'\xff\xd9') if x]
    assert len(pictures)==len(frames)
    html="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Đối chiếu • 24 fps</title>
<style>body{margin:0 auto;max-width:940px;background:#101116;color:#eee;font:16px system-ui;padding:12px}h1{font-size:21px;margin:0 0 8px}main{display:grid;grid-template-columns:1fr 1fr;gap:8px;text-align:center}video,img{max-height:64vh;max-width:100%;aspect-ratio:9/16}small{display:block;margin:6px}button{font:inherit;font-weight:bold;color:white;background:#303440;border:none;border-radius:7px;padding:9px 12px;margin:2px;cursor:pointer}button:first-child{background:#f3ee24;color:black}input{width:100%;accent-color:#e6dc00}p{line-height:1.6;color:#c7c9d3}header{display:flex;flex-wrap:wrap;justify-content:space-between}#stat{font-variant-numeric:tabular-nums;color:#fff04d}</style>
<header><h1>Thử chuyển động • Dream House</h1><b id="stat"></b></header>
<main><div><small>GỐC • MẪU PHÂN TÍCH</small><img id="ref" alt="Đối chiếu gốc"></div>
<div><small>DỰNG LẠI • GITHUB ACTIONS</small><video muted playsinline id="test" src="data:video/mp4;base64,@@VIDEO"></video></div></main>
<input id="slider" type="range" min="0" max="85" value="16">
<div><button onclick="play()">Phát / dừng</button><button onclick="go(i-1)">←</button><button onclick="go(i+1)">→</button><button onclick="go(16)">Khoanh tay</button><button onclick="go(35)">Lật tay</button><button onclick="go(69)">Cạnh cửa</button></div>
<p id="note"></p><p>Đánh số từ 0. 86 khung trích ở tốc độ 24 fps, cắt nối ba khoảng 11–34, 53–67 và 366–412. Hai bên dùng chung chỉ số khung gốc. Bản kiểm tra không có tiếng. Mở tệp bằng trình duyệt sau khi tải về. Ảnh bên trái chỉ dùng để so sánh.</p>
<script>
const imgs=@@IMG, frames=@@FR, v=document.getElementById('test'), s=document.getElementById('slider');let i=16;
function show(n){i=Math.max(0,Math.min(85,n));s.value=i;document.getElementById('ref').src='data:image/jpeg;base64,'+imgs[i];document.getElementById('stat').textContent='f'+frames[i]+'   /   '+(frames[i]/24).toFixed(3)+' s';document.getElementById('note').textContent=i<24?'Quan sát tay che ngực, nhịp nâng cằm, mắt nhắm và khẩu hình.':i<39?'So đường đi cổ tay, góc lòng bàn tay và lúc ngừng lời.':'So tỷ lệ hai người, hướng nhìn, bàn tay và phối cảnh cửa cuốn.'}
function go(n){v.pause();show(n);v.currentTime=(i+.05)/24}
function play(){if(v.paused){if(i==85)go(0);v.play()}else v.pause()}
function step(){if(!v.paused)show(Math.floor(v.currentTime*24+.0001));requestAnimationFrame(step)}
s.oninput=()=>go(+s.value);document.onkeydown=e=>{if(e.key=='ArrowLeft'||e.key=='ArrowRight'){e.preventDefault();go(i+(e.key=='ArrowLeft'?-1:1))}if(e.key==' '){e.preventDefault();play()}};
go(16);step();
</script></html>"""
    Path(output).write_text(html.replace('@@FR',json.dumps(frames)).replace('@@IMG',json.dumps(pictures)).replace('@@VIDEO',b64(Path(study).read_bytes())))
if __name__=='__main__':pack(*sys.argv[1:])
