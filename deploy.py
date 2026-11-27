# -*- coding: utf-8 -*-
"""Sobe o site para um Space gratuito no Hugging Face."""
import os
from huggingface_hub import HfApi

token = os.environ["HF_TOKEN"]
api = HfApi(token=token)
usuario = api.whoami()["name"]
repo = f"{usuario}/ore-e-deus-respondera"

api.create_repo(repo_id=repo, repo_type="space", space_sdk="docker", exist_ok=True)
api.upload_folder(
    repo_id=repo,
    repo_type="space",
    folder_path=os.path.dirname(os.path.abspath(__file__)),
    ignore_patterns=["data/*", "tmp/*", "__pycache__/*", "*.pyc", "deploy.py", ".git/*"],
)
print("USUARIO=" + usuario)
print("SPACE_URL=https://huggingface.co/spaces/" + repo)
