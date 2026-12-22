"""Reference input sets EE01-EE09 from the Lab 06 brief."""

from __future__ import annotations

from .fet_model import Bias, Device

CASES = [
    {
        "id": "EE01",
        "device": "jfet",
        "bias": "fixed",
        "title": "JFET · Fixed Bias",
        "values": {
            "vdd": 15.0, "rd": 2.0, "rs": 0.0,
            "idss": 8.0, "vp": -4.0, "vg": -2.0, "rg": 1000.0,
        },
    },
    {
        "id": "EE02",
        "device": "jfet",
        "bias": "self",
        "title": "JFET · Self-Bias",
        "values": {
            "vdd": 15.0, "rd": 2.0, "rs": 1.0,
            "idss": 8.0, "vp": -4.0, "rg": 1000.0,
        },
    },
    {
        "id": "EE03",
        "device": "jfet",
        "bias": "divider",
        "title": "JFET · Divider",
        "values": {
            "vdd": 15.0, "rd": 1.0, "rs": 1.0,
            "idss": 8.0, "vp": -4.0, "r1": 400.0, "r2": 100.0, "rg": 1000.0,
        },
    },
    {
        "id": "EE04",
        "device": "dmos",
        "bias": "fixed",
        "title": "d-MOSFET · Fixed",
        "values": {
            "vdd": 15.0, "rd": 0.5, "rs": 0.0,
            "idss": 8.0, "vp": -4.0, "vg": 1.0, "rg": 1000.0,
        },
    },
    {
        "id": "EE05",
        "device": "dmos",
        "bias": "self",
        "title": "d-MOSFET · Self",
        "values": {
            "vdd": 15.0, "rd": 2.0, "rs": 1.0,
            "idss": 8.0, "vp": -4.0, "rg": 1000.0,
        },
    },
    {
        "id": "EE06",
        "device": "dmos",
        "bias": "divider",
        "title": "d-MOSFET · Divider",
        "values": {
            "vdd": 15.0, "rd": 0.5, "rs": 0.2,
            "idss": 8.0, "vp": -4.0, "r1": 400.0, "r2": 100.0, "rg": 1000.0,
        },
    },
    {
        "id": "EE07",
        "device": "emos",
        "bias": "fixed",
        "title": "e-MOSFET · Fixed",
        "values": {
            "vdd": 15.0, "rd": 2.0, "rs": 0.0,
            "vt": 2.0, "k": 1.0, "vg": 4.0, "rg": 1000.0,
        },
    },
    {
        "id": "EE08",
        "device": "emos",
        "bias": "divider",
        "title": "e-MOSFET · Divider",
        "values": {
            "vdd": 15.0, "rd": 2.0, "rs": 0.5,
            "vt": 2.0, "k": 0.5, "r1": 200.0, "r2": 100.0, "rg": 1000.0,
        },
    },
    {
        "id": "EE09",
        "device": "emos",
        "bias": "feedback",
        "title": "e-MOSFET · Feedback",
        "values": {
            "vdd": 12.0, "rd": 2.0, "rs": 0.0,
            "vt": 2.0, "k": 1.0, "rg": 1000.0,
        },
    },
]

CASE_BY_ID = {case["id"]: case for case in CASES}


def case_inputs(case_id: str) -> tuple[Device, Bias]:
    case = CASE_BY_ID[case_id]
    values = case["values"]
    if case["device"] == "emos":
        device = Device(
            kind="emos",
            vt_v=values["vt"],
            k_ma_v2=values["k"],
        )
    else:
        device = Device(
            kind=case["device"],
            idss_ma=values["idss"],
            vp_v=values["vp"],
        )
    bias = Bias(
        method=case["bias"],
        vdd_v=values["vdd"],
        rd_kohm=values["rd"],
        rs_kohm=values.get("rs", 0.0),
        r1_kohm=values.get("r1", 0.0),
        r2_kohm=values.get("r2", 0.0),
        vg_v=values.get("vg", 0.0),
        rg_kohm=values.get("rg", 1000.0),
    )
    return device, bias
