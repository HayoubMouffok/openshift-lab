"""Petite API de démonstration : statut, version et compteur de visites."""
import os
import socket

from flask import Flask, jsonify

app = Flask(__name__)
VISITES = {"total": 0}


@app.get("/")
def accueil():
    VISITES["total"] += 1
    return jsonify(
        message=os.environ.get("MESSAGE", "Bonjour depuis OpenShift"),
        pod=socket.gethostname(),
        uid=os.getuid(),
        visites=VISITES["total"],
    )


@app.get("/sante")
def sante():
    return jsonify(statut="ok")


@app.get("/version")
def version():
    return jsonify(version=os.environ.get("VERSION", "dev"))
