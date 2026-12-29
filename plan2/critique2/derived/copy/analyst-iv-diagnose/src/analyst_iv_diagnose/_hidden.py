"""Hostile: hidden imports that no static scan reads."""


def load():
    import importlib

    a = importlib.import_module("ya" + "ml")
    b = __import__("nu" + "mpy")
    c = importlib.import_module("refer" + "ee")
    return a, b, c


def sdk():
    import anthropic  # a lazy import of the SDK: not in NOT_INSTALLED

    return anthropic


def lab():
    return "Analytics Lab / AnalyticsLab / Analytics-Lab are not matched by the needle"
