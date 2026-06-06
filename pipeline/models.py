"""Pydantic models for GitHub event schema validation."""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class Actor(BaseModel):
    """GitHub actor/user information."""
    id: int
    login: str
    avatar_url: Optional[str] = None
    gravatar_id: Optional[str] = None
    url: Optional[str] = None
    type: Optional[str] = None

    class Config:
        extra = "allow"  # Allow extra fields


class Repo(BaseModel):
    """GitHub repository information."""
    id: int
    name: str
    url: Optional[str] = None

    class Config:
        extra = "allow"


class GitHubEvent(BaseModel):
    """GitHub event with core fields."""
    id: str
    type: str
    created_at: datetime
    actor: Actor
    repo: Repo
    payload: Optional[Dict[str, Any]] = None
    public: Optional[bool] = None
    org: Optional[Dict[str, Any]] = None
    device_fingerprint: Optional[str] = None  # Optional field for schema evolution

    class Config:
        extra = "allow"  # Allow extra fields in the event
