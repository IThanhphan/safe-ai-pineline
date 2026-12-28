from pathlib import Path
from typing import List
import yaml
from src.models import PromptPayload

BASE_DIR = Path(__file__).resolve().parents[2]
PROMPTS_DIR = BASE_DIR / "prompts" # lấy ra các version prompt


def list_available_templates() -> List[str]:
    # Liệt kê tên tất cả template YAML hiện có trong thư mục prompts
    if not PROMPTS_DIR.exists():
        return []
    return sorted(p.stem for p in PROMPTS_DIR.glob("*.yaml"))


def build_prompt(task: str, sanitized_input: str, version: str = "v2") -> PromptPayload:
    # Nạp template theo (task, version) và lắp ráp prompt chuẩn Role / Context / Task
    file_path = PROMPTS_DIR / f"{task}_{version}.yaml"
    if not file_path.exists():
        available = list_available_templates()
        raise FileNotFoundError(
            f"Không tìm thấy template '{file_path.name}'. Hiện có: {available}"
        )

    tpl = yaml.safe_load(file_path.read_text(encoding="utf-8"))

    # Dùng .replace() thay cho .format() để không bị lỗi KeyError khi template có chứa khối JSON {...}
    raw_instruction = str(tpl.get("task_instruction", ""))
    instruction = raw_instruction.replace("{user_input}", sanitized_input)
    instruction = instruction.replace("{{", "{").replace("}}", "}")

    role = str(tpl.get("role", "")).strip()
    context = str(tpl.get("context", "")).strip()

    full_prompt = (
        f"### ROLE\n{role}\n\n"
        f"### CONTEXT\n{context}\n\n"
        f"### TASK\n{instruction.strip()}"
    )

    return PromptPayload(
        task=tpl.get("task", task),
        template_version=tpl.get("version", f"{task}_{version}"),
        full_prompt=full_prompt,
    )