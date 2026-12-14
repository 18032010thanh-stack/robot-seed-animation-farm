# Window controller proposal

`controller_proposal.json` supplies the two requested first canaries,
F8376 and F8397, with exact native source identity
`489c7d1c0ab089e94f00ecd38a409f4bcabfaeb42249b130e71b2eedbf64ac24`.
Root must merge its shot entries and dependencies into the authorized
project at the `gravity/` root; this nested proposal is not the live manifest.
No live controller, request, workflow or frozen runtime source was edited.

The command keeps the existing Blender 4.3.2 archive pin, Cycles CPU 16,
1920×1080 and 30 FPS. Both shots invoke the actual native entry, save a scene
and declare the strict source hash. Live receipts/blends remain beneath
`outputs/volume-489c7d1c0ab089e94/`; the build-only standalone receipt is not
written into that live archive.

The separate keys use `range_mode: whole`. The proposal's small scheduling
budget produces two independent jobs if used alone. The 60-second/frame
and 45-second/startup values are planning estimates, not measured window
render times. Root may use the combined wave's scheduler limits without
changing the native source identity or reducing image quality.

Verified private source PNGs are named `SOURCE_8376.png` and
`SOURCE_8397.png` in the recovered `rise_private_qa/window_source/` folder.
Both decode successfully as 1920×1080 RGB. Their SHA256 values are:

| Source frame | PNG SHA256 |
|---|---|
|8376|`cbc5bf27d16aee475d62afb44980b2c3170567883a307d039e2ba91cac9ed85d`|
|8397|`db7595a58b5a295d005e937feb49f0c0dfde7d8bfe11f1890b5910d7bb7bd195`|

The exact local paths were handed to root privately. The PNGs are not part
of this proposal, runtime closure or repository. Full implementation and
native build/reopen evidence are documented in `README.md`.
