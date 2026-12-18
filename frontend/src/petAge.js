export function ageInYears(birthDate) {
    if (!birthDate) return null;
    const born = new Date(birthDate + "T00:00:00");
    return Math.floor((new Date() - born) / (365.25 * 86400000));
}