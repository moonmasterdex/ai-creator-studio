# Mac M2 / 8 GB setup

## 1. Basic tools
Open Terminal and run:
```bash
xcode-select --install
```
Install Python 3.11 or newer from python.org, then check:
```bash
python3 --version
git --version
```

## 2. Project environment
```bash
cd ai-creator-studio
python3 -m venv .venv
source .venv/bin/activate
python scripts/validate_shotlist.py projects/seneca/shotlist.csv
```

## 3. Optional ComfyUI desktop
Use the official Apple Silicon installer linked from the ComfyUI documentation.
Keep model downloads minimal and monitor free disk space. With 8 GB unified memory,
prefer small image workflows and avoid expecting local video diffusion to be reliable.

## 4. Cloud generation
Use a notebook-based or hosted image-to-video demo that explicitly permits your use case.
Free GPU access is best-effort and may be rate-limited or unavailable. Keep each shot short,
download outputs promptly, and keep a local backup.

## 5. GitHub
Create a new empty repository named `ai-creator-studio`, then from this folder:
```bash
git init
git add .
git commit -m "Initial AI Creator Studio scaffold"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ai-creator-studio.git
git push -u origin main
```
Replace `YOUR-USERNAME` with your GitHub login.
