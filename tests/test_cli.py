import io
import json
import re
from pathlib import Path

import pytest

import harfidel
from harfidel.cli import main

ROOT = Path(__file__).parent.parent


def run(capsys, *args):
    assert main(args) == 0
    return capsys.readouterr().out.rstrip("\n")


def test_commands(capsys):
    assert run(capsys, "clean", "ሰላም፡፡") == "ሰላም።"
    assert run(capsys, "normalize", "ፀሐይ") == "ጸሀይ"
    assert run(capsys, "normalize", "--skip", "ts", "ፀሐይ") == "ፀሀይ"
    assert run(capsys, "latin", "ሰላም", "ለዓለም") == "selam le'alem"
    assert run(capsys, "latin", "--exact", "ሰላም") == "sälamə"
    assert run(capsys, "ethiopic", "selam") == "ሰላም"
    assert run(capsys, "ethiopic", "--exact", "sälamə") == "ሰላም"
    assert run(capsys, "sentences", "ሰላም። እሺ።") == "ሰላም።\nእሺ።"
    assert run(capsys, "tokens", "ሰላም 5") == "word    ሰላም\nnumber  5"
    assert run(capsys, "count", "") == "no words"


def test_json(capsys):
    assert json.loads(run(capsys, "count", "--json", "ፀሐይ ጸሀይ"))[0]["count"] == 2
    assert json.loads(run(capsys, "tokens", "--json", "ሰላም"))[0]["script"] == "ethiopic"


def test_standard_input(capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("ሰላም\n"))
    assert run(capsys, "latin") == "selam"


def test_problems_with_the_input(capsys, tmp_path):
    binary = tmp_path / "binary"
    binary.write_bytes(b"\xff\xfe\xff")
    assert main(["clean", "-f", str(binary)]) == 2
    assert main(["clean", "-f", str(tmp_path / "missing")]) == 2
    assert main(["clean", "-f", str(binary), "text"]) == 2
    assert main(["count", "-n", "-1", "a"]) == 2
    assert "Traceback" not in capsys.readouterr().err


@pytest.mark.parametrize("name", ["python", "console"])
def test_readme_examples_are_true(name, capsys, monkeypatch):
    """Every example in the readme is run, and must print what the readme says."""
    monkeypatch.chdir(ROOT)
    blocks = re.findall(rf"```{name}\n(.*?)```", (ROOT / "README.md").read_text("utf-8"), re.S)
    assert blocks
    for block in blocks:
        if name == "console":
            for command in re.split(r"^\$ ", block, flags=re.M)[1:]:
                line, _, expected = command.partition("\n")
                assert run(capsys, *line.split()[1:]) == expected.strip("\n"), line
        else:
            scope = vars(harfidel).copy()
            for line in block.splitlines():
                code, _, expected = line.partition("  # ")
                if expected:
                    assert repr(eval(code, scope)) == expected, code
                elif code.strip():
                    exec(code, scope)
