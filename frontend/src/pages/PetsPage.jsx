import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api";
import { ageInYears } from "../petAge";

export default function PetsPage() {
    const [pets, setPets] = useState([]);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const loadPets = async () => {
            try {
                const data = await apiRequest("/pets");
                setPets(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };
        loadPets();
    }, []);

    const handleDelete = async (id, name) => {
        if (!window.confirm(`Remove ${name} from your pets?`)) {
            return;
        }
        try {
            await apiRequest(`/pets/${id}`, { method: "DELETE" });
            setPets((prev) => prev.filter((p) => p.pet_id !== id));
        } catch (err) {
            setError(err.message);
        }
    };

    return (
        <div>
            <div className="page-header">
                <h1>Your pets</h1>
                <Link to="/pets/new" className="link-button">Add a pet</Link>
            </div>
            {error && <p className="error">{error}</p>}
            {loading && <p className="muted">Loading your pets…</p>}
            {!loading && !error && pets.length === 0 && (
                <p className="muted">No pets yet. Add your first one!</p>
            )}
            <div className="grid">
                {pets.map((p) => (
                    <div className="card" key={p.pet_id}>
                        <h2><Link to={`/pets/${p.pet_id}`}>{p.name}</Link></h2>
                        <p className="muted">{p.species}{p.breed ? ` · ${p.breed}` : ""}</p>
                        {p.birth_date && <p>Age: {ageInYears(p.birth_date)} years</p>}
                        {p.weight_kg && <p>Weight: {p.weight_kg} kg</p>}
                        <div className="card-actions">
                            <Link to={`/pets/${p.pet_id}`} className="button-ghost view-button">View health</Link>
                            <button className="secondary" onClick={() => handleDelete(p.pet_id, p.name)}>
                                Remove
                            </button>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}