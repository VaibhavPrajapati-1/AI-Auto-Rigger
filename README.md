# AI Auto Rigger

A web page for UniRig. Needs Linux (or Windows with WSL2) and an NVIDIA GPU with 8 GB+ VRAM.

## Setup
1. Unzip UniRig and follow the "Installation" section of its README (Python 3.11, PyTorch, CUDA packages).
2. Install the web library: `pip install gradio`
3. Copy `app.py` into the `UniRig-main` folder.
4. Run `python app.py` and open http://127.0.0.1:7860

The first run downloads the AI weights, so it takes longer.

## Sharing with others
`HOST=0.0.0.0 python app.py` makes it reachable on your network. There is no login,
so do not expose it to the internet as it is. Uploaded files stay in `jobs/` and `tmp/`;
delete old ones from time to time.

## Credits
Built on [UniRig](https://github.com/VAST-AI-Research/UniRig) by VAST-AI-Research (MIT License). UniRig is not included in this repository.
