from app.main import calculate_loyalty_points

def test_loyalty_points_standard():
    assert calculate_loyalty_points(12500.0) == 12

def test_loyalty_points_below_threshold():
    assert calculate_loyalty_points(950.0) == 0

def test_loyalty_points_zero():
    assert calculate_loyalty_points(0.0) == 0
