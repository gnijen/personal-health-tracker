import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api";
import MedicationCard from "../MedicationCard";

export default function MedicinesPage() {
    const [meds, setMeds] = useState([]);
    const [error, setError] = useState("");

    useEffect(() => {
        const loadMeds = async () => {
            try {
                const data = await apiRequest("/medications");
                setMeds(data);
            } catch (err) {
                setError(err.message);
            }
        };
        loadMeds();
    }, []);

    const handleDelete = async (id, name) => {
        if (!window.confirm(`Remove ${name} from your medicines?`)) {
            return;
        }
        try {
            await apiRequest(`/medications/${id}`, { method: "DELETE" });
            setMeds((prev) => prev.filter((m) => m.medication_id !== id));
        } catch (err) {
            setError(err.message);
        }
    };

    return (
        <div>
            <div className="page-header">
                <h1>Your medicines</h1>
                <Link to="/medicines/new" className="link-button">Add a medicine</Link>
            </div>
            {error && <p className="error">{error}</p>}
            <div className="grid">
                {meds.map((m) => (
                    <MedicationCard key={m.medication_id} med={m} onRemove={handleDelete} />
                ))}
            </div>
        </div>
    );
}