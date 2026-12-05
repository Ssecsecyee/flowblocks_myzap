"""Notion REST adapter for the current database/data-source API model."""

import os
import requests

BASE_URL = "https://api.notion.com/v1"


class NotionClient:
    def __init__(self, token: str | None = None, version: str | None = None):
        self.token = token or os.getenv("NOTION_TOKEN", "")
        self.version = version or os.getenv("NOTION_VERSION", "2026-12-01")
        if not self.token:
            raise ValueError("Set NOTION_TOKEN")
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Notion-Version": self.version,
            "Content-Type": "application/json",
        })

    def retrieve_data_source(self, data_source_id: str) -> dict:
        response = self.session.get(f"{BASE_URL}/data_sources/{data_source_id}", timeout=30)
        response.raise_for_status()
        return response.json()

    def create_page(self, data_source_id: str, properties: dict, children=None) -> dict:
        body = {
            "parent": {"type": "data_source_id", "data_source_id": data_source_id},
            "properties": properties,
        }
        if children:
            body["children"] = children
        response = self.session.post(f"{BASE_URL}/pages", json=body, timeout=30)
        response.raise_for_status()
        return response.json()

    @staticmethod
    def title(text: str) -> dict:
        return {"title": [{"text": {"content": text}}]}

    @staticmethod
    def date(start: str, end: str | None = None) -> dict:
        value = {"start": start}
        if end:
            value["end"] = end
        return {"date": value}
