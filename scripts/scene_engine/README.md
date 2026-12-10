# Scene engine adapters

This package defines the local backend interface only. It intentionally ships without a generative backend.

To add a backend:
1. Create a separate adapter module implementing `SceneAdapter`.
2. Require an explicit local model path and pinned dependency profile.
3. Verify model license, hardware compatibility and storage requirements.
4. Disable implicit network downloads and all API/provider fallbacks.
5. Run a single representative shot smoke test and inspect the output.
6. Add measured runtime/memory information and a versioned adapter manifest.

Do not mark a backend operational until it passes tests on the actual target computer.
