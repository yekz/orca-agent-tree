"""Short display-only shell excerpts. Do not return raw command payloads."""
import json
import re

SENSITIVE = re.compile(
    r"(?i)(?:password|passwd|secret|bearer|authorization|cookie|credential|token|"
    r"api[_ -]?key|private[_ -]?key|access[_ -]?key|sk-|github_pat_|gh[pousr]_|"
    r"AKIA|AIza|密钥|密码|口令|令牌|https?://\S+[@?]|(?:^|\s)-(?:u|p|h)\s|"
    r"[A-Za-z0-9_+/=-]{40,}|-----BEGIN|(?:^|\s)[A-Z_]\w*=)"
)


def command_text(value):
    if isinstance(value, dict):
        value = value.get("command") or value.get("cmd")
    if isinstance(value, list):
        value = " ".join(x for x in value if isinstance(x, str))
    if not isinstance(value, str):
        return ""
    line = value.strip().splitlines()
    if not line:
        return ""
    first = " ".join(line[0].split())
    if SENSITIVE.search(first):
        exe = re.match(r"^[a-zA-Z][a-zA-Z0-9_.-]{0,18}(?=\s)", first)
        return (exe[0] + " " if exe else "") + "[…]"
    return first[:240] + (" …" if len(first)>240 or len(line)>1 else "")


def tool_command(payload):
    args = payload.get("arguments") or payload.get("action")
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except ValueError:
            return ""
    return command_text(args) if isinstance(args, dict) else ""
