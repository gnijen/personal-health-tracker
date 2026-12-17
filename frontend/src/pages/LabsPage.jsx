import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiRequest } from "../api";

function markerPosition(lab) {
    const span = lab.reference_high - lab.reference_low;
    const start = lab.reference_low - span / 2;
    const position = ((lab.value - start) / (span * 2)) * 100;
    return Math.min(Math.max(position, 3), 97);
}

export default function LabsPage() {
    const [labs, setLabs] = useState([]);
    const [error, setError] = useState("");
    const [explanations, setExplanations] = useState({}); // one entry per lab_id

    useEffect(() => {
        const loadLabs = async () => {
            try {
                const data = await apiRequest("/labs");
                setLabs(data);
            } catch (err) {
                setError(err.message);
            }
        };
        loadLabs();
    }, []);

    // Runs when someone clicks "Explain" on one card
    const handleExplain = async (labId) => {
        setExplanations((prev) => ({ ...prev, [labId]: { loading: true } }));
        try {
            const data = await apiRequest(`/labs/${labId}/explain`, { method: "POST" });
            setExplanations((prev) => ({ ...prev, [labId]: { data } }));
        } catch (err) {
            setExplanations((prev) => ({ ...prev, [labId]: { error: err.message } }));
        }
    };

    // Runs when someone clicks "Remove" on one card
    const handleRemove = async (labId) => {
        if (!window.confirm("Remove this lab result?")) return;
        try {
            await apiRequest(`/labs/${labId}`, { method: "DELETE" });
            setLabs((prev) => prev.filter((lab) => lab.lab_id !== labId));
        } catch (err) {
            setError(`Could not remove this result: ${err.message}`);
        }
    };

    return (
        <div>
            <div className="page-header">
                <h1>Lab results</h1>
                <Link to="/labs/new" className="link-button">Add a result</Link>
            </div>
            {error && <p className="error">{error}</p>}
            {labs.length === 0 && !error && <p className="muted">No lab results yet.</p>}
            <div className="grid">
                {labs.map((lab) => {
                    const exp = explanations[lab.lab_id]; // this card's entry (or undefined)
                    return (
                        <div className="card" key={lab.lab_id}>
                            <h2>{lab.test_name}</h2>
                            <p className="muted">Tested {lab.test_date}</p>
                            <p>Result: {lab.value}</p>
                            <p>Usual range: {lab.reference_low} to {lab.reference_high}</p>
                            <div
                                className="range"
                                role="img"
                                aria-label={`Your result ${lab.value}, usual range ${lab.reference_low} to ${lab.reference_high}`}
                            >
                                <div className="range-band" />
                                <div
                                    className={lab.in_range ? "range-marker" : "range-marker warn"}
                                    style={{ left: `${markerPosition(lab)}%` }}
                                />
                            </div>
                            <span className={lab.in_range ? "badge ok" : "badge warn"}>
                                {lab.in_range ? "In range" : "A little outside the usual range"}
                            </span>
                            {lab.doctor_notes && <p>Note from your doctor: {lab.doctor_notes}</p>}

                            {exp?.error && <p className="error">{exp.error}</p>}

                            {exp?.data && (
                                <div className="explanation">
                                    <p>{exp.data.explanation}</p>
                                    <p className="muted disclaimer">{exp.data.disclaimer}</p>
                                </div>
                            )}

                            <div className="card-actions">
                                {!exp?.data && (
                                    <button
                                        className="button-ghost explain-button"
                                        onClick={() => handleExplain(lab.lab_id)}
                                        disabled={exp?.loading}
                                    >
                                        {exp?.loading ? "Explaining…" : "Explain this result"}
                                    </button>
                                )}
                                <button
                                    className="button-ghost remove-button"
                                    onClick={() => handleRemove(lab.lab_id)}
                                >
                                    Remove
                                </button>
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}