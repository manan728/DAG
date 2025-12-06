from typing import List, Dict, Optional
from pydantic import BaseModel
from enum import Enum

class HealthStatus(str, Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"

class Component(BaseModel):
    id: str
    name: str
    type: str
    endpoint: Optional[str] = None
    dependencies: List[str] = []  # IDs of components this depends on

class SystemConfig(BaseModel):
    components: List[Component]

class HealthCheckResult(BaseModel):
    component_id: str
    status: HealthStatus
    message: Optional[str] = None
    response_time: Optional[float] = None

class SystemHealthResponse(BaseModel):
    overall_status: HealthStatus
    components: List[HealthCheckResult]
    total_components: int
    healthy_count: int
    unhealthy_count: int

