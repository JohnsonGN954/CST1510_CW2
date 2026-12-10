"""Tests for app_model/users.py: hashing, register, login, and the SQL safety rules."""
import pytest

from app_model.users import (add_user, delete_user, generate_hash, get_all_users,
                             get_user, is_valid_hash, login_user, migrate_users_file,
                             register_user, update_role)


def test_hash_is_salted_and_checkable():
    first, second = generate_hash("Secret123"), generate_hash("Secret123")
    assert first != second                          # a new random salt every time
    assert is_valid_hash("Secret123", first)        # checkpw still recognises both
    assert is_valid_hash("Secret123", second)
    assert not is_valid_hash("secret123", first)    # wrong password is rejected


def test_register_stores_a_hash_never_the_password(conn):
    ok, _ = register_user(conn, "anna", "longenough1")
    assert ok
    stored = get_user(conn, "anna")[2]              # column 2 = password_hash
    assert stored != "longenough1" and stored.startswith("$2b$")


def test_register_refuses_short_password_and_empty_username(conn):
    assert register_user(conn, "anna", "short")[0] is False
    assert register_user(conn, "   ", "longenough1")[0] is False
    assert get_all_users(conn) == []


def test_username_is_unique_ignoring_capitals(conn):
    assert register_user(conn, "Anna", "longenough1")[0] is True
    ok, message = register_user(conn, "anna", "different123")
    assert ok is False and "taken" in message       # COLLATE NOCASE + UNIQUE


def test_login_right_password_and_any_capitals_in_username(conn):
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "ANNA", "longenough1")[0] is True


def test_login_failure_message_is_the_same_for_both_problems(conn):
    register_user(conn, "anna", "longenough1")
    wrong_password = login_user(conn, "anna", "wrong-password")
    unknown_user = login_user(conn, "nobody", "longenough1")
    assert wrong_password == unknown_user == (False, "Wrong username or password.")


def test_sql_injection_in_login_does_not_work(conn):
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "' OR '1'='1", "anything")[0] is False
    assert login_user(conn, "anna' --", "anything")[0] is False
    assert login_user(conn, "anna", "longenough1")[0] is True    # the table is intact


def test_update_and_delete_only_touch_the_named_user(conn):
    add_user(conn, "alice", generate_hash("Secret123"))
    add_user(conn, "bob", generate_hash("Secret123"))
    update_role(conn, "alice", "admin")
    assert get_user(conn, "alice")[3] == "admin"
    assert get_user(conn, "bob")[3] == "user"       # the WHERE protected bob
    delete_user(conn, "alice")
    assert [u[1] for u in get_all_users(conn)] == ["bob"]


def test_migrating_users_txt_is_safe_to_run_twice(conn, tmp_path):
    users_file = tmp_path / "users.txt"
    users_file.write_text(f"anna,{generate_hash('Secret123')}\nben,{generate_hash('Secret123')}\n")
    assert migrate_users_file(conn, users_file) == 2
    assert migrate_users_file(conn, users_file) == 0          # nobody is added twice
    assert login_user(conn, "anna", "Secret123")[0] is True   # migrated hashes still work


@pytest.mark.xfail(reason="Known problem in the lab code: bcrypt 5 raises ValueError for a password "
                          "over 72 bytes. Add a length check in register_user, then remove this mark.")
def test_password_over_72_bytes_is_refused_politely(conn):
    ok, _ = register_user(conn, "longuser", "a1" * 50)
    assert ok is False
