function supplyLeft(med) {
    const runOut = new Date(med.last_refill_date + "T00:00:00");
    runOut.setDate(runOut.getDate() + med.days_per_supply);
    const daysLeft = Math.max(Math.ceil((runOut - new Date()) / 86400000), 0);
    const percent = Math.min((daysLeft / med.days_per_supply) * 100, 100);
    return { daysLeft, percent };
}

export default function MedicationCard({ med, onRemove }) {
    const { daysLeft, percent } = supplyLeft(med);
    const low = daysLeft <= 14;

    return (
        <div className="card">
            <h2>{med.medication_name}</h2>
            <p className="muted">{med.dosage} · {med.instructions}</p>
            <p>Refills left: {med.refills_remaining}</p>
            <div className="supply">
                <div className="supply-label">
                    <span>Supply left</span>
                    <span>{daysLeft} days</span>
                </div>
                <div className="bar">
                    <div className={low ? "bar-fill low" : "bar-fill"} style={{ width: `${percent}%` }} />
                </div>
            </div>
            {low && <p className="badge warn alert-note">{med.alert_message}</p>}
            <p className="muted">Refill reminder: {med.alert_date}</p>
            <button className="secondary" onClick={() => onRemove(med.medication_id, med.medication_name)}>
                Remove
            </button>
        </div>
    );
}