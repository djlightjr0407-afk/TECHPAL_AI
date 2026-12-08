"""Combine the ML category prediction with cautious, explainable guidance."""


GUIDANCE = {
    "Performance": {
        "explanation": "The model matched the description to computer performance symptoms.",
        "causes": ["High CPU or memory use", "Too many background applications",
                   "Low storage space", "An application or operating-system update"],
        "steps": ["Restart the computer and check whether the issue continues.",
                  "Use Task Manager to identify high CPU and memory processes.",
                  "Check available storage space.",
                  "Install updates from trusted operating-system and application sources."],
    },
    "Display": {
        "explanation": "The model matched the description to display-related symptoms.",
        "causes": ["Loose or damaged display cable", "Monitor input or power issue",
                   "Graphics driver issue", "Display panel or graphics hardware fault"],
        "steps": ["Check monitor power and selected input.",
                  "Safely reconnect the display cable with equipment powered down.",
                  "Try a known-working cable or display if available.",
                  "Seek a qualified technician if the issue persists."],
    },
    "Network": {
        "explanation": "The model matched the description to network connectivity symptoms.",
        "causes": ["Router or internet service interruption", "Weak wireless signal",
                   "Network adapter or driver issue", "Incorrect network configuration"],
        "steps": ["Check whether other devices can use the same network.",
                  "Restart the router if authorised.",
                  "Move closer to the wireless access point.",
                  "Use the operating-system network troubleshooter."],
    },
    "Power": {
        "explanation": "The model matched the description to power or battery symptoms.",
        "causes": ["Faulty charger or cable", "Damaged charging port", "Battery wear",
                   "Power-management or firmware issue"],
        "steps": ["Check the charger and socket for visible damage.",
                  "Try a compatible known-working charger if available.",
                  "Check the operating-system battery report.",
                  "Stop using a device with a swollen battery and seek professional service."],
    },
    "Storage": {
        "explanation": "The model matched the description to storage symptoms.",
        "causes": ["Low free disk space", "File-system errors", "Drive connection issue",
                   "Possible storage-device deterioration"],
        "steps": ["Back up important files before troubleshooting.",
                  "Check free space using the operating-system storage settings.",
                  "Use built-in disk tools and review their results.",
                  "Seek technician assistance if the drive makes unusual noises or disappears."],
    },
    "Security": {
        "explanation": "The model matched the description to possible security symptoms.",
        "causes": ["Unwanted or malicious software", "Suspicious browser extension",
                   "Compromised account credentials", "Unwanted startup application"],
        "steps": ["Avoid entering passwords into suspicious pop-ups or websites.",
                  "Run a scan using reputable, updated security software.",
                  "Review recently installed applications and browser extensions.",
                  "Change exposed passwords from a trusted device and enable MFA."],
    },
    "Audio": {
        "explanation": "The model matched the description to audio symptoms.",
        "causes": ["Incorrect output device", "Muted application or system volume",
                   "Audio driver issue", "Speaker or headset connection issue"],
        "steps": ["Check volume and mute settings.",
                  "Select the intended output device.",
                  "Reconnect the headset or speakers.",
                  "Run the operating-system audio troubleshooter."],
    },
    "Other": {
        "explanation": "The model could not confidently map this symptom to a specific supported category.",
        "causes": ["Software configuration issue", "Operating-system issue",
                   "Hardware or peripheral issue"],
        "steps": ["Record the exact error message and when it occurs.",
                  "Describe what changed shortly before the problem began.",
                  "Check whether the issue happens consistently.",
                  "Seek qualified help before attempting risky repairs."],
    },
}


MIN_CONFIDENCE = 0.40


def create_diagnosis(symptom, prediction, system_analysis, system_metrics):
    category = prediction["category"]
    guidance = GUIDANCE.get(category, GUIDANCE["Other"])
    confidence = prediction["confidence"]
    if confidence < MIN_CONFIDENCE:
        category = "Other"
        guidance = GUIDANCE["Other"]
    return {
        "created_at": None,
        "symptom": symptom,
        "category": category,
        "model_category": prediction["category"],
        "confidence": confidence,
        "probabilities": prediction["probabilities"],
        "training_examples": prediction["training_examples"],
        "explanation": guidance["explanation"],
        "possible_causes": guidance["causes"],
        "recommendations": guidance["steps"],
        "system_status": system_analysis["status"],
        "system_findings": system_analysis["findings"],
        "system_metrics": system_metrics,
    }
