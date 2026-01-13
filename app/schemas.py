from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class ConflictDataRow(BaseModel):
    id: int
    country: str
    admin1: str
    population: int | None
    events: int
    score: float


class CountryAdmin1Detail(BaseModel):
    admin1: str
    population: int | None
    score: float


class CountriesDetailResponse(BaseModel):
    countries: dict[str, list[CountryAdmin1Detail]]


class FeedbackCreateRequest(BaseModel):
    country: str
    text: str = Field(min_length=10, max_length=500)


class FeedbackResponse(BaseModel):
    id: int
    user_id: int
    conflict_id: int
    text: str
    created_at: datetime


class DeleteConflictDataRequest(BaseModel):
    country: str
    admin1: str


class DeleteResponse(BaseModel):
    deleted: int


class RiskScoreCachedResponse(BaseModel):
    country: str
    avg_score: float
    cached: bool = True


class RiskScoreEnqueuedResponse(BaseModel):
    country: str
    cached: bool = False
    task_id: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    result: dict | None = None
