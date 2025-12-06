import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import Dict, List
from models import HealthCheckResult, HealthStatus
from dag import DAG

class GraphVisualizer:
    def __init__(self, dag: DAG):
        self.dag = dag
    
    def visualize(self, health_results: Dict[str, HealthCheckResult], output_path: str = "system_graph.png"):
        """Create a visual representation of the DAG with health status"""
        try:
            import networkx as nx
            
            G = nx.DiGraph()
            
            # Add nodes and edges
            for component in self.dag.components.values():
                G.add_node(component.id, name=component.name, type=component.type)
                for dep in component.dependencies:
                    if dep in self.dag.components:
                        G.add_edge(dep, component.id)
            
            # Create layout
            pos = nx.spring_layout(G, k=1, iterations=50)
            
            # Determine node colors based on health
            node_colors = []
            for node in G.nodes():
                result = health_results.get(node)
                if result:
                    if result.status == HealthStatus.HEALTHY:
                        node_colors.append('green')
                    elif result.status == HealthStatus.UNHEALTHY:
                        node_colors.append('red')
                    else:
                        node_colors.append('gray')
                else:
                    node_colors.append('yellow')
            
            # Draw graph
            plt.figure(figsize=(14, 10))
            nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1500, alpha=0.8)
            nx.draw_networkx_edges(G, pos, arrows=True, arrowsize=20, alpha=0.6, edge_color='gray')
            
            # Add labels
            labels = {node: self.dag.components[node].name for node in G.nodes()}
            nx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight='bold')
            
            # Add legend
            healthy_patch = mpatches.Patch(color='green', label='Healthy')
            unhealthy_patch = mpatches.Patch(color='red', label='Unhealthy')
            unknown_patch = mpatches.Patch(color='gray', label='Unknown')
            unchecked_patch = mpatches.Patch(color='yellow', label='Not Checked')
            
            plt.legend(handles=[healthy_patch, unhealthy_patch, unknown_patch, unchecked_patch], 
                      loc='upper left')
            plt.title("System Health Visualization", fontsize=16, fontweight='bold')
            plt.axis('off')
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return output_path
        except ImportError:
            raise ImportError("networkx and matplotlib are required for visualization")

def create_html_table(health_results: Dict[str, HealthCheckResult], dag: DAG) -> str:
    """Create an HTML table of health status"""
    html = """
    <html>
    <head>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            table { border-collapse: collapse; width: 100%; margin-top: 20px; }
            th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
            th { background-color: #4CAF50; color: white; }
            tr:nth-child(even) { background-color: #f2f2f2; }
            .healthy { color: green; font-weight: bold; }
            .unhealthy { color: red; font-weight: bold; }
            .unknown { color: gray; font-weight: bold; }
        </style>
    </head>
    <body>
        <h1>System Health Status</h1>
        <table>
            <tr>
                <th>Component ID</th>
                <th>Name</th>
                <th>Type</th>
                <th>Status</th>
                <th>Message</th>
                <th>Response Time (ms)</th>
            </tr>
    """
    
    for component_id, result in health_results.items():
        component = dag.components.get(component_id)
        status_class = result.status.value
        html += f"""
            <tr>
                <td>{component_id}</td>
                <td>{component.name if component else 'N/A'}</td>
                <td>{component.type if component else 'N/A'}</td>
                <td class="{status_class}">{result.status.value.upper()}</td>
                <td>{result.message or 'N/A'}</td>
                <td>{result.response_time * 1000:.2f if result.response_time else 'N/A'}</td>
            </tr>
        """
    
    html += """
        </table>
    </body>
    </html>
    """
    
    return html

