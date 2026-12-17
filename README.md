# WILLFORGE — EP05 Boxing / EP06 Squats (Recovery Preview)

**Trạng thái:** Phục dựng từ source EP04 gốc và các video review R02 do dự án tạo. Đây **không phải** bản byte-identical của EP05/06 R02. Không gọi là final.

## Source và đầu vào

- Base nguyên gốc: `74252140a1423f2db2b334a8702812e14134d961`, repo 18032010thanh-stack/robot-seed-animation-farm (EP04). EP01/EP04 rig, tỷ lệ, geometry, asset và compositor được giữ nguyên.
- EP05 checkpoint cũ: `9cc8dc79ba5ddabb963631da9083de9bddef9c17`, Actions 49479172386.
- EP06 checkpoint cũ: `7865bb51251fdc486c826f8a4c3b994f1df30007`, Actions 49480794355.
- Repository lufyffq cũ không truy cập được trong phiên recovery; các module EP05/06 được viết lại dựa trên preview 50 giây đã lưu.
- Asset gốc có attribution/license; không mang nhạc thương mại lên repository. SFX được tổng hợp theo event; bản nhạc có quyền dùng ghép riêng sau khi render.

## Code

- `src/ep05.py`: Boxing — first round, jab/cross, footwork, counter, hook/slip, lightning combos.
- `src/ep06.py`: Squats — standard, deep/jump, split/switch, pistol/tuck.
- `src/recovery_motion.py`, `src/recovery_geometry.py`: joint-length IK and Blender planar geometry, không dùng AI ảnh.
- `tools/recovery_blender.py`: Blender Cycles atlas; native 540 cho preview, 1080 cho sản xuất sau approval.
- `render_recovery.py`: giữ môi trường/UI từ EP04, giống nền của hai review cũ; việc đổi nền riêng mỗi tập vẫn cần review sáng tạo.
- `tools/recovery_audio.py`: SFX procedural.
- `tools/audit_recovery.py`, `tools/recovery_concat.py`: kiểm tra motion, coverage/format.

## Chạy

```sh
python -m pip install -r requirements-render.txt
python tools/fetch_fonts.py
PYTHONPATH=. python tools/audit_recovery.py 05
PYTHONPATH=. python tools/audit_recovery.py 06
python render_ep05.py --width 540 --frames 180,1080,1620,2400 --output out/ep05
python render_ep06.py --width 540 --frames 180,1080,1620,2426 --output out/ep06
```

GitHub workflow `willforge-ep05-06-540.yml`: two episodes x six shards; 3,000 frames/50s each, 540×960 at 60fps. Produces preview MP4s + assembly/analytic QA. No auto upgrade to 1080. Keep old workflows in `workflow_history/`, not active on this branch. Commit and artifacts are source/preview evidence, not visual approval.

## EP05 R03 — From Human to Superhuman (storyboard only)

36 native Blender 540×960 stills cover 0.6–49.7s. Four original environments:
boxing gym → foundry → stormy industrial training yard → red storm quarry.
Motivation leaves immediately on Day 1, returns briefly and leaves again on Day 100,
then witnesses Obsession's air-tearing punch and holds his head in regret on Day 365.
Props evolve from bags to steel and concrete; environmental shockwaves and rift are
stylized fictional powers. More character dialogue; UI has increased title/counter gaps.
The storyboard uses staged key poses from the recovered rig, not full motion.
No MP4, no EP06 render, no AI images. Full animation follows visual approval.
Run `blender -b --python-exit-code 1 --python tools/ep05_r03_storyboard.py -- --out out/storyboard --samples 32`.
GitHub workflow `ep05-r03-storyboard.yml` renders four day batches in parallel.

## EP05 R05 approved storyboard → 540p60 video review
- Native Blender 540×960 / 60fps, 3000 frames, 50s. 12 independently encoded ranges.
- Explicit direction-aware Motivation departure, Day 100 return/departure, fixed intact bag and supports, black original-style background.
- Day 365 final impact at 49.25s: Discipline destroys the pillar and Obsession tears the air; Motivation regrets, both recoil to guard; cut at 50s.
- R05 approved 8-frame storyboard source retained. Continuous motion is a new implementation and is not yet visually approved.
- Oswald Bold (bundled SIL OFL), UI spacing as R05. No AI images. SFX in GH preview; supplied music mixed locally, not committed.
- Workflow `ep05-r05-video-540.yml`. Owner requested 540p review without extra visual QA; technical frame coverage and encoding verified by assembly only.
