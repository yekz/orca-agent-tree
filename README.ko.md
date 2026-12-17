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
| ✅ 지원됨 | Codex Desktop · OpenCode · DeepSeek Harness (DSH) · Antigravity Desktop · Trae CLI · Qoder CLI |
| 후보 (미지원) | Claude Code · Gemini CLI · GitHub Copilot CLI · Cursor CLI · Qwen Code · Kimi Code CLI |

**PR을 환영합니다!** 읽기 전용 세션 목록부터 시작하세요. 목록에 없는 하네스도 환영합니다.

[연동 안내](CONTRIBUTING.md) · [PR 템플릿](.github/pull_request_template.md)

## [Agent Tree ↗](https://orca.dev/plugins/yekz/orca-agent-tree)

Python 3.10 이상을 PATH에 추가하고 플러그인에서 Agent Tree를 설치하세요. 워커 권한을 확인한 뒤 트리 아이콘을 누르세요.

```sh
orca plugin install yekz/orca-agent-tree@v1.3.1
```

## 실행 세부 정보

팀 인원수를 누르면 완료된 에이전트가, 진행률 막대를 누르면 작업이, 세션을 누르면 도구 호출이 표시됩니다. 기록이 있으면 모델 뒤에 추론 강도와 컨텍스트 사용량이 표시됩니다.

새로 고침 옆 설정에서 세션 이름과 같은 줄에 표시할 Git 브랜치, 턴과 단계 수, 출력 속도(tok/s)를 선택하세요.

![세션](media/overview.png)
![작업 트리](media/tasks.png)
![실행 세부 정보](media/details.png)

> 4초마다 로컬 기록을 읽으며 데이터를 업로드하지 않습니다. 화면 공유 전에 대화 내용을 확인하세요.

## DSH 동반 플러그인(선택)

별도 프로젝트 `dsh-agent-tree`를 설치하면 DSH 세션 행 오른쪽의 작은 화살표로 해당 세션을 열 수 있습니다. 설치하지 않아도 DSH 세션, 목표, 팀 및 작업 트리 모니터링은 계속 작동합니다. 이 패키지는 아직 npm이나 플러그인 마켓에 공개되지 않았으며 공개 저장소에는 개인 로컬 경로를 넣지 않습니다. 아래 단계는 DSH 0.3.0에서 확인했습니다.

```sh
# DSH 0.3.0 local directory; use --profile desktop for the desktop profile
dsh plugin --profile web add link:<local dsh-agent-tree folder> -w
# or after npm pack in the local project, install the .tgz without link:
dsh plugin --profile web add <local dsh-agent-tree-0.1.0.tgz> -w
```

1. **활성화**: 새로 설치한 번들은 기본으로 선택됩니다. DSH 플러그인 페이지에서 `dsh-agent-tree`가 켜져 있는지 확인하고 필요하면 "지금 활성화"를 선택하세요.
2. **다시 로드**: HMR이 켜져 있으면 자동 적용됩니다. 아니면 DSH(데스크톱 앱은 다시 열기)를 재시작하세요.
3. **온라인 확인**: Agent Tree를 새로고침하고 설정을 열어 "DSH 동반 플러그인"에 "온라인"과 버전이 표시되는지 확인하세요.
4. **화살표 테스트**: DSH를 펼치고 세션 행 위에 마우스를 올린 뒤 오른쪽 화살표를 클릭하면 DSH가 해당 세션으로 전환됩니다.

상태: `ready` 온라인(`status.json` 프로토콜 v1, `ready` 참, 6초 이내 갱신), `offline`, `missing` 미설치, `incompatible` 호환되지 않음. 실패 시 DSH 전용 안내와 복구 단계가 표시됩니다. 동반 플러그인은 기존 세션으로만 이동하며 보관 해제나 새 세션을 만들지 않습니다. DSH 플러그인 페이지에서 끄거나 `dsh plugin --profile web remove dsh-agent-tree -w`로 제거해도 기본 모니터링은 영향받지 않습니다.

통신은 `$DSH_HOME/dsh-agent-tree`(기본 `~/.dsh/dsh-agent-tree`) 아래의 로컬 파일 IPC만 사용합니다. 수신 포트, 키, 채팅 텍스트는 없습니다. 프로토콜 v1 `request.json`에는 32자 무작위 nonce, Unix 밀리초 시간, 원본 세션 ID와 상위 ID만 들어갑니다. 서버는 8초 이내의 신선한 유효 요청만 처리하고 재전송을 거부하며, 최신 요청을 우선해 UTF-8 JSON을 임시 파일로 원자적으로 교체합니다.

[새 하네스 추가 → PR](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE) · [Icons](NOTICE.md)
