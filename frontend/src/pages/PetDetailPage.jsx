import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { apiRequest } from "../api";
import MedicationCard from "../MedicationCard";
import { ageInYears } from "../petAge";

export default function PetDetailPage() {
    const { petId } = useParams();
    const [pet, setPet] = useState(null);
    const [meds, setMeds] = useState([]);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const loadPet = async () => {
            try {
                const [petData, medsData] = await Promise.all([
                    apiRequest(`/pets/${petId}`),
                    apiRequest(`/pets/${petId}/medications`),
                ]);
                setPet(petData);
                setMeds(medsData);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };
        loadPet();
    }, [petId]);

    const handleDelete = async (id, name) => {
        if (!window.confirm(`Remove ${name} from ${pet.name}'s medicines?`)) return;
        try {
            await apiRequest(`/medications/${id}`, { method: "DELETE" });
            setMeds((prev) => prev.filter((m) => m.medication_id !== id));
        } catch (err) {
            setError(err.message);
        }
    };

    if (loading) return <p className="muted">Loading…</p>;
    if (error && !pet) {
        return (
            <div>
                <p className="error">{error}</p>
                <Link to="/pets">Back to your pets</Link>
            </div>
        );
    }

    return (
        <div>
            <Link to="/pets" className="muted">← Your pets</Link>
            <div className="page-header">
                <h1>{pet.name}</h1>
                <Link to={`/pets/${petId}/medicines/new`} className="link-button">
                    Add a medicine for {pet.name}
                </Link>
            </div>
            <p className="muted">
                {pet.species}{pet.breed ? ` · ${pet.breed}` : ""}
                {pet.birth_date ? ` · ${ageInYears(pet.birth_date)} years` : ""}
                {pet.weight_kg ? ` · ${pet.weight_kg} kg` : ""}
            </p>
            {error && <p className="error">{error}</p>}

            <h2>Medicines</h2>
            {meds.length === 0 && <p className="muted">No medicines for {pet.name} yet.</p>}
            <div className="grid">
                {meds.map((m) => (
                    <MedicationCard key={m.medication_id} med={m} onRemove={handleDelete} />
                ))}
            </div>
        </div>
    );
}