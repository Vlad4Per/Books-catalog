from task1.task1 import get_first_matching_object, word_statistics


# Tests for get_first_matching_object

def test_get_first_matching_object_found():
    objects = [1, 3, 5, 7]
    result = get_first_matching_object(lambda x: x > 4, objects)
    assert result == 5


def test_get_first_matching_object_not_found():
    objects = [1, 2, 3]
    result = get_first_matching_object(lambda x: x > 10, objects)
    assert result is None


def test_get_first_matching_object_empty_iterable():
    objects = []
    result = get_first_matching_object(lambda x: x > 0, objects)
    assert result is None


# Tests for word_statistics

def test_word_statistics_empty_input():
    lines = []
    result = word_statistics(lines)
    assert result == {}


def test_word_statistics_basic_case():
    lines = ["Hello world", "hello, World!"]
    result = word_statistics(lines)
    assert result == {"hello": 2, "world": 2}


def test_word_statistics_sorting_order():
    lines = ["a a b", "b b c"]
    result = word_statistics(lines)
    assert result == {"b": 3, "a": 2, "c": 1}


def test_word_statistics_case_sensitivity():
    lines = ["Python PYTHON python"]
    result = word_statistics(lines)
    assert result == {"python": 3}


def test_word_statistics_large_input():
    lines = ["word"] * 100_000
    result = word_statistics(lines)
    assert result == {"word": 80_000}
