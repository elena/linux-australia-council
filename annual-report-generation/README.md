# Linux Australia Annual Report


![Linux Australia logo](assets/branding/linux-australia-logo.png)


The Linux Australia Council produces a report every year. This serves a number of purposes to meet a range of the Council's obligations: 

* Constitution: the association's "activities" and "financial statements" are required to be "submitted to members"
* Grants and Sponsorship policy: recipients must submit a report for use here
* Subcommittees policy: subcommittees must submit their annual reports for use here

The Council isn't prescriptively required by the constitution to provide an "Annual Report", but it's the traditional form that we've submitted our obligations to the membership at the AGM to meet the constitutional requirement (`_MetGen-4_`).

Strictly the report does not need to be published but in the spirit of FOSS, we share this.
##### Administrative Procedure

Per the calendar: https://github.com/linuxaustralia/constitution_and_policies/blob/master/activities-calendar.md in December the office bearers prepare their reports for the AGM and the other details are gathered.

These can be populated in the `md` files here and generated in to a report.

## Report Generation

### Local build

`./scripts/build-pdf.sh`

### Set up a new report

In this file: `./scripts/build-pdf.sh`, set directory to render:

```bash
SRC_DIR="2026"
```

Styles

```bash
STYLE="${SRC_DIR}/report-style.typ"
```

#### Install Requirements

Python:
```bash
python3 -m pip install pypdf
```

OS:
```bash
sudo apt install pandoc poppler-utils
sudo snap install typst
# *or*
sudo pacman -S pandoc-cli poppler typst
# *or*
sudo dnf install pandoc poppler-utils
sudo dnf copr enable claaj/typst
sudo dnf install typst
# *or* 
brew install pandoc poppler typst
```

**Build** 
```
./scripts/build-pdf.sh
```

#### Regenerate Cover assets

**Requirements**

Python:
```
pip install numpy Pillow
```

OS:
```bash
sudo apt install librsvg2-bin
# *or*
sudo pacman -S librsvg
# *or*
sudo dnf install librsvg2-tools
# *or*
brew install librsvg
```

##### Cover graphic art

Basic:
```bash
python3 ./scripts/cover-art.py \\
  --output 2026/assets/cover-art-2026.png \\
  --seed 2026
```

All features (with shadow tux):
```bash
python3 ./scripts/cover-art.py --output 2026/assets/cover-art-2026.png \\
  --seed 2026 --width 1642 --height 1095 --bubbles 45 --saturation 0.7 \\
  --tux 3 --tux-svg assets/branding/tux.svg --tux-bubbles --tux-size 2.0 \\
  --tux-alpha 0.5 --tux-central --tux-coat-light 0.95 \\
  --tux-random-rotation --tux-saturation 0.12 --tux-seed 42
```

##### Cover PDF

Basic:
```bash
python3 ./scripts/cover-page.py \\
  assets/branding/cover-2026-generated.png
```

All features (references graphic generated above):
```bash
python3 ./scripts/cover-page.py \\
  assets/branding/cover-2026-generated.png \\
  --art 2026/assets/cover-art-2026.png \\
  --year 2026 \\
  --gradient-start '#ff714f' \\
  --gradient-end '#ffd507' \\
  --dark '#515153' \\
  --text '#ffffff' \\
  --logo assets/branding/linux-australia-logo.png \\
  --font assets/fonts/Cairo-Bold.ttf \\
  --width 1655 \\
  --height 2340
```


### Automated build

GitHub Actions rebuilds the PDF on changes to `2026/**`, `scripts/**`, and `assets/**`, and on manual workflow dispatch. The PDF is uploaded as a 30-day artifact.



