"""Decision trees for Slow PC and Storage problems. Pure logic."""
from engine.network_flow import _conclusion

SLOW_QUESTIONS = {
    "startup": "Is it slow mainly in the first few minutes after starting up?",
    "recent": "Did it start after installing a program or an update?",
}
STORAGE_QUESTIONS = {
    "backup": "Are your important files backed up somewhere else?",
}


def _ask(questions, key):
    return {"type": "question", "key": key, "text": questions[key]}


def slow_step(checks, answers):
    status = {c["key"]: c["status"] for c in checks}
    if status.get("space") == "fail":
        return _conclusion("The system drive is low on space, which can slow Windows down.", [
            "Run the Storage troubleshooter to find what is using space.",
            "Uninstall programs you no longer use.",
        ])
    if status.get("memory") == "fail":
        return _conclusion("Memory is nearly full.", [
            "Save your work, then close the biggest memory users you recognise.",
            "Close unneeded browser tabs.",
            "If this happens often, ask a technician whether more RAM would help.",
        ])
    if status.get("cpu") == "fail":
        return _conclusion("The processor was very busy during the check.", [
            "Open Task Manager (Ctrl+Shift+Esc) and sort by CPU.",
            "Let updates or scans finish, then check again.",
        ])
    if status.get("uptime") == "fail":
        return _conclusion("The PC has not restarted for several days.", [
            "Save your work and choose Restart (not Shut down).",
            "Run these checks again afterwards.",
        ])
    if "startup" not in answers:
        return _ask(SLOW_QUESTIONS, "startup")
    if answers["startup"] == "yes":
        return _conclusion("Programs that start with Windows are a likely cause.", [
            "Open Task Manager and go to Startup apps.",
            "Disable apps you recognise and do not need at startup.",
        ])
    if "recent" not in answers:
        return _ask(SLOW_QUESTIONS, "recent")
    if answers["recent"] == "yes":
        return _conclusion("A recent change is a likely cause.", [
            "Restart once more in case an update is still finishing.",
            "Uninstall the recently added program if you can do without it.",
        ])
    return _conclusion("These checks did not find the cause.", [
        "Run the checks again while the PC is slow.",
        "Run a scan with your security software.",
        "Give the report to a technician.",
    ])


def storage_step(checks, answers):
    status = {c["key"]: c["status"] for c in checks}
    if status.get("health") == "fail":
        if "backup" not in answers:
            return _ask(STORAGE_QUESTIONS, "backup")
        first = ("Keep your backup up to date." if answers["backup"] == "yes"
                 else "Copy important files to another drive or cloud storage now.")
        return _conclusion("Windows reports a drive that is not healthy.", [
            first, "Avoid heavy use of the drive.", "Take the PC to a technician.",
        ])
    big = [key for key in ("temp", "downloads", "videos") if status.get(key) == "fail"]
    advice = {
        "temp": "Open Settings > System > Storage > Temporary files and review what to remove.",
        "downloads": "Sort Downloads by size and delete or move what you no longer need.",
        "videos": "Move older videos to an external drive or cloud storage.",
    }
    steps = [advice[key] for key in big]
    if status.get("space") == "fail":
        return _conclusion("The system drive is running out of space.", steps + [
            "Uninstall large programs you no longer use.", "Empty the Recycle Bin after checking it.",
        ])
    if big:
        return _conclusion("There is enough space for now, but some folders are large.", steps)
    return _conclusion("These checks found no storage problem.", [
        "If files fail to save or a drive disappears, give the report to a technician.",
    ])
