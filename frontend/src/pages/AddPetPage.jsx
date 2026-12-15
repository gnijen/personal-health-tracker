import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiRequest } from "../api";

export default function AddPetPage() {
    const navigate = useNavigate();
    const [name, setName] = useState("");
    const [species, setSpecies] = useState("Dog");
    const [breed, setBreed] = useState("");
    const [birthDate, setBirthDate] = useState("");
    const [weight, setWeight] = useState("");
    const [error, setError] = useState("");
    const [saving, setSaving] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");
        setSaving(true);
        try {
            await apiRequest("/pets", {
                method: "POST",
                body: JSON.stringify({
                    name,
                    species,
                    breed: breed || null,
                    birth_date: birthDate || null,
                    weight_kg: weight ? Number(weight) : null,
                }),
            });
            navigate("/pets");
        } catch (err) {
            setError(err.message);
            setSaving(false);
        }
    };

        return (
        <div>
            <h1>Add a pet</h1>
            {error && <p className="error">{error}</p>}
            <form onSubmit={handleSubmit}>
                <label htmlFor="pet-name">Name</label>
                <input
                    id="pet-name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                />

                <label htmlFor="pet-species">Species</label>
                <select
                    id="pet-species"
                    value={species}
                    onChange={(e) => setSpecies(e.target.value)}
                >
                    <option>Dog</option>
                    <option>Cat</option>
                    <option>Bird</option>
                    <option>Other</option>
                </select>

                <label htmlFor="pet-breed">Breed (optional)</label>
                <input
                    id="pet-breed"
                    value={breed}
                    onChange={(e) => setBreed(e.target.value)}
                />

                <label htmlFor="pet-birth">Birth date (optional)</label>
                <input
                    id="pet-birth"
                    type="date"
                    value={birthDate}
                    onChange={(e) => setBirthDate(e.target.value)}
                />

                <label htmlFor="pet-weight">Weight in kg (optional)</label>
                <input
                    id="pet-weight"
                    type="number"
                    step="0.1"
                    min="0"
                    value={weight}
                    onChange={(e) => setWeight(e.target.value)}
                />

                <div className="form-actions">
                    <Link to="/pets" className="button-ghost">Cancel</Link>
                    <button type="submit" disabled={saving}>
                        {saving ? "Saving…" : "Save pet"}
                    </button>
                </div>
            </form>
        </div>
    );
}