import asyncio
import aiohttp
import time
from typing import Dict, List
from models import Component, HealthCheckResult, HealthStatus

class HealthChecker:
    def __init__(self, timeout: int = 5):
        self.timeout = timeout
        self.session: aiohttp.ClientSession = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.timeout)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def check_health(self, component: Component) -> HealthCheckResult:
        """Check health of a single component"""
        start_time = time.time()
        
        if not component.endpoint:
            return HealthCheckResult(
                component_id=component.id,
                status=HealthStatus.UNKNOWN,
                message="No endpoint configured",
                response_time=0
            )
        
        try:
            async with self.session.get(component.endpoint) as response:
                response_time = time.time() - start_time
                if response.status == 200:
                    return HealthCheckResult(
                        component_id=component.id,
                        status=HealthStatus.HEALTHY,
                        message="Component is healthy",
                        response_time=response_time
                    )
                else:
                    return HealthCheckResult(
                        component_id=component.id,
                        status=HealthStatus.UNHEALTHY,
                        message=f"HTTP {response.status}",
                        response_time=response_time
                    )
        except asyncio.TimeoutError:
            return HealthCheckResult(
                component_id=component.id,
                status=HealthStatus.UNHEALTHY,
                message="Request timeout",
                response_time=self.timeout
            )
        except Exception as e:
            return HealthCheckResult(
                component_id=component.id,
                status=HealthStatus.UNHEALTHY,
                message=str(e),
                response_time=time.time() - start_time
            )
    
    async def check_components_parallel(self, components: List[Component]) -> Dict[str, HealthCheckResult]:
        """Check health of multiple components in parallel"""
        tasks = [self.check_health(comp) for comp in components]
        results = await asyncio.gather(*tasks)
        return {result.component_id: result for result in results}

