# Audio source and reuse

Actual original EP01/EP02 final AAC and reference MP4 are inside private media; EP03 R06/R07/R08 finals have the actual mix. Reference rights unverified, never upload to public repo. `runtime/assets/ATTRIBUTION.md` covers the visual assets, not music. EP02 exact AAC copy: `episodes/EP02/source/tools/ep02_audio.py`. R06 report stores cut 25.1s, skip 11.5s, 80ms fade, 298 rope SFX / 131 landing SFX; exact full R06 mixing script not recovered. R07 audio equals R06 AAC packet stream and timing; preserve via stream copy when timeline unchanged. `restore_r08.py` is a parameterized port of original checkpoint `mix_r08.py` (unchanged algorithm), generates original deterministic rain/rope/landing Foley and restores the 50s clock while preserving R07 PCM outside 0.2s crossfades. It requires the exact input hashes and original evaluator; use only privately pending rights. Re-encode AAC once; do not claim packet identity R08/R07. No stand-alone external music or new licensing claim.

Example from root (output outside Master):
```
python shared/audio/restore_r08.py --reference episodes/EP01/media/reference.mp4 --r07 episodes/EP03/revisions/R07/media/WILLFORGE_EP03_R07_FINAL.mp4 --r07-qa episodes/EP03/revisions/R07/qa/WILLFORGE_EP03_R07_FINAL_QA.json --source-root episodes/EP03/revisions/R08/source --out ../r08_audio
```
Render audio synchronization from absolute event times, then listen and compare waveform/PTS; packet or peak checks alone not artistic approval.
