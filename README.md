# Paper Figure PPTX Skill

Reconstruct academic paper figures, screenshots, and technical diagrams into visually faithful PowerPoint slides.

This Codex skill is designed for hybrid reconstruction:

- readable text becomes editable PowerPoint text boxes;
- simple geometry becomes native PowerPoint shapes;
- complex icons, photos, thumbnails, dense plots, and visual details become local raster crops;
- generated PPTX files are validated against LibreOffice-rendered output, not script-only previews.

The skill is especially useful for rebuilding paper figures where exact visual alignment matters but full vector editability would create inaccurate icons or broken layout.

## Effect Comparison

The example below shows the source figure on the left and the LibreOffice-rendered PPTX reconstruction on the right. This is the validation target used by the skill; script-export previews are not treated as final evidence.

![Effect comparison showing source figure and LibreOffice-rendered PPTX reconstruction](docs/assets/effect-comparison.png)

## Features

- Pixel-perfect hybrid reconstruction mode for image-to-PPTX work.
- Optional semantic icon replacement mode when exact icon replication is not required.
- Fixed-coordinate text layout rules for Chinese and English academic figures.
- Native shape reconstruction for boxes, dividers, arrows, connectors, and panel frames.
- Local raster crop rules that prevent missing icon edges, clipped antialiasing, and shrunken icons.
- LibreOffice headless render validation workflow.
- Required validation report with editable elements, native shapes, crops, known differences, and correction passes.

## Requirements

- Codex with local skills support.
- Node.js when the generated workflow uses PptxGenJS.
- LibreOffice for true PPTX render validation.
- A PDF-to-PNG renderer such as Poppler `pdftoppm` for converting LibreOffice PDFs to PNGs.

On Windows, the default LibreOffice path used by the skill is:

```text
C:\Program Files\LibreOffice\program\soffice.exe
```

If your path differs, copy `config.example.json` to `config.local.json` in your local skill folder and adjust the path. Keep `config.local.json` out of version control.

## Tooling Setup

The skill does not automatically download system tools just because it is invoked. Install the tools below before use, or ask Codex explicitly to install/check them in your environment.

For normal use, install these required tools:

- LibreOffice, used to render PPTX files into validated PDFs.
- Node.js, used to run generated reconstruction scripts.
- Project Node dependencies, including PptxGenJS, `sharp`, and `pdfkit`.

On Windows, a minimal setup is:

```powershell
winget install -e --id TheDocumentFoundation.LibreOffice
winget install -e --id OpenJS.NodeJS.LTS
npm install
```

For full render validation and image comparison, install this recommended external tool:

- Poppler `pdftoppm`, used to convert LibreOffice-rendered PDFs into PNGs.

The Node packages are declared in `package.json` and installed with:

```powershell
npm install
```

If semantic icon replacement mode is used, additional local icon packages may be installed:

```powershell
npm install lucide-static
npm install @iconify-json/material-symbols
npm install @iconify-json/lucide
npm install @iconify-json/heroicons
```

Check the local environment with:

```powershell
python scripts/check_environment.py
```

For CI or repository validation without system tools:

```powershell
npm run check
```

For full local validation including LibreOffice and `pdftoppm`:

```powershell
npm run check:full
```

For strict validation that treats optional warnings as failures:

```powershell
npm run check:strict
```

If `pdftoppm` is unavailable, the skill can still generate PPTX and LibreOffice PDF outputs, but it cannot complete the preferred LibreOffice-rendered PNG comparison workflow until a PDF-to-PNG renderer is available.

When a required tool is missing, Codex should report the missing dependency and the affected output step instead of claiming full LibreOffice-rendered validation. System-level software such as LibreOffice, Node.js, Poppler, or ImageMagick should not be installed automatically unless you explicitly request installation or grant permission for that task.

## Installation

Clone this repository:

```powershell
git clone https://github.com/fengting124/paper-figure-pptx-skill.git
```

Copy or symlink the folder into your Codex skills directory:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codex\skills" | Out-Null
Copy-Item -Recurse -Force ".\paper-figure-pptx-skill" "$env:USERPROFILE\.codex\skills\paper-figure-pptx"
```

Restart Codex if the skill does not appear immediately in `/skills`.

## Usage

Ask Codex to use the skill with a reference image:

```text
Use $paper-figure-pptx.

Reconstruct this academic paper figure as an editable PowerPoint slide.
Use pixel-perfect hybrid reconstruction.
Export PPTX, LibreOffice-rendered PDF/PNG, side-by-side comparison, diff image, source script, and validation_report.md.
```

For cleaner redesigned icons instead of exact icon replication:

```text
Use $paper-figure-pptx.

Use semantic icon replacement mode.
Exact icon replication is not required; make the icons visually unified.
```

## Validation

Run the local validator:

```powershell
python scripts/validate_skill.py .
```

The validator checks that:

- `SKILL.md` exists;
- the YAML frontmatter contains `name` and `description`;
- the skill name is valid lowercase hyphen-case;
- the skill body is non-empty;
- optional `agents/openai.yaml` has basic interface metadata.
- `package.json` declares the required Node dependencies;
- `scripts/check_environment.py` exists.

## Repository Layout

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- scripts/
|   |-- check_environment.py
|   `-- validate_skill.py
|-- examples/
|   `-- prompts.md
|-- config.example.json
|-- package.json
|-- package-lock.json
|-- README.md
|-- LICENSE
|-- CONTRIBUTING.md
|-- CODE_OF_CONDUCT.md
|-- SECURITY.md
|-- CHANGELOG.md
`-- .github/workflows/validate.yml
```

## What Not To Commit

Do not commit generated user artifacts such as:

- reconstructed PPTX/PDF/PNG outputs;
- source reference images;
- local crop assets from private projects;
- `validation_report.md` from private figures;
- `config.local.json`;
- temporary render folders such as `libreoffice_render/`.

## License

MIT. See `LICENSE`.
