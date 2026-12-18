from demo import reset_demo_account
from storage import get_pets_for_user, get_medications_for_pet


def test_demo_reset_does_not_duplicate_pets():
    reset_demo_account()
    user = reset_demo_account()  # second reset

    pets = get_pets_for_user(user.user_id)
    assert len(pets) == 2
    meds_per_pet = [len(get_medications_for_pet(pet.pet_id, user.user_id)) for pet in pets]
    assert sorted(meds_per_pet) == [1, 2]