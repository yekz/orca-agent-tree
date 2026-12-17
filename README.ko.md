# Agent Tree · 세션 / 팀 / 작업 트리

**Command an army of agents from a single pane.**

[简体中文](README.zh.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [العربية](README.ar.md) · [اردو](README.ur.md)

Orca 사이드바에서 로컬 AI 세션, 하위 에이전트, 작업 트리를 프로젝트별로 확인하세요.

**Orca ≥ 1.4.311 · Python ≥ 3.10 · Windows**

![Agent Tree](media/cover.png)

## 하네스 연동

| 상태 | Harness |
| --- | --- |
| 로컬 호스트 | Orca |
| ✅ 지원됨 | Codex Desktop · OpenCode · DeepSeek Harness (DSH) |
| 후보 (미지원) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR을 환영합니다!** 읽기 전용 세션 목록부터 시작하세요. 목록에 없는 하네스도 환영합니다.

[연동 안내](CONTRIBUTING.md) · [PR 템플릿](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 이상을 PATH에 추가하고 플러그인에서 Agent Tree를 설치하세요. 워커 권한을 확인한 뒤 트리 아이콘을 누르세요.

```sh
orca plugin install yekz/orca-agent-tree@v1.2.2
```

## 실행 세부 정보

팀 인원수를 누르면 완료된 에이전트가, 진행률 막대를 누르면 작업이, 세션을 누르면 도구 호출이 표시됩니다. 기록이 있으면 모델 뒤에 추론 강도와 컨텍스트 사용량이 표시됩니다.

새로 고침 옆 설정에서 세션 이름과 같은 줄에 표시할 Git 브랜치, 턴과 단계 수, 출력 속도(tok/s)를 선택하세요.

![세션](media/overview.png)
![작업 트리](media/tasks.png)
![실행 세부 정보](media/details.png)

> 4초마다 로컬 기록을 읽으며 데이터를 업로드하지 않습니다. 화면 공유 전에 대화 내용을 확인하세요.

[새 하네스 추가 → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
