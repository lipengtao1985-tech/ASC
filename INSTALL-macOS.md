# macOS source preview

This is a source preview, not a signed or notarized .app/DMG. Apple Silicon and Intel are checked separately in GitHub Actions. CI checks offscreen GUI construction and structure export/readback, not interactive graphics, live AI planning, or optional simulation engines.

1. Install Python 3.11 for your Mac architecture. Avoid mixing Intel and ARM Python/packages.
2. Extract the source archive and open Terminal in its folder.
3. Run `bash Install-macOS.command` (internet required).
4. Run `bash Start-macOS.command`.

The launcher defaults to the CPU renderer. To try the experimental OpenGL renderer, run `ATOMSK_RENDERER=gpu bash Start-macOS.command`.

Install Atomsk separately and place `atomsk` on PATH, set `ATOMSK_ENGINE` to its executable, or select it in the first-run dialog. You may skip Atomsk setup to use the viewer and ASE features.

For local AI, start Ollama or the LM Studio local server. Install a chat model before or after ASC and click **Refresh models**. See [local model discovery](INSTALL.md#7-optional-local-ai) for ports and requirements. No model or engine is bundled. Windows-only Conda and LAMMPS lock files must not be used on macOS. Optional pymatgen/atomman/LAMMPS integration is not validated by this preview; configure a native environment through `ATOMSK_MATERIALS_PYTHON` if testing it.

New installations use `~/Library/Application Support/ASC`. Existing installations keep their data directory. Set `ASC_DATA` to override it.

Dependencies use a separate macOS requirements file. It pins direct dependencies but is not a complete hashed platform lock. Keep the installation log when reporting a problem.
