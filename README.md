# Zark

**A voice driven desktop assistant with a cinematic interface and practical computer control.**

Zark answers in English, researches questions, and works with Windows applications when you ask it to. Its normal blue interface uses a soft male voice. The red interface and deeper voice appear during scripted angry moments. Zark stays one assistant throughout.

## What you can do

- **Talk or type.** Press Space or click the microphone to start listening. The mic starts off and remains off after a restart.
- **Interrupt a reply.** Speak while the mic is on, say “Zark, stop,” or click **Stop**.
- **Use your computer.** Zark can inspect visible Windows controls, click, type, and use keyboard shortcuts. It checks the screen after an action.
- **Research with context.** Animated panels show the current task and its result.
- **Try an emotional scene.** Say “Show me your angry side,” then “Calm down.”

![Zark interface](assets/zark-preview.png)

## Install on Windows

You need Python 3.11–3.13, [uv](https://docs.astral.sh/uv/), Node.js 22.22 or newer, and npm 11.19.0. Some voice features require an internet connection. Cloud answers require a configured AI provider. Local answers require Ollama and a compatible model.

```powershell
git clone https://github.com/ali-zain-ai/Zark-Desktop-AI-Assistant.git
Set-Location Zark
uv sync --extra desktop --extra voice --extra ultron-desktop --extra browser
Set-Location frontend
npm ci
npm run build
Set-Location ..
./Start Zark.cmd
```

The underlying Python package still uses `ultron` in some commands and module paths for compatibility. The displayed assistant is Zark.

## Privacy and control

Zark accepts local requests on this computer. Phone pairing and its key sharing endpoint have been removed. The desktop microphone stays off until you turn it on. Cloud answers and online speech services process the data needed for those features. Review your provider settings before using private content.

Windows accessibility controls provide the primary way to inspect an app. Visual targeting is a fallback for controls that accessibility APIs cannot expose. Zark does not require a second computer control service.

## Build and development

Run `npm run build` in `frontend` to build the interface. Run `python -m compileall -q src/ultron` to check Python syntax. The original package structure remains for import and launcher compatibility.

## License and acknowledgements

Zark is a customized project based on open source components. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for required original and third party attribution.


