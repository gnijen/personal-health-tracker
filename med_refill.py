from datetime import date, timedelta
class MedRefill:
    def __init__(self, medication_id, user_id, medication_name, dosage, instructions, last_refill_date, days_per_supply, refills_remaining, pet_id=None):
        self.medication_id = medication_id
        self.user_id = user_id
        self.medication_name = medication_name
        self.dosage = dosage
        self.instructions = instructions
        self.last_refill_date = last_refill_date
        self.days_per_supply = days_per_supply
        self.refills_remaining = refills_remaining
        self.pet_id = pet_id


    def alert_date(self):
        alert_time = timedelta(days = 14)
        supply_length = timedelta(days = self.days_per_supply)
        alert = (self.last_refill_date + supply_length) - alert_time
        return alert

    
    def alert_message(self):
        if self.refills_remaining == 0:
            if self.pet_id is not None:
                return f"Please book a vet appointment for a new {self.medication_name} prescription. It's running low."
            return f"Please book your doctor's appointment for prescription/medication refill. Your {self.medication_name} is running low."
        if self.pet_id is not None:
            return f"Please contact your pharmacy to refill {self.medication_name}. It's running low."
        return f"Please contact your pharmacy for your {self.medication_name} refill. Your medication is running low."


    @staticmethod
    def from_dict(data):
        medication_id = data.get("medication_id")                                       
        user_id = data.get("user_id")
        medication_name = data.get("medication_name")
        dosage = data.get("dosage")
        instructions = data.get("instructions")
        last_refill_date = date.fromisoformat(data.get("last_refill_date"))
        days_per_supply = data.get("days_per_supply")
        refills_remaining = data.get("refills_remaining")

        return MedRefill(medication_id, user_id, medication_name, dosage, instructions, last_refill_date, days_per_supply, refills_remaining)


    def __str__(self):
        return f"User id: {self.user_id} Medication name: {self.medication_name} Dosage: {self.dosage} Alert Date: {self.alert_date()}"
        


    @staticmethod
    def from_row(row):
        medication_id = row[0]
        user_id = row[1]
        medication_name = row[2]
        dosage = row[3]
        instructions = row[4]
        last_refill_date = date.fromisoformat(row[5])
        days_per_supply = row[6]
        refills_remaining = row[7]
        pet_id = row[8]
        return MedRefill(medication_id, user_id, medication_name, dosage, instructions, last_refill_date, days_per_supply, refills_remaining, pet_id)

    def to_dict(self):
        return {
            "medication_id": self.medication_id,
            "medication_name": self.medication_name,
            "dosage": self.dosage,
            "instructions": self.instructions,
            "last_refill_date": self.last_refill_date.isoformat(),
            "days_per_supply": self.days_per_supply,
            "refills_remaining": self.refills_remaining,
            "alert_date":   self.alert_date().isoformat(),
            "alert_message": self.alert_message(),
            "pet_id": self.pet_id,
        }