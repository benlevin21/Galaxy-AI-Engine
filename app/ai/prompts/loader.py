from pathlib import Path
from typing import Any, Dict, Optional


PROMPTS_DIR = Path(__file__).resolve().parent
SYSTEM_PROMPT_PATH = PROMPTS_DIR / "system.md"


def _inject_variables(
    prompt: str,
    variables: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Replace template placeholders such as {{business_name}}.
    """

    if not variables:
        return prompt

    for key, value in variables.items():
        placeholder = f"{{{{{key}}}}}"
        prompt = prompt.replace(placeholder, str(value))

    return prompt


def load(
    category: str,
    prompt_name: str,
    variables: Optional[Dict[str, Any]] = None,
    include_system: bool = True,
) -> str:
    """
    Load a task prompt, inject variables, and optionally prepend
    the global Galaxy AI system instructions.
    """

    prompt_path = PROMPTS_DIR / category / f"{prompt_name}.md"

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Task prompt not found: {prompt_path}"
        )

    task_prompt = prompt_path.read_text(encoding="utf-8")
    task_prompt = _inject_variables(task_prompt, variables)

    if not include_system:
        return task_prompt

    if not SYSTEM_PROMPT_PATH.exists():
        raise FileNotFoundError(
            f"System prompt not found: {SYSTEM_PROMPT_PATH}"
        )

    system_prompt = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
    system_prompt = _inject_variables(system_prompt, variables)

    return (
        f"{system_prompt.strip()}\n\n"
        f"# Active Task\n\n"
        f"{task_prompt.strip()}"
    )