"""Поиск исполняемого файла OpenCode для запуска из Python на Windows/Linux.

Проблема: при установке через npm в PATH лежат только шимы opencode.cmd / opencode.ps1,
а subprocess.Popen без shell не умеет запускать .cmd/.bat (WinError 2).
Модуль находит реальный opencode.exe (или иной исполняемый файл) и возвращает его путь.
"""

import os
import re
import shutil
from pathlib import Path


def resolve_opencode_executable() -> str:
    """Возвращает путь к исполняемому файлу OpenCode.

    Порядок поиска:
    1. Переменная окружения OPENCODE_BIN (явный путь к exe).
    2. opencode.exe в PATH.
    3. Шим opencode(.cmd/.ps1) в PATH; для .cmd/.bat ищется реальный .exe:
       - <npm-dir>/node_modules/@opencode/cli/bin/opencode.exe;
       - путь *.exe, упомянутый внутри .cmd;
    4. opencode без расширения в PATH (POSIX / уже exe).
    """

    explicit = os.environ.get("OPENCODE_BIN")
    if explicit:
        path = Path(explicit)
        if path.exists():
            return str(path)
        raise RuntimeError(
            f"OPENCODE_BIN указывает на несуществующий файл: {explicit}"
        )

    for name in ("opencode.exe", "opencode"):
        found = shutil.which(name)
        if found:
            return _unwrap_shim(Path(found))

    for name in ("opencode.cmd", "opencode.bat", "opencode.ps1"):
        found = shutil.which(name)
        if found:
            return _unwrap_shim(Path(found))

    raise RuntimeError(
        "Исполняемый файл opencode не найден в PATH. "
        "Установите OpenCode CLI или задайте переменную окружения OPENCODE_BIN "
        "с полным путём к opencode.exe."
    )


def _unwrap_shim(shim_path: Path) -> str:
    """Для .cmd/.bat/.ps1-шима возвращает путь к реальному .exe."""

    if shim_path.suffix.lower() not in (".cmd", ".bat", ".ps1"):
        return str(shim_path)

    # npm-шим: <prefix>/opencode.cmd -> <prefix>/node_modules/@opencode/cli/bin/opencode.exe
    candidate = (
        shim_path.parent
        / "node_modules"
        / "@opencode"
        / "cli"
        / "bin"
        / "opencode.exe"
    )
    if candidate.exists():
        return str(candidate)

    # Общий случай: ищем путь *.exe внутри шима (например, "%dp0%\...\opencode.exe").
    try:
        text = shim_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        text = ""

    prefix = shim_path.parent
    for match in re.finditer(r'"([^"\r\n]+\.exe)"', text, flags=re.IGNORECASE):
        raw = (
            match.group(1)
            .replace("%dp0%", str(prefix))
            .replace("%~dp0", str(prefix))
            .replace("$basedir", str(prefix))
        )
        raw = raw.replace("\\", os.sep).replace("/", os.sep)
        candidate = Path(raw)
        if not candidate.is_absolute():
            candidate = prefix / candidate
        try:
            candidate = candidate.resolve()
        except OSError:
            pass
        if candidate.exists():
            return str(candidate)

    raise RuntimeError(
        f"Не удалось определить исполняемый файл opencode из шима {shim_path}. "
        "Задайте OPENCODE_BIN с полным путём к opencode.exe."
    )
