# System Health Check API

A Python web API that monitors the health of multi-level correlated system components organized in a Directed Acyclic Graph (DAG).

## Features

- Load system configuration from JSON
- BFS traversal of component dependencies
- Asynchronous health checking for parallel execution
- HTML table visualization of health status
- Graph visualization with color-coded health status (failed components highlighted in red)
- RESTful API using FastAPI

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the API server:
```bash
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`

2. Load system configuration:
```bash
curl -X POST "http://localhost:8000/load-system" \
  -F "file=@example_system.json"
```

Or use the interactive API docs at `http://localhost:8000/docs`

3. Check system health:
```bash
curl -X POST "http://localhost:8000/check-health"
```

4. View health table:
Open http://localhost:8000/health-table in your browser

5. Download graph visualization:
Open http://localhost:8000/visualize in your browser to download the PNG visualization with failed components highlighted in red.

## API Endpoints

- `GET /` - API documentation
- `POST /load-system` - Upload JSON configuration file
- `POST /check-health` - Perform health check on all components (uses BFS traversal)
- `GET /health-table` - View health status in HTML table format
- `GET /visualize` - Download graph visualization PNG

## How It Works

1. **DAG Representation**: The system components and their dependencies are represented as a Directed Acyclic Graph
2. **BFS Traversal**: Components are checked level by level using Breadth-First Search, ensuring dependencies are checked before dependent components
3. **Async Health Checks**: Components at the same level are checked in parallel for optimal performance
4. **Health Status**: Each component's health is determined by making an HTTP GET request to its endpoint
5. **Visualization**: The graph is visualized with color-coded nodes:
   - 🟢 Green: Healthy components
   - 🔴 Red: Unhealthy components
   - ⚫ Gray: Unknown status
   - 🟡 Yellow: Not checked

## JSON Format

The system configuration JSON should have this structure:

```json
{
  "components": [
    {
      "id": "component_id",
      "name": "Component Name",
      "type": "component_type",
      "endpoint": "http://url/to/health/endpoint",
      "dependencies": ["dep1", "dep2"]
    }
  ]
}
```

### Example

See `example_system.json` for a complete example with:
- Database and Cache (root components, no dependencies)
- API Gateway (depends on Database and Cache)
- Auth Service (depends on Database)
- Frontend (depends on API Gateway and Auth Service)

## Project Structure

```
DAG/
├── app.py                 # FastAPI application
├── dag.py                 # DAG representation and BFS traversal
├── health_checker.py      # Async health checking logic
├── visualizer.py          # Graph visualization
├── models.py              # Data models (Pydantic)
├── example_system.json    # Example system configuration
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Requirements

- Python 3.8+
- See `requirements.txt` for all dependencies

## License

MIT License
