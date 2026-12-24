"""Tests for app_model/users.py (hashing, register, login) and the User class."""

from app_model.models import User
from app_model.users import (generate_hash, get_user, get_user_object, is_valid_hash,
                             login_user, register_user, update_role)


def test_same_password_gives_different_hashes_because_of_the_salt():
    assert generate_hash("Magic1234") != generate_hash("Magic1234")


def test_checkpw_accepts_right_password_and_rejects_wrong_one():
    hashed = generate_hash("Magic1234")
    assert is_valid_hash("Magic1234", hashed) is True
    assert is_valid_hash("Wrong1234", hashed) is False


def test_register_refuses_short_password_and_empty_username(conn):
    assert register_user(conn, "anna", "short")[0] is False
    assert register_user(conn, "   ", "longenough1")[0] is False


def test_register_stores_a_hash_not_the_password(conn):
    register_user(conn, "anna", "longenough1")
    stored = get_user(conn, "anna")[2]
    assert stored != "longenough1"
    assert stored.startswith("$2b$")          # the bcrypt format


def test_duplicate_username_is_refused_even_with_different_capitals(conn):
    assert register_user(conn, "anna", "longenough1")[0] is True
    ok, message = register_user(conn, "ANNA", "longenough1")
    assert ok is False and "taken" in message


def test_login_right_wrong_and_unknown_user(conn):
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "longenough1")[0] is True
    wrong = login_user(conn, "anna", "wrong-password")
    unknown = login_user(conn, "nobody", "longenough1")
    assert wrong[0] is False and unknown[0] is False
    assert wrong[1] == unknown[1]             # same message: does not reveal which usernames exist


def test_sql_injection_in_username_does_not_log_in(conn):
    register_user(conn, "anna", "longenough1")
    ok, _ = login_user(conn, "anna' OR '1'='1", "anything1")
    assert ok is False


def test_user_object_has_name_role_and_hides_hash(conn):
    register_user(conn, "anna", "longenough1")
    user = get_user_object(conn, "anna")
    assert isinstance(user, User) and user.username == "anna"
    assert user.is_admin() is False
    update_role(conn, "anna", "admin")
    assert get_user_object(conn, "anna").is_admin() is True
    assert user.password_hash not in repr(user)


def test_get_user_object_returns_none_for_unknown_user(conn):
    assert get_user_object(conn, "nobody") is None
