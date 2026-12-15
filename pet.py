from datetime import date

class Pet:
    def __init__(self, pet_id, user_id, name, species, breed, birth_date, weight_kg):
        self.pet_id = pet_id
        self.user_id = user_id
        self.name = name
        self.species = species
        self.breed = breed
        self.birth_date = birth_date
        self.weight_kg = weight_kg

    @classmethod
    def from_row(cls, row):
        pet_id, user_id, name, species, breed, birth_date, weight_kg = row
        return cls(
            pet_id, user_id, name, species, breed,
            date.fromisoformat(birth_date) if birth_date else None,
            weight_kg,
        )

    def to_dict(self):
        return {
            "pet_id": self.pet_id,
            "name": self.name,
            "species": self.species,
            "breed": self.breed,
            "birth_date": str(self.birth_date) if self.birth_date else None,
            "weight_kg": self.weight_kg,
        }