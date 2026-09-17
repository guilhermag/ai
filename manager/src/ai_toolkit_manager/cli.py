from pathlib import Path

from ai_toolkit_manager.models import TaskContext
from ai_toolkit_manager.runners import run_antigravity


def print_header():
    print()
    print("=" * 60)
    print("AI Toolkit Manager")
    print("=" * 60)
    print()


def read_project_root() -> Path:
    while True:
        raw = input("Project root: ").strip().strip('"')

        if not raw:
            print("Project root é obrigatório.")
            continue

        path = Path(raw).expanduser().resolve()

        if not path.exists():
            print(f"Caminho não existe: {path}")
            continue

        if not path.is_dir():
            print(f"O caminho não é uma pasta: {path}")
            continue

        return path


def read_project_id(project_root: Path) -> str:
    default = project_root.name

    raw = input(
        f"Project id [{default}]: "
    ).strip()

    return raw or default


def resolve_ai_root() -> Path:
    current = Path(__file__).resolve()

    for parent in current.parents:
        if (
            (parent / "antigravity").exists()
            and (parent / "codex").exists()
            and (parent / "config").exists()
        ):
            return parent

    raise RuntimeError(
        "Não foi possível localizar a raiz da Personal AI Toolkit."
    )

def read_prompt() -> str:
    print()
    print("Descreva o problema que deseja investigar.")
    print("Finalize com uma linha vazia.")
    print()

    lines = []

    while True:
        line = input("> ")

        if not line.strip():
            break

        lines.append(line)

    return "\n".join(lines).strip()


def build_debug_prompt(context: TaskContext) -> str:
    return f"""
Use o workflow debug-task.

Project id:
{context.project_id}

Project root:
{context.project_root}

Personal AI Toolkit root:
{context.ai_root}

Problema relatado pelo usuário:

{context.user_prompt}

Execute o workflow normalmente.

Use o project root como referência principal para código,
configuração, testes e comportamento do projeto.

Use a Personal AI Toolkit root apenas para skills,
workflows, configuração e artifacts persistentes.

Não implemente alterações fora das regras do workflow.
""".strip()


def create_preview(
    response: str,
    max_lines: int = 20,
) -> str:
    lines = response.splitlines()

    if len(lines) <= max_lines:
        return response

    return "\n".join(
        [
            "...",
            *lines[-max_lines:],
        ]
    )


def print_context(context: TaskContext):
    print()
    print("-" * 60)
    print("TASK CONTEXT")
    print("-" * 60)
    print(f"Project id:   {context.project_id}")
    print(f"Project root: {context.project_root}")
    print(f"AI root:      {context.ai_root}")
    print()


def print_result(result):
    print()
    print("-" * 60)
    print("ANTIGRAVITY / debug-task")
    print("-" * 60)

    print(f"Success: {result.success}")

    print(
        "State:",
        result.workflow_state or "UNKNOWN",
    )

    if result.tokens is not None:
        print(f"Tokens: {result.tokens:,}")

    if result.duration_seconds is not None:
        print(
            f"Duration: "
            f"{result.duration_seconds:.2f}s"
        )

    print()
    print("Preview:")
    print()
    print(create_preview(result.response))
    print()


def interaction_loop(result):
    while True:
        print("[Enter] Continue")
        print("[v] View full output")
        print("[c] Cancel")
        print()

        choice = input("> ").strip().lower()

        if choice == "":
            return "continue"

        if choice == "v":
            print()
            print("=" * 60)
            print("FULL OUTPUT")
            print("=" * 60)
            print()
            print(result.response)
            print()
            continue

        if choice == "c":
            return "cancel"

        print()
        print("Opção inválida.")
        print()


def main():
    print_header()

    project_root = read_project_root()
    project_id = read_project_id(project_root)
    ai_root = resolve_ai_root()
    user_prompt = read_prompt()

    if not user_prompt:
        print("Nenhum problema informado.")
        return

    context = TaskContext(
        project_root=project_root,
        project_id=project_id,
        ai_root=ai_root,
        user_prompt=user_prompt,
    )

    print_context(context)

    print("Executando Antigravity / debug-task...")
    print()

    result = run_antigravity(
        build_debug_prompt(context),
        context,
    )

    print_result(result)

    if not result.success:
        print("A execução do Antigravity falhou.")

        if result.error:
            print()
            print(result.error)

        return

    action = interaction_loop(result)

    if action == "cancel":
        print()
        print("Execução encerrada pelo usuário.")
        return

    print()
    print(
        "Próxima etapa ainda não está "
        "automatizada nesta versão."
    )
    print(
        f"Estado atual: "
        f"{result.workflow_state or 'UNKNOWN'}"
    )


if __name__ == "__main__":
    main()