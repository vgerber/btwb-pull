from transform.result_parser import ResultParser


def test_parse_time_result_with_seconds():
    parser = ResultParser()
    result = parser.parse("14 mins 30 secs | Not Rx'd")

    assert result["type"] == "time"
    assert result["duration"] == {"value": 870, "unit": "seconds"}  # 14*60 + 30
    assert result["rx"] == False


def test_parse_time_result_without_seconds():
    parser = ResultParser()
    result = parser.parse("20 mins | Rx'd")

    assert result["type"] == "time"
    assert result["duration"] == {"value": 1200, "unit": "seconds"}
    assert result["rx"] == True


def test_parse_time_result_singular():
    parser = ResultParser()
    result = parser.parse("11 mins 1 sec | Rx'd")

    assert result["type"] == "time"
    assert result["duration"] == {"value": 661, "unit": "seconds"}
    assert result["rx"] == True


def test_parse_rounds_result():
    parser = ResultParser()
    result = parser.parse("8.0 rounds | Rx'd")

    assert result["type"] == "rounds"
    assert result["value"] == 8.0
    assert result["rx"] == True


def test_parse_reps_result():
    parser = ResultParser()
    result = parser.parse("211 reps | Not Rx'd")

    assert result["type"] == "reps"
    assert result["value"] == 211
    assert result["rx"] == False


def test_parse_rx_only():
    parser = ResultParser()
    result = parser.parse("Rx'd")

    assert result["rx"] == True
    assert "type" not in result


def test_parse_empty_result():
    parser = ResultParser()
    result = parser.parse("")

    assert result is None


def test_parse_none_result():
    parser = ResultParser()
    result = parser.parse(None)

    assert result is None
