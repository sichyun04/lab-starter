import pytest

from harbor_portal.calculators import calc_restore_storage_gb, calc_termination_penalty


def test_restore_storage_dev_07() -> None:
    # DEV-07: 43GB -> 2 * 43 = 86 -> 10GB 올림 = 90GB
    assert calc_restore_storage_gb(43) == 90


def test_restore_storage_exact_multiple() -> None:
    assert calc_restore_storage_gb(50) == 100
    assert calc_restore_storage_gb(0) == 0


def test_restore_storage_negative_raises() -> None:
    with pytest.raises(ValueError):
        calc_restore_storage_gb(-1)


@pytest.mark.parametrize(
    ("total_discount_krw", "remaining_base_fee_krw", "expected_penalty_krw"),
    [(0, 0, 0), (0, 500, 100), (100, 0, 100)],
)
def test_termination_penalty_zero_boundaries(
    total_discount_krw: int,
    remaining_base_fee_krw: int,
    expected_penalty_krw: int,
) -> None:
    assert calc_termination_penalty(total_discount_krw, remaining_base_fee_krw)["penalty_krw"] == expected_penalty_krw


def test_termination_penalty_dev_08() -> None:
    # DEV-08: 누적 할인 60만 + 잔여 기본요금 200만 * 20% = 100만 (항목명: 변경 요금)
    res = calc_termination_penalty(600_000, 2_000_000)
    assert res["penalty_krw"] == 1_000_000
    assert res["billing_item"] == "변경 요금"
    assert res["citation"] == "HS-POL-002 Rev.1.8 제2조"


@pytest.mark.parametrize(
    ("total_discount_krw", "remaining_base_fee_krw"),
    [(-1, 0), (0, -1)],
)
def test_termination_penalty_negative_amounts_raise(
    total_discount_krw: int,
    remaining_base_fee_krw: int,
) -> None:
    with pytest.raises(ValueError, match="non-negative"):
        calc_termination_penalty(total_discount_krw, remaining_base_fee_krw)


@pytest.mark.parametrize(
    ("total_discount_krw", "remaining_base_fee_krw"),
    [(1.5, 0), (0, "1"), (True, 0)],
)
def test_termination_penalty_non_integer_amounts_raise(
    total_discount_krw: int,
    remaining_base_fee_krw: int,
) -> None:
    with pytest.raises(TypeError, match="integers"):
        calc_termination_penalty(total_discount_krw, remaining_base_fee_krw)


def test_termination_penalty_missing_amount_raises() -> None:
    with pytest.raises(TypeError):
        calc_termination_penalty(100)  # type: ignore[call-arg]
