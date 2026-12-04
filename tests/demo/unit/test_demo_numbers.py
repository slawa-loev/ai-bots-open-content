"""Unit tests for counting lines of code (N2)."""

from dabgw.demo.numbers import code_lines


def test_code_lines_skip_blank_lines_and_comments_in_config(tmp_path):
    # Arrange
    conf = tmp_path / "edge.conf"
    conf.write_text("# rules\nserver {\n\n    # a lane\n    listen 8080;\n}\n")

    # Act / Assert
    assert code_lines(conf) == 3


def test_code_lines_skip_docstrings_and_comments_in_python(tmp_path):
    # Arrange
    module = tmp_path / "m.py"
    module.write_text(
        '"""Module.\n\nMore.\n"""\n\n'
        "X = {\n    'a': 1,  # comment\n}\n\n\n"
        "class C:\n    '''Doc.'''\n\n    def f(self):\n        # why\n        return '''text'''\n\n\n"
        "def g():\n    pass\n"
    )

    # Act / Assert: X (3 lines), class, def f, return, def g, pass
    assert code_lines(module) == 8


def test_code_lines_of_an_empty_python_file_are_zero(tmp_path):
    # Arrange
    module = tmp_path / "empty.py"
    module.write_text("")

    # Act / Assert
    assert code_lines(module) == 0
