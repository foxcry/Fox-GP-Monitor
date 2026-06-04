from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, deferred


class Base(DeclarativeBase):
    pass


class Job(Base):
    """Represents a job listing scraped from portal.gupy.io.

    Stores both raw scraped data and user-managed flags (viewed/applied).
    """

    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    company = Column(String(255))
    description = Column(Text)
    workplace_type = Column(String(50))
    city = Column(String(100))
    state = Column(String(50))
    job_type = Column(String(50))
    published_date = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True))
    url = Column(Text)
    raw_json = deferred(Column(JSON))

    visualizada = Column(Boolean, default=False)
    inscrito = Column(Boolean, default=False)
    status_candidatura = Column(String(50), default=None)
    aplicado_em = Column(DateTime(timezone=True), default=None)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), default=lambda: datetime.now(timezone.utc))

    def to_dict(self, include_raw_json: bool = False) -> dict:
        """Return job attributes as a dictionary, optionally including raw_json."""
        d = {
            "id": self.id,
            "name": self.name,
            "company": self.company,
            "description": self.description,
            "workplace_type": self.workplace_type,
            "city": self.city,
            "state": self.state,
            "job_type": self.job_type,
            "published_date": self.published_date.isoformat() if self.published_date else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "url": self.url,
            "visualizada": self.visualizada,
            "inscrito": self.inscrito,
            "status_candidatura": self.status_candidatura,
            "aplicado_em": self.aplicado_em.isoformat() if self.aplicado_em else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_raw_json:
            d["raw_json"] = self.raw_json
        return d


class ApplicationLog(Base):
    """Audit log for application status changes synced from Gupy."""

    __tablename__ = "application_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    status = Column(String(50))
    checked_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return (
            f"<ApplicationLog(id={self.id}, job_id={self.job_id}, "
            f"status={self.status!r}, checked_at={self.checked_at})>"
        )
