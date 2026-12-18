from pathlib import Path


def test_env_example_has_names_only() -> None:
    path = Path(__file__).resolve().parents[3] / ".env.example"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        key, value = line.split("=", 1)
        assert key
        assert value == ""
