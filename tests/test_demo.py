from demo import reset_demo_account
from storage import get_pets_for_user


def test_demo_reset_does_not_duplicate_pets():
    reset_demo_account()
    user = reset_demo_account()  # second reset

    pets = get_pets_for_user(user.user_id)
    assert len(pets) == 2