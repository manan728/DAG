from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import json
import os
from typing import Optional

from models import SystemConfig, SystemHealthResponse, HealthStatus
from dag import DAG
from health_checker import HealthChecker
from visualizer import GraphVisualizer, create_html_table

app = FastAPI(title="System Health Check API", version="1.0.0")

# Store latest health results
latest_results: dict = {}
latest_dag: Optional[DAG] = None

@app.post("/load-system")
async def load_system(file: UploadFile = File(...)):
    """Load system configuration from JSON file"""
    global latest_dag
    
    try:
        content = await file.read()
        data = json.loads(content)
        
        system_config = SystemConfig(**data)
        latest_dag = DAG(system_config.components)
        
        return {
            "message": "System configuration loaded successfully",
            "components_count": len(system_config.components)
        }
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error loading system: {str(e)}")

@app.post("/check-health")
async def check_health():
    """Check health of all components in the system using BFS traversal"""
    global latest_dag, latest_results
    
    if not latest_dag:
        raise HTTPException(status_code=400, detail="System not loaded. Please load system configuration first.")
    
    # Get BFS traversal levels
    levels = latest_dag.bfs_traversal()
    
    async with HealthChecker(timeout=5) as checker:
        all_results = {}
        
        # Process each level sequentially, but components within a level in parallel
        for level in levels:
            components = [latest_dag.components[node_id] for node_id in level]
            level_results = await checker.check_components_parallel(components)
            all_results.update(level_results)
    
    latest_results = all_results
    
    # Calculate overall status
    healthy_count = sum(1 for r in all_results.values() if r.status == HealthStatus.HEALTHY)
    unhealthy_count = sum(1 for r in all_results.values() if r.status == HealthStatus.UNHEALTHY)
    
    overall_status = HealthStatus.HEALTHY if unhealthy_count == 0 else HealthStatus.UNHEALTHY
    
    return SystemHealthResponse(
        overall_status=overall_status,
        components=list(all_results.values()),
        total_components=len(all_results),
        healthy_count=healthy_count,
        unhealthy_count=unhealthy_count
    )

@app.get("/health-table", response_class=HTMLResponse)
async def health_table():
    """Display health status in HTML table format"""
    global latest_dag, latest_results
    
    if not latest_dag or not latest_results:
        raise HTTPException(status_code=400, detail="No health check results available")
    
    html = create_html_table(latest_results, latest_dag)
    return HTMLResponse(content=html)

@app.get("/visualize")
async def visualize():
    """Generate and return graph visualization"""
    global latest_dag, latest_results
    
    if not latest_dag:
        raise HTTPException(status_code=400, detail="System not loaded")
    
    visualizer = GraphVisualizer(latest_dag)
    output_path = visualizer.visualize(latest_results or {})
    
    return FileResponse(
        output_path,
        media_type="image/png",
        filename="system_graph.png"
    )

@app.get("/")
async def root():
    """API documentation"""
    return {
        "message": "System Health Check API",
        "endpoints": {
            "POST /load-system": "Upload JSON file with system configuration",
            "POST /check-health": "Check health of all components (BFS traversal)",
            "GET /health-table": "Display health status in HTML table",
            "GET /visualize": "Generate and download graph visualization"
        }
    }

