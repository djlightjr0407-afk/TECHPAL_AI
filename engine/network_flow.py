"""Decision tree for network problems. Pure logic: no UI and no system calls."""

QUESTIONS = {
    "others": "Do other devices (such as a phone) get internet on the same network?",
    "sees_network": "Can this PC see your Wi-Fi name in the list (or is the network cable plugged in)?",
    "one_site": "Is it only one website or app that fails?",
}
ANSWERS = ("yes", "no", "unsure")


def _conclusion(cause, steps, repair=None):
    return {"type": "conclusion", "cause": cause, "steps": steps, "repair": repair}


def _ask(key):
    return {"type": "question", "key": key, "text": QUESTIONS[key]}


def next_step(checks, answers):
    """Return the next question to ask, or the conclusion."""
    status = {c["key"]: c["status"] for c in checks}

    # A successful connection or lookup outranks the adapter check.
    online = status.get("internet") == "pass"
    dns_ok = status.get("dns") == "pass"

    if not online and not dns_ok:
        if "others" not in answers:
            return _ask("others")
        if answers["others"] == "no":
            return _conclusion("The router or your internet provider is the likely problem.", [
                "Switch the router off, wait 30 seconds and switch it on again, if you are allowed to.",
                "Check the router's internet light.",
                "Contact your internet provider or network administrator.",
            ])
        if status.get("address") == "fail":
            if "sees_network" not in answers:
                return _ask("sees_network")
            if answers["sees_network"] == "no":
                return _conclusion("This PC's network adapter or cable is the likely problem.", [
                    "Check that Wi-Fi is on and flight mode is off.",
                    "For a cable, reseat both ends or try another cable.",
                    "Run the driver scan in the Drivers tab.",
                ])
            return _conclusion("This PC sees the network but is not getting an address from it.", [
                "Forget the Wi-Fi network, then join it again and retype the password.",
                "Restart the PC.",
                "Run the driver scan in the Drivers tab.",
            ])
        return _conclusion("This PC is connected to the network but cannot reach the internet.", [
            "Restart the PC.",
            "Check for a sign-in page (common on school and public Wi-Fi).",
            "Turn off any VPN and try again.",
            "Check that a firewall or security program is not blocking the connection.",
        ])

    if not dns_ok:
        return _conclusion("The internet works, but website names are not being looked up (DNS).", [
            "Clear the DNS cache using the button below.",
            "Restart the PC and router.",
            "Ask a technician to check the DNS server setting.",
        ], repair="flush_dns")

    if status.get("proxy") == "fail":
        return _conclusion("A manual proxy is on, which can stop browsers loading pages.", [
            "If this is a school or work PC, ask the administrator before changing it.",
            "Otherwise open Settings > Network & internet > Proxy and turn off the manual proxy.",
        ])

    if not online:
        return _conclusion("Names resolve, but direct connections are blocked.", [
            "Check for a sign-in page, VPN or firewall.",
            "Ask the network administrator whether traffic is restricted.",
        ])

    if "one_site" not in answers:
        return _ask("one_site")
    if answers["one_site"] == "yes":
        return _conclusion("Your connection works. That website or app is the likely problem.", [
            "Try it on another device.",
            "Try a private browser window, or clear the browser cache.",
            "Check whether the service reports an outage.",
        ])
    return _conclusion("The connection passed these checks. The problem may be intermittent or Wi-Fi signal.", [
        "Move closer to the router and test again.",
        "Run the checks again while the problem is happening.",
        "Disable browser extensions and VPN, then retry.",
    ])
