# PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
import ast
import re
from pathlib import Path

from phonebackupbox.foto import CRITERI
from phonebackupbox.lingua import EN


def test_ogni_testo_ha_l_inglese():
    usati = set(CRITERI.values())
    for file in (Path(__file__).parents[1] / "phonebackupbox").glob("*.py"):
        for n in ast.walk(ast.parse(file.read_text("utf-8"))):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "t" \
                    and isinstance(n.args[0], ast.Constant):
                usati.add(n.args[0].value)
    assert usati == set(EN)
    for it, en in EN.items():
        assert re.findall(r"\{.*?\}", it) == re.findall(r"\{.*?\}", en)
