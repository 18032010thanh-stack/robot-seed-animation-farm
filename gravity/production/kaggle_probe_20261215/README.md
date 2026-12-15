# Isolated Kaggle infrastructure verification

This workflow is separate from every native Blender render request and concurrency group. It authenticates with the repository's `KAGGLE_API_TOKEN` inside one GitHub Actions step. An empty temporary configuration requires live token introspection and an authenticated own-notebook listing; merely seeing a secret or a zero CLI exit code does not establish service access.

The main repository requests one private T4 notebook with internet disabled and a 180-second server execution cap. Its only input is a synthetic PyTorch convolution probe. A 150-second in-notebook deadline leaves time to write output. The workflow confirms private server metadata, waits for status, retrieves the output, and checks a unique nonce before reporting actual GPU computation. No Blender rendering, source media, credentials or private project assets are submitted to Kaggle.

The fallback repository initially runs `auth_only`, avoiding a duplicate GPU submission. Its report records actual authenticated access and an account fingerprint for later integration decisions. A successful auth-only report does not claim GPU or notebook execution.

The official Kaggle CLI is pinned to the observed PyPI release `2.2.5`; `six==1.17.0` supplies the missing compatibility import observed in the first clean-runner execution. That first execution failed before authentication, so it is not evidence of an invalid token. Installed package versions, execution commit, source hashes and selected service evidence appear in `integration_report.json`. Only that sanitized report and the synthetic notebook result are uploaded. Temporary authentication configuration, raw captured diagnostics, environment variables and credentials are excluded.

Official API references: <https://github.com/Kaggle/kaggle-cli/blob/main/docs/README.md>, <https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md>, <https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels_metadata.md>. This configuration does not infer quota or GPU availability from metadata; those claims require the returned notebook result.
