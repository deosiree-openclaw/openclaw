---
name: voice-greetings
description: Generate multi-role greeting voice clips with distinct timbres (Master/Fe-Dev/Be-Dev/Automator). Use when the user asks to convert role greetings to audio, produce different voice styles per role, or prepare Discord-ready audio files for posting.
---

# Voice Greetings

Generate 4 role greetings with different voices and save as audio files.

## Workflow

1. Run script:
   - `python3 scripts/generate_role_greetings.py --out ./out`
2. Verify outputs:
   - `master.mp3`
   - `fe-dev.mp3`
   - `be-dev.mp3`
   - `automator.mp3`
3. Optionally generate a merged file:
   - `python3 scripts/generate_role_greetings.py --out ./out --merge`

## Default role lines

- Master: 早上好，蛋总。我是总控 Master，负责全局拆解与交付推进。
- Fe-Dev: 早上好，我是前端专家 Fe-Dev，界面与交互我来兜底。
- Be-Dev: 早上好，我是后端专家 Be-Dev，接口、稳定性和业务逻辑由我守护。
- Automator: 早上好，我是自动化专家 Automator，重复工作交给我，流程自动跑起来。

## Notes

- Script uses Microsoft Edge TTS (`edge-tts`) for robust Chinese voices.
- If `edge-tts` is missing, install: `pip install edge-tts`.
- This skill only produces audio files. Channel delivery should use platform messaging capabilities available in runtime.
