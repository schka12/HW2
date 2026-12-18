import pytest
from inventory_manager import (
    load_inventory,
    save_inventory,
    find_matching_items,
    remove_item_by_number,
    update_item_quantity,
    validate_new_item,
    calculate_summary,
)

@pytest.fixture
def sample_inventory():
    return [
        {"name": "Laptop", "category": "Electronics", "quantity": 10},
        {"name": "Mouse", "category": "Electronics", "quantity": 3},
        {"name": "Desk", "category": "Furniture", "quantity": 5},
        {"name": "Chair", "category": "Furniture", "quantity": 2},
    ]

def test_load_inventory(tmp_path):
    # Arrange
    file = tmp_path / "inventory.txt"
    file.write_text("Laptop|Electronics|10\n\nMouse|Electronics|3\n")
    # Act
    result = load_inventory(file)
    # Assert
    assert result == [
        {"name": "Laptop", "category": "Electronics", "quantity": 10},
        {"name": "Mouse", "category": "Electronics", "quantity": 3},
    ]

def test_load_missing_file(tmp_path):
    # Arrang
    file = tmp_path / "missing.txt"
    # Act
    result = load_inventory(file)
    # Assert
    assert result == []

def test_save_inventory(tmp_path, sample_inventory):
    # Arrange
    file = tmp_path / "inventory.txt"
    # Act
    save_inventory(sample_inventory, file)
    # Assert
    assert load_inventory(file) == sample_inventory

def test_save_empty_inventory(tmp_path):
    # Arrange
    file = tmp_path / "inventory.txt"
    # Act
    save_inventory([], file)
    # Assert
    assert file.read_text() == ""

def test_search_inventory(sample_inventory):
    # Arrange
    search_term = "lap"
    # Act
    result = find_matching_items(sample_inventory, search_term)
    # Assert
    assert result == [sample_inventory[0]]

def test_search_multiple_matches(sample_inventory):
    # Arrange
    search_term = "a"
    # Act
    result = find_matching_items(sample_inventory, search_term)
    # Assert
    assert [item["name"] for item in result] == ["Laptop", "Chair"]

def test_search_no_matches(sample_inventory):
    # Arrange
    search_term = "Phone"
    # Act
    result = find_matching_items(sample_inventory, search_term)
    # Assert
    assert result == []

def test_search_rejects_empty_term(sample_inventory):
    # Arange
    search_term = "   "

    # Act 
    with pytest.raises(ValueError):
        find_matching_items(sample_inventory, search_term)

def test_remove_first_item(sample_inventory):
    # Arrange
    expected = sample_inventory[1:]
    # Act
    result = remove_item_by_number(sample_inventory, 1)
    # Assert
    assert result == expected

def test_remove_middle_item(sample_inventory):
    # Arrange
    expected = [
        sample_inventory[0],
        sample_inventory[2],
        sample_inventory[3],
    ]

    # Act
    result = remove_item_by_number(sample_inventory, 2)

    # Assert
    assert result == expected

@pytest.mark.parametrize(
    "item_number",
    [0, -1, 5],
    ids=["zero", "negative", "too-large"],
)

def test_remove_invalid_number(sample_inventory, item_number):
    # Arrange
    original = sample_inventory.copy()
    # Act
    with pytest.raises(ValueError):
        remove_item_by_number(sample_inventory, item_number)
    assert sample_inventory == original

def test_update_quantity(sample_inventory):
    # Arrange
    new_quantity = 15
    # Act
    result = update_item_quantity(sample_inventory, 1, new_quantity)
    # Assert
    assert result[0]["quantity"] == 15
    assert result[1]["quantity"] == 3

def test_update_quantity_zero(sample_inventory):
    # Arrange
    new_quantity = 0
    # Act
    result = update_item_quantity(sample_inventory, 2, new_quantity)
    # Assert
    assert result[1]["quantity"] == 0

def test_update_negative_quantity(sample_inventory):
    # Arrnge
    new_quantity = -1
    #Ac
    with pytest.raises(ValueError):
        update_item_quantity(sample_inventory, 1, new_quantity)

def test_validate_valid_item(sample_inventory):
    # Arrange
    name = "Keyboard"
    category = "Electronics"
    quantity = 8
    # Act
    result = validate_new_item(name, category, quantity, sample_inventory)
    # Asert
    assert result is True

@pytest.mark.parametrize(
    "name, category, quantity",
    [
        ("", "Electronics", 5),
        ("Keyboard", "", 5),
        ("Key|board", "Electronics", 5),
        ("Keyboard", "Elect|ronics", 5),
        ("Keyboard", "Electronics", -1),
        ("Laptop", "Electronics", 5),
        ("LAPTOP", "Electronics", 5),
    ],
    ids=[
        "empty-name",
        "empty-category",
        "pipe-in-name",
        "pipe-in-category",
        "negative-quantity",
        "duplicate-name",
        "duplicate-case-insensitive",
    ],
)

def test_validate_invalid_item(sample_inventory, name, category, quantity):
    # Act
    with pytest.raises(ValueError):
        validate_new_item(name, category, quantity, sample_inventory)

def test_calculate_summary(sample_inventory):
    # Arrange
    expected = {
        "unique_items": 4,
        "total_quantity": 20,
        "low_stock": 2,
        "categories": {"Electronics": 2, "Furniture": 2},
    }
    # Act
    result = calculate_summary(sample_inventory)
    # Assert
    assert result == expected

def test_summary_category_case_insensitive():
    # Arrange
    inventory = [
        {"name": "Laptop", "category": "Electronics", "quantity": 5},
        {"name": "Mouse", "category": "electronics", "quantity": 5},
    ]
    # Act
    result = calculate_summary(inventory)
    # Assert
    assert len(result["categories"]) == 1

@pytest.mark.parametrize(
    "quantity, expected",
    [(4, 1), (5, 0)],
    ids=["low-stock", "not-low-stock"],
)
def test_low_stock_boundary(quantity, expected):
    # Arrange
    inventory = [
        {"name": "Test", "category": "Test", "quantity": quantity}
    ]
    # Act
    result = calculate_summary(inventory)
    # Assert
    assert result["low_stock"] == expected

def test_empty_summary():
    # Arrange
    inventory = []
    # Act
    result = calculate_summary(inventory)
    # Assert
    assert result == {
        "unique_items": 0,
        "total_quantity": 0,
        "low_stock": 0,
        "categories": {},
    }
