from app.checking import check_answer

from backend.app.parsing import parse_deck_text


def test_single_line():
    assert parse_deck_text("собака - perro") == [
        {"front": "собака", "answers": ["perro"]},
    ]

def test_multiple_answers():
    assert parse_deck_text("кошка - gato, minino") == [
        {"front": "кошка", "answers": ["gato", "minino"]},
    ]

def test_several_lines():
    text = "собака - perro\nкошка - gato"
    assert parse_deck_text(text) == [
        {"front": "собака", "answers": ["perro"]},
        {"front": "кошка", "answers": ["gato"]},
    ]

def test_blank_lines_skipped():
    text = "собака - perro\n\n\nкошка - gato"
    assert parse_deck_text(text) == [
        {"front": "собака", "answers": ["perro"]},
        {"front": "кошка", "answers": ["gato"]},
    ]

def test_whitespace_trimmed():
    assert parse_deck_text("  собака  -  perro , can ") == [
        {"front": "собака", "answers": ["perro", "can"]},
    ]

def test_whitespace_only_line_skipped():
    assert parse_deck_text("собака - perro\n   \nкошка - gato") == [
        {"front": "собака", "answers": ["perro"]},
        {"front": "кошка", "answers": ["gato"]},
    ]

def test_line_without_separator_skipped():
    assert parse_deck_text("собака - perro\nмусор\nкошка - gato") == [
        {"front": "собака", "answers": ["perro"]},
        {"front": "кошка", "answers": ["gato"]},
    ]

def test_answers_without_space_after_comma():
    assert parse_deck_text("кошка - gato,minino") == [
        {"front": "кошка", "answers": ["gato", "minino"]},
    ]

def test_exact_match():
    assert check_answer("perro", ["perro"]) is True

def test_case_insensitive():
    assert check_answer("Perro", ["perro"]) is True

def test_trims_surrounding_whitespace():
    assert check_answer("  perro  ", ["perro"]) is True

def test_collapses_inner_whitespace():
    assert check_answer("buenos    dias", ["buenos dias"]) is True

def test_ignores_trailing_punctuation():
    assert check_answer("perro!", ["perro"]) is True

def test_multiple_accepted_answers():
    assert check_answer("can", ["perro", "can"]) is True

def test_wrong_answer():
    assert check_answer("gato", ["perro"]) is False

def test_empty_input_is_false():
    assert check_answer("", ["perro"]) is False

def test_diacritics_sensitive_by_default():
    assert check_answer("nino", ["niño"]) is False

def test_diacritics_insensitive_when_enabled():
    assert check_answer("nino", ["niño"], strip_diacritics=True) is True

def test_accepted_answers_are_also_normalized():
    assert check_answer("perro", ["Perro!"]) is True

def test_punctuation_between_words():
    assert check_answer("hola mundo", ["hola , mundo"]) is True